import frappe
from frappe import _
from frappe.utils import cint

from paas_client.procurement.access import validate_doc_company_access
from paas_client.procurement.approval import log_audit


def _get_custom_value(doc, fieldname: str):
    return doc.get(fieldname) if hasattr(doc, "get") else getattr(doc, fieldname, None)


def validate_purchase_order(doc, method=None):
    validate_doc_company_access(doc)
    _set_required_approval_level(doc)
    _validate_po_matches_price_comparison(doc)

    workflow_state = _get_custom_value(doc, "workflow_state")
    if workflow_state in {"Approved", "Rejected"} and not _get_custom_value(doc, "paas_owner_decision_reason"):
        frappe.throw(_("Owner decision reason is required before approving or rejecting a Purchase Order."))
    if doc.docstatus == 2 and not _get_custom_value(doc, "paas_owner_decision_reason"):
        frappe.throw(_("Owner decision reason is required before cancelling a Purchase Order."))
    if doc.docstatus == 2:
        log_audit(doc, "Cancel", _get_custom_value(doc, "paas_owner_decision_reason"), status="Cancelled")
    if _get_custom_value(doc, "paas_vendor_release_status") == "Released" and (workflow_state != "Approved" or doc.docstatus != 1):
        frappe.throw(_("Purchase Order cannot be released to vendor before approval is complete."))

    target_warehouse = _get_custom_value(doc, "paas_target_warehouse")
    if target_warehouse:
        for item in doc.get("items", []):
            if not item.get("warehouse"):
                item.warehouse = target_warehouse

    _validate_duplicate_open_purchase_order(doc)
    _validate_po_pr_line_traceability(doc)


def _validate_duplicate_open_purchase_order(doc):
    vessel = _get_custom_value(doc, "paas_vessel")
    if doc.docstatus == 2 or not vessel:
        return

    item_rows = [
        {
            "item_code": row.get("item_code"),
            "side": row.get("paas_side"),
            "warehouse": row.get("warehouse") or _get_custom_value(doc, "paas_target_warehouse"),
        }
        for row in doc.get("items", [])
        if row.get("item_code")
    ]
    item_codes = sorted({row["item_code"] for row in item_rows})
    if not item_codes:
        return

    duplicates = []
    for row in item_rows:
        duplicates.extend(_find_duplicate_procurement(doc, vessel, row))

    if not duplicates:
        return

    if _get_custom_value(doc, "paas_duplicate_override_reason"):
        _validate_duplicate_override_role()
        log_audit(doc, "Duplicate Override", _get_custom_value(doc, "paas_duplicate_override_reason"))
        return

    references = ", ".join(
        f"{row.document_type} {row.document_name}/{row.item_code}" for row in duplicates[:10]
    )
    frappe.throw(
        _("Open PO already exists for this vessel and item. Add Duplicate PO Override Reason to continue: {0}").format(
            references
        )
    )


def _find_duplicate_procurement(doc, vessel, item_row):
    values = {
        "po_name": doc.name or "",
        "vessel": vessel,
        "item_code": item_row["item_code"],
        "side": item_row.get("side"),
        "warehouse": item_row.get("warehouse"),
        "requirement_list": _get_custom_value(doc, "paas_requirement_list"),
    }
    warehouse_condition = "and (coalesce(%(warehouse)s, '') = '' or coalesce(src.warehouse, '') in (%(warehouse)s, ''))"

    return frappe.db.sql(
        f"""
        select *
        from (
            select 'Purchase Order' document_type, po.name document_name, poi.item_code,
                   po.status, po.transaction_date posting_date, poi.paas_side side, poi.warehouse warehouse
            from `tabPurchase Order` po
            inner join `tabPurchase Order Item` poi on poi.parent = po.name
            where po.name != %(po_name)s
              and po.docstatus < 2
              and coalesce(po.status, '') not in ('Closed', 'Cancelled', 'Completed')
              and po.paas_vessel = %(vessel)s
              and poi.item_code = %(item_code)s

            union all

            select 'Material Request' document_type, mr.name document_name, mri.item_code,
                   mr.status, mr.transaction_date posting_date, null side, mri.warehouse warehouse
            from `tabMaterial Request` mr
            inner join `tabMaterial Request Item` mri on mri.parent = mr.name
            where mr.docstatus < 2
              and coalesce(mr.status, '') not in ('Stopped', 'Cancelled', 'Closed', 'Ordered')
              and mr.paas_vessel = %(vessel)s
              and mri.item_code = %(item_code)s
              and (coalesce(%(requirement_list)s, '') = '' or coalesce(mr.paas_requirement_list, '') != %(requirement_list)s)

            union all

            select 'PAAS Requirement List' document_type, rl.name document_name, rli.item_code,
                   coalesce(rl.workflow_state, cast(rl.docstatus as char)) status, rl.rl_date posting_date,
                   rli.side side, null warehouse
            from `tabPAAS Requirement List` rl
            inner join `tabPAAS Requirement List Item` rli on rli.parent = rl.name
            where rl.docstatus < 2
              and coalesce(rl.workflow_state, '') in ('Approved', 'Pending Approval', '')
              and rl.vessel = %(vessel)s
              and rli.item_code = %(item_code)s
              and (coalesce(%(requirement_list)s, '') = '' or rl.name != %(requirement_list)s)
        ) src
        where 1=1
          and (
              coalesce(%(side)s, '') = ''
              or %(side)s = 'Both'
              or coalesce(src.side, '') in (%(side)s, 'Both', '')
          )
          {warehouse_condition}
        order by src.posting_date desc, src.document_name desc
        """,
        values,
        as_dict=True,
    )


def _validate_po_matches_price_comparison(doc):
    comparison = _get_custom_value(doc, "paas_price_comparison")
    if not comparison:
        return

    selected = frappe.db.get_all(
        "PAAS Vendor Offer",
        filters={"parent": comparison, "is_selected": 1},
        fields=["supplier", "item_code", "qty", "unit_price", "currency"],
    )
    if not selected:
        frappe.throw(_("Selected vendor offer is required on linked Price Comparison {0}.").format(comparison))

    selected_suppliers = {row.supplier for row in selected}
    if doc.supplier not in selected_suppliers:
        frappe.throw(_("Purchase Order supplier must match selected vendor in Price Comparison {0}.").format(comparison))

    selected_items = {row.item_code for row in selected}
    po_items = {row.get("item_code") for row in doc.get("items", []) if row.get("item_code")}
    missing = sorted(po_items - selected_items)
    if missing:
        frappe.throw(_("Purchase Order contains items not selected in Price Comparison {0}: {1}").format(comparison, ", ".join(missing)))


def _validate_po_pr_line_traceability(doc):
    if not _get_custom_value(doc, "paas_requirement_list") and not _get_custom_value(doc, "paas_price_comparison"):
        return

    for row in doc.get("items", []):
        if not row.get("item_code"):
            continue

        material_request = row.get("material_request")
        material_request_item = row.get("material_request_item") or row.get("paas_material_request_item")
        if not material_request or not material_request_item:
            frappe.throw(_("PO item {0} must reference a Purchase Requisition line.").format(row.get("item_code")))

        mr_item = frappe.db.get_value(
            "Material Request Item",
            material_request_item,
            ["parent", "item_code", "paas_requirement_list_item"],
            as_dict=True,
        )
        if not mr_item or mr_item.parent != material_request:
            frappe.throw(_("PO item {0} has an invalid Purchase Requisition line reference.").format(row.get("item_code")))
        if mr_item.item_code != row.get("item_code"):
            frappe.throw(_("PO item {0} does not match the referenced Purchase Requisition line item.").format(row.get("item_code")))

        requirement_list = _get_custom_value(doc, "paas_requirement_list")
        if requirement_list and mr_item.paas_requirement_list_item:
            rl_parent = frappe.db.get_value("PAAS Requirement List Item", mr_item.paas_requirement_list_item, "parent")
            if rl_parent != requirement_list:
                frappe.throw(_("PO item {0} references a PR line from another Requirement List.").format(row.get("item_code")))
            if row.meta.has_field("paas_requirement_list_item") and not row.get("paas_requirement_list_item"):
                row.paas_requirement_list_item = mr_item.paas_requirement_list_item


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
    before_value = {}
    after_value = {}

    previous = doc.get_doc_before_save()
    if not previous:
        return

    for fieldname in critical_fields:
        if previous.get(fieldname) != doc.get(fieldname):
            changed.append(fieldname)
            before_value[fieldname] = previous.get(fieldname)
            after_value[fieldname] = doc.get(fieldname)

    if changed and not _get_custom_value(doc, "paas_revision_reason"):
        frappe.throw(
            _("Revision reason is required when changing approved PO critical fields: {0}").format(
                ", ".join(sorted(changed))
            )
        )
    if changed:
        if doc.meta.has_field("paas_revision_status") and doc.get("paas_revision_status") == "No Revision":
            doc.db_set("paas_revision_status", "Revision Pending Review", update_modified=False)
        log_audit(
            doc,
            "Revision",
            _get_custom_value(doc, "paas_revision_reason"),
            changed_fields=sorted(changed),
            before_value=before_value,
            after_value=after_value,
        )


def _set_required_approval_level(doc):
    if not doc.meta.has_field("paas_approval_level_required"):
        return

    company = doc.get("company")
    amount = doc.get("base_grand_total") or doc.get("grand_total") or 0
    currency = doc.get("currency")
    location = doc.get("paas_target_warehouse")
    procurement_category = doc.get("paas_cost_classification")

    matrix = frappe.db.get_all(
        "PAAS Approval Matrix",
        filters={
            "is_active": 1,
            "document_type": "Purchase Order",
            "company": ["in", [company, ""]],
        },
        fields=["approval_level", "threshold_amount", "currency", "location", "procurement_category"],
        order_by="threshold_amount desc",
    )
    for row in matrix:
        if row.currency and currency and row.currency != currency:
            continue
        if row.location and location and row.location != location:
            continue
        if row.location and not location:
            continue
        if row.procurement_category and procurement_category and row.procurement_category != procurement_category:
            continue
        if row.procurement_category and not procurement_category:
            continue
        if amount > (row.threshold_amount or 0):
            doc.paas_approval_level_required = row.approval_level
            doc.paas_approval_threshold_amount = row.threshold_amount
            return

    doc.paas_approval_level_required = "Management Level 1"
    doc.paas_approval_threshold_amount = 0


def _validate_duplicate_override_role():
    allowed_roles = {"Purchase Manager", "System Manager"}
    if not allowed_roles.intersection(set(frappe.get_roles())):
        frappe.throw(_("Only Purchase Manager can override duplicate PO warnings."))


def validate_purchase_invoice(doc, method=None):
    validate_doc_company_access(doc)

    handoff_status = _get_custom_value(doc, "paas_finance_handoff_status")
    match_status = _get_custom_value(doc, "paas_procurement_match_status")

    if handoff_status in {"Ready for Finance", "Sent to Finance"} and match_status != "Matched":
        frappe.throw(_("Purchase Invoice must be matched by Procurement before Finance handoff."))

    if match_status == "Matched" and not _get_custom_value(doc, "paas_purchase_receipt"):
        frappe.throw(_("Receive Item is required before marking Purchase Invoice as Matched."))

    if match_status == "Matched":
        _validate_invoice_matching_context(doc)


def _validate_invoice_matching_context(doc):
    if doc.meta.has_field("paas_vendor_invoice_attachment") and not _get_custom_value(doc, "paas_vendor_invoice_attachment"):
        frappe.throw(_("Vendor invoice attachment is required before marking Purchase Invoice as Matched."))

    purchase_receipt = _get_custom_value(doc, "paas_purchase_receipt")
    receipt_items = frappe.db.get_all(
        "Purchase Receipt Item",
        filters={"parent": purchase_receipt},
        fields=["item_code", "qty", "purchase_order"],
    )
    receipt_qty_by_item = {}
    receipt_purchase_orders = set()
    for row in receipt_items:
        receipt_qty_by_item[row.item_code] = receipt_qty_by_item.get(row.item_code, 0) + (row.qty or 0)
        if row.purchase_order:
            receipt_purchase_orders.add(row.purchase_order)

    if not receipt_items:
        frappe.throw(_("Receive Item {0} has no item rows to match.").format(purchase_receipt))

    invoice_qty_by_item = {}
    invoice_purchase_orders = set()
    for row in doc.get("items", []):
        if not row.get("purchase_order"):
            frappe.throw(_("Purchase Order is required on every invoice line before matching."))
        invoice_purchase_orders.add(row.get("purchase_order"))
        item_code = row.get("item_code")
        invoice_qty_by_item[item_code] = invoice_qty_by_item.get(item_code, 0) + (row.get("qty") or 0)

    if receipt_purchase_orders and not invoice_purchase_orders.issubset(receipt_purchase_orders):
        frappe.throw(_("Invoice Purchase Order lines must match the selected Receive Item."))

    missing_items = sorted(set(invoice_qty_by_item) - set(receipt_qty_by_item))
    if missing_items:
        frappe.throw(_("Invoice contains items not found in Receive Item {0}: {1}").format(purchase_receipt, ", ".join(missing_items)))

    overbilled_items = [
        item_code
        for item_code, invoice_qty in invoice_qty_by_item.items()
        if invoice_qty > receipt_qty_by_item.get(item_code, 0)
    ]
    if overbilled_items:
        frappe.throw(_("Invoice quantity cannot exceed received quantity for: {0}").format(", ".join(sorted(overbilled_items))))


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
    if source_type == "Requirement List":
        _validate_delivery_note_requirement_list_source(doc)
    _validate_delivery_note_source_qty(doc)


def validate_material_request(doc, method=None):
    validate_doc_company_access(doc)
    requirement_list = _get_custom_value(doc, "paas_requirement_list")
    if not requirement_list:
        return

    if frappe.db.get_value("PAAS Requirement List", requirement_list, "docstatus") != 1:
        frappe.throw(_("Requirement List must be submitted before creating a Material Request."))

    _validate_material_request_rl_line_traceability(doc, requirement_list)
    rl_qty = _source_qty_by_item("PAAS Requirement List Item", requirement_list)
    existing_qty = _linked_material_request_qty(requirement_list, exclude=doc.name)
    current_qty = _doc_qty_by_item(doc)
    for item_code, qty in current_qty.items():
        if qty + existing_qty.get(item_code, 0) > rl_qty.get(item_code, 0):
            frappe.throw(_("Material Request quantity exceeds outstanding Requirement List quantity for item {0}.").format(item_code))


def _validate_material_request_rl_line_traceability(doc, requirement_list):
    for row in doc.get("items", []):
        rl_item = row.get("paas_requirement_list_item")
        if not rl_item:
            frappe.throw(_("Material Request item {0} must reference a Requirement List line.").format(row.get("item_code")))

        source = frappe.db.get_value(
            "PAAS Requirement List Item",
            rl_item,
            ["parent", "item_code", "qty"],
            as_dict=True,
        )
        if not source or source.parent != requirement_list:
            frappe.throw(_("Material Request item {0} has an invalid Requirement List line reference.").format(row.get("item_code")))
        if source.item_code != row.get("item_code"):
            frappe.throw(_("Material Request item {0} does not match the referenced Requirement List line item.").format(row.get("item_code")))
        if (row.get("qty") or 0) > (source.qty or 0):
            frappe.throw(_("Material Request item {0} exceeds the referenced Requirement List line quantity.").format(row.get("item_code")))


def validate_purchase_receipt(doc, method=None):
    validate_doc_company_access(doc)
    current_by_po_item = {}
    for row in doc.get("items", []):
        po_item = row.get("purchase_order_item")
        if po_item:
            current_by_po_item[po_item] = current_by_po_item.get(po_item, 0) + (row.get("qty") or 0)

    for po_item, qty in current_by_po_item.items():
        po_qty = frappe.db.get_value("Purchase Order Item", po_item, "qty") or 0
        received_qty = frappe.db.sql(
            """
            select coalesce(sum(pri.qty), 0)
            from `tabPurchase Receipt Item` pri
            inner join `tabPurchase Receipt` pr on pr.name = pri.parent
            where pr.docstatus = 1
              and pri.purchase_order_item = %s
              and pr.name != %s
            """,
            (po_item, doc.name or ""),
        )[0][0] or 0
        if qty + received_qty > po_qty:
            frappe.throw(_("Receive quantity exceeds Purchase Order quantity for PO item {0}.").format(po_item))


def _source_qty_by_item(child_doctype, parent):
    rows = frappe.db.get_all(child_doctype, filters={"parent": parent}, fields=["item_code", "qty"])
    qty_by_item = {}
    for row in rows:
        qty_by_item[row.item_code] = qty_by_item.get(row.item_code, 0) + (row.qty or 0)
    return qty_by_item


def _doc_qty_by_item(doc):
    qty_by_item = {}
    for row in doc.get("items", []):
        item_code = row.get("item_code")
        if item_code:
            qty_by_item[item_code] = qty_by_item.get(item_code, 0) + (row.get("qty") or 0)
    return qty_by_item


def _linked_material_request_qty(requirement_list, exclude=None):
    rows = frappe.db.sql(
        """
        select mri.item_code, sum(mri.qty) qty
        from `tabMaterial Request` mr
        inner join `tabMaterial Request Item` mri on mri.parent = mr.name
        where mr.docstatus < 2
          and mr.name != %(exclude)s
          and mr.paas_requirement_list = %(requirement_list)s
        group by mri.item_code
        """,
        {"requirement_list": requirement_list, "exclude": exclude or ""},
        as_dict=True,
    )
    return {row.item_code: row.qty or 0 for row in rows}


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
    delivery_items = {row.get("item_code") for row in doc.get("items", []) if row.get("item_code")}
    missing = sorted(delivery_items - receipt_items)
    if missing:
        frappe.throw(
            _("Delivery Item contains items not found in Receive Item {0}: {1}").format(
                purchase_receipt,
                ", ".join(missing),
            )
        )


def _validate_delivery_note_requirement_list_source(doc):
    requirement_list = _get_custom_value(doc, "paas_requirement_list")
    if not requirement_list:
        return

    rl_items = set(
        frappe.db.get_all(
            "PAAS Requirement List Item",
            filters={"parent": requirement_list},
            pluck="item_code",
        )
    )
    delivery_items = {row.get("item_code") for row in doc.get("items", []) if row.get("item_code")}
    missing = sorted(delivery_items - rl_items)
    if missing:
        frappe.throw(
            _("Delivery Item contains items not found in Requirement List {0}: {1}").format(
                requirement_list,
                ", ".join(missing),
            )
        )


def _validate_delivery_note_source_qty(doc):
    source_type = _get_custom_value(doc, "paas_source_document_type")
    if source_type == "Receive Item":
        source = _get_custom_value(doc, "paas_purchase_receipt")
        source_child = "Purchase Receipt Item"
        linked_field = "paas_purchase_receipt"
    elif source_type == "Requirement List":
        source = _get_custom_value(doc, "paas_requirement_list")
        source_child = "PAAS Requirement List Item"
        linked_field = "paas_requirement_list"
    else:
        return

    source_qty = _source_qty_by_item(source_child, source)
    delivered_qty = _linked_delivery_note_qty(linked_field, source, exclude=doc.name)
    current_qty = _doc_qty_by_item(doc)
    for item_code, qty in current_qty.items():
        if qty + delivered_qty.get(item_code, 0) > source_qty.get(item_code, 0):
            frappe.throw(_("Delivery quantity exceeds outstanding source quantity for item {0}.").format(item_code))


def _linked_delivery_note_qty(linked_field, source, exclude=None):
    rows = frappe.db.sql(
        f"""
        select dni.item_code, sum(dni.qty) qty
        from `tabDelivery Note` dn
        inner join `tabDelivery Note Item` dni on dni.parent = dn.name
        where dn.docstatus < 2
          and dn.name != %(exclude)s
          and dn.{linked_field} = %(source)s
        group by dni.item_code
        """,
        {"source": source, "exclude": exclude or ""},
        as_dict=True,
    )
    return {row.item_code: row.qty or 0 for row in rows}


def validate_company_scoped_doc(doc, method=None):
    validate_doc_company_access(doc)
