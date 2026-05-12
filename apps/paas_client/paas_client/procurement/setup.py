import frappe


WORKSPACE_CONTENT = """[{"id":"paas_header_ops","type":"header","data":{"text":"<span class=\\"h4\\"><b>PAAS Procurement Operations</b></span>","col":12}},{"id":"paas_sc_vessel","type":"shortcut","data":{"shortcut_name":"Vessel","col":3}},{"id":"paas_sc_rl","type":"shortcut","data":{"shortcut_name":"Requirement List","col":3}},{"id":"paas_sc_pc","type":"shortcut","data":{"shortcut_name":"Price Comparison","col":3}},{"id":"paas_sc_po","type":"shortcut","data":{"shortcut_name":"Purchase Order","col":3}},{"id":"paas_sc_batch","type":"shortcut","data":{"shortcut_name":"Batch Approval","col":3}},{"id":"paas_header_cards","type":"header","data":{"text":"<span class=\\"h4\\"><b>Menu Groups</b></span>","col":12}},{"id":"paas_card_ops","type":"card","data":{"card_name":"Daily Operations","col":3}},{"id":"paas_card_stock","type":"card","data":{"card_name":"Warehouse","col":3}},{"id":"paas_card_vessel","type":"card","data":{"card_name":"Vessel and Hour Meter","col":3}},{"id":"paas_card_reports","type":"card","data":{"card_name":"Reports","col":3}}]"""


WORKFLOW_STATES = {
    "Draft": "Inverse",
    "Pending Approval": "Warning",
    "Approved": "Success",
    "Rejected": "Danger",
    "Cancelled": "Danger",
}

WORKFLOW_ACTIONS = ["Submit for Approval", "Approve", "Reject", "Revise"]


def after_migrate():
    sync_workflow_masters()
    sync_requirement_list_workflow()
    sync_purchase_order_workflow()
    sync_workspace_links()


def sync_workflow_masters():
    for state, style in WORKFLOW_STATES.items():
        if not frappe.db.exists("Workflow State", state):
            doc = frappe.new_doc("Workflow State")
            doc.workflow_state_name = state
            doc.style = style
            doc.insert(ignore_permissions=True)

    for action in WORKFLOW_ACTIONS:
        if not frappe.db.exists("Workflow Action Master", action):
            doc = frappe.new_doc("Workflow Action Master")
            doc.workflow_action_name = action
            doc.insert(ignore_permissions=True)


def sync_requirement_list_workflow():
    _upsert_workflow(
        workflow_name="PAAS Requirement List Approval",
        document_type="PAAS Requirement List",
        states=[
            {"state": "Draft", "doc_status": "0", "allow_edit": "Stock User"},
            {"state": "Pending Approval", "doc_status": "0", "allow_edit": "Stock Manager"},
            {"state": "Approved", "doc_status": "1", "allow_edit": "Stock Manager"},
            {"state": "Rejected", "doc_status": "0", "allow_edit": "Stock Manager"},
        ],
        transitions=[
            {"state": "Draft", "action": "Submit for Approval", "next_state": "Pending Approval", "allowed": "Stock User"},
            {"state": "Pending Approval", "action": "Approve", "next_state": "Approved", "allowed": "Stock Manager"},
            {"state": "Pending Approval", "action": "Reject", "next_state": "Rejected", "allowed": "Stock Manager"},
            {"state": "Rejected", "action": "Revise", "next_state": "Draft", "allowed": "Stock User"},
        ],
    )


def sync_purchase_order_workflow():
    _upsert_workflow(
        workflow_name="PAAS Purchase Order Approval",
        document_type="Purchase Order",
        states=[
            {"state": "Draft", "doc_status": "0", "allow_edit": "Purchase User"},
            {"state": "Pending Approval", "doc_status": "0", "allow_edit": "Purchase Manager"},
            {"state": "Approved", "doc_status": "1", "allow_edit": "Purchase Manager"},
            {"state": "Rejected", "doc_status": "0", "allow_edit": "Purchase Manager"},
        ],
        transitions=[
            {"state": "Draft", "action": "Submit for Approval", "next_state": "Pending Approval", "allowed": "Purchase User"},
            {"state": "Pending Approval", "action": "Approve", "next_state": "Approved", "allowed": "Purchase Manager"},
            {"state": "Pending Approval", "action": "Reject", "next_state": "Rejected", "allowed": "Purchase Manager"},
            {"state": "Rejected", "action": "Revise", "next_state": "Draft", "allowed": "Purchase User"},
        ],
    )


def _upsert_workflow(workflow_name, document_type, states, transitions):
    doc = frappe.get_doc("Workflow", workflow_name) if frappe.db.exists("Workflow", workflow_name) else frappe.new_doc("Workflow")
    doc.workflow_name = workflow_name
    doc.document_type = document_type
    doc.is_active = 1
    doc.override_status = 0
    doc.send_email_alert = 0
    doc.workflow_state_field = "workflow_state"
    doc.set("states", [])
    doc.set("transitions", [])

    for row in states:
        doc.append("states", row)

    for row in transitions:
        row = {**row, "allow_self_approval": 1}
        doc.append("transitions", row)

    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


def sync_workspace_links():
    if not frappe.db.exists("Workspace", "PAAS Client"):
        return

    workspace = frappe.get_doc("Workspace", "PAAS Client")
    workspace.content = WORKSPACE_CONTENT
    if not any(row.link_type == "Page" and row.link_to == "paas-batch-approval" for row in workspace.links):
        workspace.append(
            "links",
            {
                "type": "Link",
                "label": "Batch Approval",
                "link_type": "Page",
                "link_to": "paas-batch-approval",
                "is_query_report": 0,
                "onboard": 1,
                "hidden": 0,
            },
        )

    _ensure_shortcut(workspace, "Vessel", "DocType", "PAAS Vessel", "Blue")
    _ensure_shortcut(workspace, "Batch Approval", "Page", "paas-batch-approval", "Gray")

    workspace.save(ignore_permissions=True)


def _ensure_shortcut(workspace, label, shortcut_type, link_to, color):
    if any(row.type == shortcut_type and row.link_to == link_to for row in workspace.shortcuts):
        return

    row = {
        "type": shortcut_type,
        "label": label,
        "link_to": link_to,
        "color": color,
        "format": "{}",
    }
    if shortcut_type == "DocType":
        row["doc_view"] = "List"

    workspace.append("shortcuts", row)
