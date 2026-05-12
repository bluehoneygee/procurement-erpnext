import json

import frappe


PARENT_WORKSPACE = "PAAS Client"

PARENT_WORKSPACE_CONTENT = [
    {"id": "paas_parent_header", "type": "header", "data": {"text": '<span class="h4"><b>PAAS Client</b></span>', "col": 12}},
    {"id": "paas_sc_procurement", "type": "shortcut", "data": {"shortcut_name": "Procurement", "col": 3}},
    {"id": "paas_sc_warehouse", "type": "shortcut", "data": {"shortcut_name": "Warehouse", "col": 3}},
    {"id": "paas_sc_vessel_ops", "type": "shortcut", "data": {"shortcut_name": "Vessel Operations", "col": 3}},
    {"id": "paas_sc_reports", "type": "shortcut", "data": {"shortcut_name": "Reports", "col": 3}},
    {"id": "paas_parent_procurement", "type": "card", "data": {"card_name": "Procurement", "col": 3}},
    {"id": "paas_parent_warehouse", "type": "card", "data": {"card_name": "Warehouse", "col": 3}},
    {"id": "paas_parent_vessel", "type": "card", "data": {"card_name": "Vessel Operations", "col": 3}},
    {"id": "paas_parent_reports", "type": "card", "data": {"card_name": "Reports", "col": 3}},
]

CHILD_WORKSPACES = {
    "PAAS Procurement": {
        "sequence_id": 1,
        "icon": "buying",
        "content": [
            {"id": "paas_proc_header", "type": "header", "data": {"text": '<span class="h4"><b>Procurement</b></span>', "col": 12}},
            {"id": "paas_proc_rl", "type": "shortcut", "data": {"shortcut_name": "Requirement List", "col": 3}},
            {"id": "paas_proc_mr", "type": "shortcut", "data": {"shortcut_name": "Material Request / PR", "col": 3}},
            {"id": "paas_proc_pc", "type": "shortcut", "data": {"shortcut_name": "Price Comparison", "col": 3}},
            {"id": "paas_proc_po", "type": "shortcut", "data": {"shortcut_name": "Purchase Order", "col": 3}},
            {"id": "paas_proc_batch", "type": "shortcut", "data": {"shortcut_name": "Batch Approval", "col": 3}},
            {"id": "paas_proc_card", "type": "card", "data": {"card_name": "Procurement Documents", "col": 6}},
            {"id": "paas_proc_finance_card", "type": "card", "data": {"card_name": "Finance Handoff", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Procurement Documents"},
            {"type": "Link", "label": "Requirement List", "link_type": "DocType", "link_to": "PAAS Requirement List"},
            {"type": "Link", "label": "Material Request / PR", "link_type": "DocType", "link_to": "Material Request"},
            {"type": "Link", "label": "Price Comparison", "link_type": "DocType", "link_to": "PAAS Price Comparison"},
            {"type": "Link", "label": "Purchase Order", "link_type": "DocType", "link_to": "Purchase Order"},
            {"type": "Link", "label": "Batch Approval", "link_type": "Page", "link_to": "paas-batch-approval"},
            {"type": "Card Break", "label": "Finance Handoff"},
            {"type": "Link", "label": "Purchase Invoice", "link_type": "DocType", "link_to": "Purchase Invoice"},
            {"type": "Link", "label": "Invoice Handoff", "link_type": "DocType", "link_to": "PAAS Invoice Handoff"},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Requirement List", "link_to": "PAAS Requirement List", "color": "Blue"},
            {"type": "DocType", "label": "Material Request / PR", "link_to": "Material Request", "color": "Cyan"},
            {"type": "DocType", "label": "Price Comparison", "link_to": "PAAS Price Comparison", "color": "Yellow"},
            {"type": "DocType", "label": "Purchase Order", "link_to": "Purchase Order", "color": "Green"},
            {"type": "Page", "label": "Batch Approval", "link_to": "paas-batch-approval", "color": "Gray"},
        ],
    },
    "PAAS Warehouse": {
        "sequence_id": 2,
        "icon": "stock",
        "content": [
            {"id": "paas_wh_header", "type": "header", "data": {"text": '<span class="h4"><b>Warehouse</b></span>', "col": 12}},
            {"id": "paas_wh_pr", "type": "shortcut", "data": {"shortcut_name": "Purchase Receipt / Receive Item", "col": 3}},
            {"id": "paas_wh_dn", "type": "shortcut", "data": {"shortcut_name": "Delivery Note / Delivery Item", "col": 3}},
            {"id": "paas_wh_wh", "type": "shortcut", "data": {"shortcut_name": "Warehouse", "col": 3}},
            {"id": "paas_wh_card", "type": "card", "data": {"card_name": "Warehouse Documents", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Warehouse Documents"},
            {"type": "Link", "label": "Purchase Receipt / Receive Item", "link_type": "DocType", "link_to": "Purchase Receipt"},
            {"type": "Link", "label": "Delivery Note / Delivery Item", "link_type": "DocType", "link_to": "Delivery Note"},
            {"type": "Link", "label": "Warehouse", "link_type": "DocType", "link_to": "Warehouse"},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Purchase Receipt / Receive Item", "link_to": "Purchase Receipt", "color": "Green"},
            {"type": "DocType", "label": "Delivery Note / Delivery Item", "link_to": "Delivery Note", "color": "Orange"},
            {"type": "DocType", "label": "Warehouse", "link_to": "Warehouse", "color": "Blue"},
        ],
    },
    "PAAS Vessel Operations": {
        "sequence_id": 3,
        "icon": "organization",
        "content": [
            {"id": "paas_vessel_header", "type": "header", "data": {"text": '<span class="h4"><b>Vessel Operations</b></span>', "col": 12}},
            {"id": "paas_vessel_vessel", "type": "shortcut", "data": {"shortcut_name": "Vessel", "col": 3}},
            {"id": "paas_vessel_equipment", "type": "shortcut", "data": {"shortcut_name": "Vessel Equipment", "col": 3}},
            {"id": "paas_vessel_hour_meter", "type": "shortcut", "data": {"shortcut_name": "Hour Meter Batch", "col": 3}},
            {"id": "paas_vessel_card", "type": "card", "data": {"card_name": "Vessel Master Data", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Vessel Master Data"},
            {"type": "Link", "label": "Vessel", "link_type": "DocType", "link_to": "PAAS Vessel"},
            {"type": "Link", "label": "Vessel Equipment", "link_type": "DocType", "link_to": "PAAS Vessel Equipment"},
            {"type": "Link", "label": "Hour Meter Batch", "link_type": "DocType", "link_to": "PAAS Hour Meter Batch"},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Vessel", "link_to": "PAAS Vessel", "color": "Blue"},
            {"type": "DocType", "label": "Vessel Equipment", "link_to": "PAAS Vessel Equipment", "color": "Cyan"},
            {"type": "DocType", "label": "Hour Meter Batch", "link_to": "PAAS Hour Meter Batch", "color": "Green"},
        ],
    },
    "PAAS Reports": {
        "sequence_id": 4,
        "icon": "chart",
        "content": [
            {"id": "paas_reports_header", "type": "header", "data": {"text": '<span class="h4"><b>Reports</b></span>', "col": 12}},
            {"id": "paas_reports_card_proc", "type": "card", "data": {"card_name": "Procurement Reports", "col": 6}},
            {"id": "paas_reports_card_wh", "type": "card", "data": {"card_name": "Warehouse Reports", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Procurement Reports"},
            {"type": "Link", "label": "PAAS RL Detailed", "link_type": "Report", "link_to": "PAAS RL Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS PR Detailed", "link_type": "Report", "link_to": "PAAS PR Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS PO Detailed", "link_type": "Report", "link_to": "PAAS PO Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS RI Detailed", "link_type": "Report", "link_to": "PAAS RI Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS DI Detailed", "link_type": "Report", "link_to": "PAAS DI Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Purchase Invoice", "link_type": "Report", "link_to": "PAAS Purchase Invoice", "is_query_report": 1},
            {"type": "Card Break", "label": "Warehouse Reports"},
            {"type": "Link", "label": "PAAS Warehouse Item List", "link_type": "Report", "link_to": "PAAS Warehouse Item List", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Warehouse Mutation Report", "link_type": "Report", "link_to": "PAAS Warehouse Mutation Report", "is_query_report": 1},
        ],
        "shortcuts": [
            {"type": "Report", "label": "PAAS RL Detailed", "link_to": "PAAS RL Detailed", "color": "Blue"},
            {"type": "Report", "label": "PAAS PO Detailed", "link_to": "PAAS PO Detailed", "color": "Green"},
            {"type": "Report", "label": "PAAS Warehouse Item List", "link_to": "PAAS Warehouse Item List", "color": "Cyan"},
            {"type": "Report", "label": "PAAS Warehouse Mutation Report", "link_to": "PAAS Warehouse Mutation Report", "color": "Orange"},
        ],
    },
}

OBSOLETE_WORKSPACES = [
    "PAAS Procurement Home",
    "PAAS Procurement Dashboard",
    "PAAS Requirement List Menu",
    "PAAS Price Comparison Menu",
    "PAAS Purchase Order Menu",
    "PAAS Invoice Handoff Menu",
    "PAAS Warehouse Home",
    "PAAS Warehouse Dashboard",
    "PAAS Receive Item Menu",
    "PAAS Delivery Item Menu",
    "PAAS Vessel Home",
    "PAAS Vessel Dashboard",
    "PAAS Vessel Master Menu",
    "PAAS Reports Home",
    "PAAS Reports Dashboard",
]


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
    if not frappe.db.exists("Workspace", PARENT_WORKSPACE):
        return

    parent = frappe.get_doc("Workspace", PARENT_WORKSPACE)
    parent.parent_page = ""
    parent.sequence_id = 25
    parent.content = json.dumps(PARENT_WORKSPACE_CONTENT)
    _set_workspace_links(
        parent,
        [
            {"type": "Card Break", "label": "Procurement"},
            {"type": "Card Break", "label": "Warehouse"},
            {"type": "Card Break", "label": "Vessel Operations"},
            {"type": "Card Break", "label": "Reports"},
        ],
    )
    _set_workspace_shortcuts(
        parent,
        [
            {"type": "URL", "label": "Procurement", "url": "/app/paas-procurement", "color": "Blue"},
            {"type": "URL", "label": "Warehouse", "url": "/app/paas-warehouse", "color": "Green"},
            {"type": "URL", "label": "Vessel Operations", "url": "/app/paas-vessel-operations", "color": "Cyan"},
            {"type": "URL", "label": "Reports", "url": "/app/paas-reports", "color": "Orange"},
        ],
    )
    parent.save(ignore_permissions=True)

    for title, config in CHILD_WORKSPACES.items():
        _upsert_workspace(title, config)

    for title in OBSOLETE_WORKSPACES:
        if frappe.db.exists("Workspace", title):
            frappe.delete_doc("Workspace", title, ignore_permissions=True, force=True)

    frappe.clear_cache()


def _upsert_workspace(title, config):
    workspace = frappe.get_doc("Workspace", title) if frappe.db.exists("Workspace", title) else frappe.new_doc("Workspace")
    workspace.label = title
    workspace.title = title
    workspace.module = "PAAS Client"
    workspace.parent_page = PARENT_WORKSPACE
    workspace.public = 1
    workspace.is_hidden = 0
    workspace.sequence_id = config["sequence_id"]
    workspace.icon = config.get("icon", "")
    workspace.content = json.dumps(config["content"])
    _set_workspace_links(workspace, config["links"])
    _set_workspace_shortcuts(workspace, config.get("shortcuts", []))

    if workspace.is_new():
        workspace.insert(ignore_permissions=True)
    else:
        workspace.save(ignore_permissions=True)


def _set_workspace_links(workspace, links):
    workspace.set("links", [])
    link_count_by_card = _get_link_count_by_card(links)

    for row in links:
        workspace.append(
            "links",
            {
                "type": row["type"],
                "label": row["label"],
                "link_type": row.get("link_type", "DocType"),
                "link_to": row.get("link_to"),
                "is_query_report": row.get("is_query_report", 0),
                "onboard": row.get("onboard", 0),
                "hidden": row.get("hidden", 0),
                "link_count": link_count_by_card.get(row["label"], 0) if row["type"] == "Card Break" else 0,
            },
        )


def _get_link_count_by_card(links):
    counts = {}
    current_card = None

    for row in links:
        if row["type"] == "Card Break":
            current_card = row["label"]
            counts[current_card] = 0
            continue

        if current_card:
            counts[current_card] += 1

    return counts


def _set_workspace_shortcuts(workspace, shortcuts):
    workspace.set("shortcuts", [])
    for row in shortcuts:
        shortcut = {
            "type": row["type"],
            "label": row["label"],
            "color": row.get("color"),
            "format": "{}",
        }
        if row["type"] == "URL":
            shortcut["url"] = row["url"]
        else:
            shortcut["link_to"] = row["link_to"]

        if row["type"] == "DocType":
            shortcut["doc_view"] = "List"

        workspace.append("shortcuts", shortcut)
