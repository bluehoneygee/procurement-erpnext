import frappe
from frappe import _
from frappe.model.workflow import apply_workflow
from frappe.utils import nowdate
from frappe.utils.data import now_datetime


@frappe.whitelist()
def batch_apply_workflow(documents, action: str, reason: str | None = None):
    if isinstance(documents, str):
        documents = frappe.parse_json(documents)

    if not documents:
        frappe.throw(_("No documents selected."))

    results = []
    for row in documents:
        doctype = row.get("doctype")
        name = row.get("name")
        if not doctype or not name:
            frappe.throw(_("Each document must include doctype and name."))

        _validate_workflow_action_assignment(doctype, name)
        doc = frappe.get_doc(doctype, name)
        doc.check_permission("write")

        if reason:
            _store_reason(doc, action, reason)

        updated = apply_workflow(doc, action)
        _log_approval_audit(updated, action, reason)
        results.append(
            {
                "doctype": doctype,
                "name": name,
                "action": action,
                "workflow_state": updated.get("workflow_state"),
                "status": updated.get("status"),
            }
        )

    return results


def _store_reason(doc, action, reason):
    field_map = {
        "Purchase Order": "paas_owner_decision_reason",
        "PAAS Requirement List": "owner_note",
    }
    fieldname = field_map.get(doc.doctype)
    if not fieldname or not doc.meta.has_field(fieldname):
        return

    note = f"{action}: {reason}"
    doc.db_set(fieldname, note, update_modified=False)


def _log_approval_audit(doc, action, reason=None):
    request = getattr(frappe.local, "request", None)
    frappe.get_doc(
        {
            "doctype": "PAAS Approval Audit",
            "company": doc.get("company"),
            "reference_doctype": doc.doctype,
            "reference_name": doc.name,
            "action": action,
            "workflow_state": doc.get("workflow_state"),
            "status": doc.get("status"),
            "approver": frappe.session.user,
            "approval_note": reason,
            "ip_address": getattr(request, "remote_addr", None) if request else None,
            "user_agent": request.headers.get("User-Agent") if request else None,
        }
    ).insert(ignore_permissions=True)


def log_audit(doc, action, reason=None, status=None, changed_fields=None, before_value=None, after_value=None):
    if not frappe.db.table_exists("PAAS Approval Audit"):
        return

    existing = frappe.db.exists(
        "PAAS Approval Audit",
        {
            "reference_doctype": doc.doctype,
            "reference_name": doc.name,
            "action": action,
            "approval_note": reason,
            "approver": frappe.session.user,
        },
    )
    if existing:
        return

    request = getattr(frappe.local, "request", None)
    frappe.get_doc(
        {
            "doctype": "PAAS Approval Audit",
            "company": doc.get("company"),
            "reference_doctype": doc.doctype,
            "reference_name": doc.name,
            "action": action,
            "workflow_state": doc.get("workflow_state"),
            "status": status or doc.get("status"),
            "approver": frappe.session.user,
            "approval_note": reason,
            "changed_fields": ", ".join(changed_fields or []) if isinstance(changed_fields, (list, tuple, set)) else changed_fields,
            "before_value": frappe.as_json(before_value) if before_value is not None else None,
            "after_value": frappe.as_json(after_value) if after_value is not None else None,
            "ip_address": getattr(request, "remote_addr", None) if request else None,
            "user_agent": request.headers.get("User-Agent") if request else None,
        }
    ).insert(ignore_permissions=True)


@frappe.whitelist()
def create_purchase_order_revision(purchase_order: str, reason: str):
    if not reason:
        frappe.throw(_("Revision reason is required."))

    source = frappe.get_doc("Purchase Order", purchase_order)
    source.check_permission("read")
    if source.docstatus != 1:
        frappe.throw(_("Only submitted Purchase Orders can be revised."))

    revised = frappe.copy_doc(source)
    revised.amended_from = source.name
    revised.docstatus = 0
    revised.workflow_state = "Draft"
    if revised.meta.has_field("paas_revision_reason"):
        revised.paas_revision_reason = reason
    if revised.meta.has_field("paas_revision_status"):
        revised.paas_revision_status = "Revision Pending Review"
    revised.insert(ignore_permissions=False)

    if source.meta.has_field("paas_revision_status"):
        source.db_set("paas_revision_status", "Revision Pending Review", update_modified=False)
    log_audit(
        source,
        "Create Revision",
        reason,
        changed_fields=["revision_document"],
        before_value={"purchase_order": source.name},
        after_value={"purchase_order": revised.name, "created_at": str(now_datetime())},
    )
    return revised.name


def _validate_workflow_action_assignment(doctype, name):
    current_user = frappe.session.user
    open_actions = frappe.db.get_all(
        "Workflow Action",
        filters={"reference_doctype": doctype, "reference_name": name, "status": "Open"},
        pluck="user",
    )
    if not open_actions:
        return
    if current_user in open_actions:
        return

    delegated_users = set(_get_delegated_approval_users(doctype))
    if delegated_users.intersection(open_actions):
        return

    frappe.throw(_("No pending workflow action is assigned or delegated to current user for {0}.").format(name))


def _get_delegated_approval_users(reference_doctype=None):
    if not frappe.db.table_exists("PAAS Approval Delegation"):
        return []

    today = nowdate()
    filters = {
        "delegate_user": frappe.session.user,
        "is_active": 1,
        "from_date": ["<=", today],
        "to_date": [">=", today],
    }
    delegations = frappe.db.get_all(
        "PAAS Approval Delegation",
        filters=filters,
        fields=["delegator", "reference_doctype"],
    )
    return [
        row.delegator
        for row in delegations
        if not row.reference_doctype or not reference_doctype or row.reference_doctype == reference_doctype
    ]


@frappe.whitelist()
def get_pending_approvals():
    users = [frappe.session.user, *_get_delegated_approval_users()]
    rows = frappe.db.get_all(
        "Workflow Action",
        filters={"status": "Open", "user": ["in", users]},
        fields=["name", "reference_doctype", "reference_name", "workflow_state", "user", "creation"],
        order_by="creation desc",
        limit=100,
    )
    allowed_doctypes = {"PAAS Requirement List", "Purchase Order", "Purchase Invoice", "PAAS Invoice Handoff"}
    return [row for row in rows if row.reference_doctype in allowed_doctypes]
