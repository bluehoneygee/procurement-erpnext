import frappe
from frappe import _
from frappe.model.workflow import apply_workflow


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

        doc = frappe.get_doc(doctype, name)
        doc.check_permission("write")

        if reason:
            _store_reason(doc, action, reason)

        updated = apply_workflow(doc, action)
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


@frappe.whitelist()
def get_pending_approvals():
    rows = frappe.db.get_all(
        "Workflow Action",
        filters={"status": "Open"},
        fields=["name", "reference_doctype", "reference_name", "workflow_state", "user", "creation"],
        order_by="creation desc",
        limit=100,
    )
    allowed_doctypes = {"PAAS Requirement List", "Purchase Order", "Purchase Invoice", "PAAS Invoice Handoff"}
    return [row for row in rows if row.reference_doctype in allowed_doctypes]
