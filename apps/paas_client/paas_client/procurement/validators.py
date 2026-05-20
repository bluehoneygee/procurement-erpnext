import frappe
from frappe import _

from paas_client.procurement.access import validate_doc_company_access


def _get_custom_value(doc, fieldname: str):
    return doc.get(fieldname) if hasattr(doc, "get") else getattr(doc, fieldname, None)


def validate_purchase_order(doc, method=None):
    validate_doc_company_access(doc)

    workflow_state = _get_custom_value(doc, "workflow_state")
    if workflow_state in {"Approved", "Rejected"} and not _get_custom_value(doc, "paas_owner_decision_reason"):
        frappe.throw(_("Owner decision reason is required before approving or rejecting a Purchase Order."))

    target_warehouse = _get_custom_value(doc, "paas_target_warehouse")
    if target_warehouse:
        for item in doc.get("items", []):
            if not item.get("warehouse"):
                item.warehouse = target_warehouse

    _validate_duplicate_open_purchase_order(doc)


def _validate_duplicate_open_purchase_order(doc):
    vessel = _get_custom_value(doc, "paas_vessel")
    if doc.docstatus == 2 or not vessel:
        return

    item_codes = sorted({row.get("item_code") for row in doc.get("items", []) if row.get("item_code")})
    if not item_codes:
        return

    duplicates = frappe.db.sql(
        """
        select distinct po.name, poi.item_code
        from `tabPurchase Order` po
        inner join `tabPurchase Order Item` poi on poi.parent = po.name
        where po.name != %(name)s
          and po.docstatus < 2
          and coalesce(po.status, '') not in ('Closed', 'Cancelled')
          and po.paas_vessel = %(vessel)s
          and poi.item_code in %(item_codes)s
        order by po.transaction_date desc, po.name desc
        limit 10
        """,
        {"name": doc.name or "", "vessel": vessel, "item_codes": item_codes},
        as_dict=True,
    )
    if not duplicates:
        return

    if _get_custom_value(doc, "paas_duplicate_override_reason"):
        return

    references = ", ".join(f"{row.name}/{row.item_code}" for row in duplicates)
    frappe.throw(
        _("Open PO already exists for this vessel and item. Add Duplicate PO Override Reason to continue: {0}").format(
            references
        )
    )


def validate_purchase_order_revision(doc, method=None):
    if doc.docstatus != 1:
        return

    critical_fields = {
        "supplier",
        "currency",
        "conversion_rate",
        "grand_total",
        "paas_target_warehouse",
        "paas_vessel",
        "paas_cost_classification",
    }
    changed = []

    previous = doc.get_doc_before_save()
    if not previous:
        return

    for fieldname in critical_fields:
        if previous.get(fieldname) != doc.get(fieldname):
            changed.append(fieldname)

    if changed and not _get_custom_value(doc, "paas_revision_reason"):
        frappe.throw(
            _("Revision reason is required when changing approved PO critical fields: {0}").format(
                ", ".join(sorted(changed))
            )
        )


def validate_purchase_invoice(doc, method=None):
    validate_doc_company_access(doc)

    handoff_status = _get_custom_value(doc, "paas_finance_handoff_status")
    match_status = _get_custom_value(doc, "paas_procurement_match_status")

    if handoff_status in {"Ready for Finance", "Sent to Finance"} and match_status != "Matched":
        frappe.throw(_("Purchase Invoice must be matched by Procurement before Finance handoff."))

    if match_status == "Matched" and not _get_custom_value(doc, "paas_purchase_receipt"):
        frappe.throw(_("Receive Item is required before marking Purchase Invoice as Matched."))


def validate_delivery_note(doc, method=None):
    validate_doc_company_access(doc)

    source_type = _get_custom_value(doc, "paas_source_document_type")
    if source_type == "No Source" and not _get_custom_value(doc, "paas_no_source_reason"):
        frappe.throw(_("No Source reason is required for Delivery Note."))

    if source_type == "Requirement List" and not _get_custom_value(doc, "paas_requirement_list"):
        frappe.throw(_("Requirement List is required when Delivery Note source is Requirement List."))

    if source_type == "Receive Item" and not _get_custom_value(doc, "paas_purchase_receipt"):
        frappe.throw(_("Receive Item is required when Delivery Note source is Receive Item."))

    if source_type == "Receive Item":
        _validate_delivery_note_receive_item_source(doc)


def _validate_delivery_note_receive_item_source(doc):
    purchase_receipt = _get_custom_value(doc, "paas_purchase_receipt")
    if not purchase_receipt:
        return

    receipt_items = set(
        frappe.db.get_all(
            "Purchase Receipt Item",
            filters={"parent": purchase_receipt},
            pluck="item_code",
        )
    )


def validate_company_scoped_doc(doc, method=None):
    validate_doc_company_access(doc)
    delivery_items = {row.get("item_code") for row in doc.get("items", []) if row.get("item_code")}
    missing = sorted(delivery_items - receipt_items)
    if missing:
        frappe.throw(
            _("Delivery Item contains items not found in Receive Item {0}: {1}").format(
                purchase_receipt,
                ", ".join(missing),
            )
        )
