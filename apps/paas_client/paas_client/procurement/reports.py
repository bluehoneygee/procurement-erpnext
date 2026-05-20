import frappe
from frappe import _

from paas_client.procurement.access import get_user_companies


def rl_detailed(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "RL No", "fieldname": "rl_no", "fieldtype": "Link", "options": "PAAS Requirement List", "width": 150},
        {"label": "RL Date", "fieldname": "rl_date", "fieldtype": "Date", "width": 110},
        {"label": "Type", "fieldname": "rl_type", "fieldtype": "Data", "width": 90},
        {"label": "Ship Name/User", "fieldname": "vessel", "fieldtype": "Link", "options": "PAAS Vessel", "width": 150},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Description", "fieldname": "description", "fieldtype": "Data", "width": 220},
        {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 90},
        {"label": "Unit", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 90},
        {"label": "Side", "fieldname": "side", "fieldtype": "Data", "width": 90},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 110},
    ]
    data = frappe.db.sql(
        """
        select rl.company, rl.name rl_no, rl.rl_date, rl.rl_type, rl.vessel, rli.item_code,
               item.item_name description, rli.qty, rli.uom, rli.side,
               case rl.docstatus when 0 then 'Draft' when 1 then 'Submitted' else 'Cancelled' end status
        from `tabPAAS Requirement List` rl
        inner join `tabPAAS Requirement List Item` rli on rli.parent = rl.name
        left join `tabItem` item on item.name = rli.item_code
        where rl.docstatus < 2
          {conditions}
        order by rl.rl_date desc, rl.name desc
        """.format(conditions=_conditions("rl", filters, vessel_field="vessel", include_status=False)),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def pr_detailed(filters=None):
    return _material_request_report(filters)


def po_detailed(filters=None):
    filters = frappe._dict(filters or {})
    columns = _transaction_columns("PO No", "Purchase Order")
    data = frappe.db.sql(
        """
        select po.company, po.name document_no, po.transaction_date document_date, po.status, po.supplier vendor,
               po.paas_vessel vessel, po.paas_cost_classification cost_classification,
               poi.item_code, poi.description, poi.qty, poi.uom, poi.rate unit_price,
               poi.amount total_price, po.grand_total, po.currency, po.paas_requirement_list rl_no,
               po.paas_price_comparison comparison_no
        from `tabPurchase Order` po
        inner join `tabPurchase Order Item` poi on poi.parent = po.name
        where po.docstatus < 2
          {conditions}
        order by po.transaction_date desc, po.name desc
        """.format(conditions=_conditions("po", filters, date_field="transaction_date")),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def ri_detailed(filters=None):
    filters = frappe._dict(filters or {})
    columns = _transaction_columns("RI No", "Purchase Receipt")
    data = frappe.db.sql(
        """
        select pr.company, pr.name document_no, pr.posting_date document_date, pr.status, pr.supplier vendor,
               pr.paas_vessel vessel, null cost_classification,
               pri.item_code, pri.description, pri.qty, pri.uom, pri.rate unit_price,
               pri.amount total_price, pr.grand_total, pr.currency, pr.paas_requirement_list rl_no,
               pri.purchase_order comparison_no
        from `tabPurchase Receipt` pr
        inner join `tabPurchase Receipt Item` pri on pri.parent = pr.name
        where pr.docstatus < 2
          {conditions}
        order by pr.posting_date desc, pr.name desc
        """.format(conditions=_conditions("pr", filters, date_field="posting_date")),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def di_detailed(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "DI No", "fieldname": "document_no", "fieldtype": "Link", "options": "Delivery Note", "width": 150},
        {"label": "DI Date", "fieldname": "document_date", "fieldtype": "Date", "width": 110},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 100},
        {"label": "Ship Name/User", "fieldname": "vessel", "fieldtype": "Link", "options": "PAAS Vessel", "width": 150},
        {"label": "Source Type", "fieldname": "source_type", "fieldtype": "Data", "width": 130},
        {"label": "RL No", "fieldname": "rl_no", "fieldtype": "Link", "options": "PAAS Requirement List", "width": 150},
        {"label": "RI No", "fieldname": "ri_no", "fieldtype": "Link", "options": "Purchase Receipt", "width": 150},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Description", "fieldname": "description", "fieldtype": "Data", "width": 220},
        {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 90},
        {"label": "Unit", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 90},
    ]
    data = frappe.db.sql(
        """
        select dn.company, dn.name document_no, dn.posting_date document_date, dn.status, dn.paas_vessel vessel,
               dn.paas_source_document_type source_type, dn.paas_requirement_list rl_no,
               dn.paas_purchase_receipt ri_no, dni.item_code, dni.description, dni.qty, dni.uom
        from `tabDelivery Note` dn
        inner join `tabDelivery Note Item` dni on dni.parent = dn.name
        where dn.docstatus < 2
          {conditions}
        order by dn.posting_date desc, dn.name desc
        """.format(conditions=_conditions("dn", filters, date_field="posting_date")),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def purchase_invoice(filters=None):
    filters = frappe._dict(filters or {})
    columns = _transaction_columns("Invoice No", "Purchase Invoice") + [
        {"label": "Vendor Invoice No", "fieldname": "bill_no", "fieldtype": "Data", "width": 150},
        {"label": "Due Date", "fieldname": "due_date", "fieldtype": "Date", "width": 110},
        {"label": "Tax Invoice Number", "fieldname": "tax_id", "fieldtype": "Data", "width": 150},
        {"label": "Match Status", "fieldname": "match_status", "fieldtype": "Data", "width": 130},
        {"label": "Finance Status", "fieldname": "finance_status", "fieldtype": "Data", "width": 150},
    ]
    data = frappe.db.sql(
        """
        select pi.company, pi.name document_no, pi.posting_date document_date, pi.status, pi.supplier vendor,
               pi.paas_vessel vessel, null cost_classification, pii.item_code, pii.description,
               pii.qty, pii.uom, pii.rate unit_price, pii.amount total_price, pi.grand_total,
               pi.currency, pi.paas_requirement_list rl_no, pii.purchase_order comparison_no,
               pi.bill_no, pi.due_date, pi.tax_id, pi.paas_procurement_match_status match_status,
               pi.paas_finance_handoff_status finance_status
        from `tabPurchase Invoice` pi
        inner join `tabPurchase Invoice Item` pii on pii.parent = pi.name
        where pi.docstatus < 2
          {conditions}
        order by pi.posting_date desc, pi.name desc
        """.format(conditions=_conditions("pi", filters, date_field="posting_date")),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def price_comparison(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "Comparison", "fieldname": "price_comparison", "fieldtype": "Link", "options": "PAAS Price Comparison", "width": 150},
        {"label": "Date", "fieldname": "comparison_date", "fieldtype": "Date", "width": 110},
        {"label": "RL No", "fieldname": "requirement_list", "fieldtype": "Link", "options": "PAAS Requirement List", "width": 150},
        {"label": "Material Request", "fieldname": "material_request", "fieldtype": "Link", "options": "Material Request", "width": 150},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 180},
        {"label": "Price Source", "fieldname": "price_source", "fieldtype": "Data", "width": 120},
        {"label": "Currency", "fieldname": "currency", "fieldtype": "Link", "options": "Currency", "width": 90},
        {"label": "Unit Price", "fieldname": "unit_price", "fieldtype": "Currency", "width": 120},
        {"label": "Effective Total", "fieldname": "effective_total", "fieldtype": "Currency", "width": 130},
        {"label": "Selected", "fieldname": "is_selected", "fieldtype": "Check", "width": 80},
        {"label": "Selection Reason", "fieldname": "selection_reason", "fieldtype": "Data", "width": 220},
    ]
    data = frappe.db.sql(
        """
        select pc.company, pc.name price_comparison, pc.comparison_date, pc.requirement_list,
               pc.material_request, offer.item_code, offer.supplier, offer.price_source,
               offer.currency, offer.unit_price, offer.effective_total, offer.is_selected,
               offer.selection_reason
        from `tabPAAS Price Comparison` pc
        inner join `tabPAAS Vendor Offer` offer on offer.parent = pc.name
        where pc.docstatus < 2
          {conditions}
          {price_source_condition}
        order by pc.comparison_date desc, pc.name desc
        """.format(
            conditions=_conditions("pc", filters, date_field="comparison_date", include_vessel=False),
            price_source_condition="and offer.price_source = %(price_source)s" if filters.get("price_source") else "",
        ),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def contract_price(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "Contract Price", "fieldname": "contract_price", "fieldtype": "Link", "options": "PAAS Contract Price", "width": 150},
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 180},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Currency", "fieldname": "currency", "fieldtype": "Link", "options": "Currency", "width": 90},
        {"label": "Unit Price", "fieldname": "unit_price", "fieldtype": "Currency", "width": 120},
        {"label": "Effective From", "fieldname": "effective_from", "fieldtype": "Date", "width": 110},
        {"label": "Effective To", "fieldname": "effective_to", "fieldtype": "Date", "width": 110},
        {"label": "Active", "fieldname": "is_active", "fieldtype": "Check", "width": 80},
    ]
    data = frappe.db.sql(
        """
        select cp.company, cp.name contract_price, cp.supplier, cp.item_code, cp.currency,
               cp.unit_price, cp.effective_from, cp.effective_to, cp.is_active
        from `tabPAAS Contract Price` cp
        where cp.docstatus < 2
          {conditions}
        order by cp.effective_from desc, cp.name desc
        """.format(conditions=_conditions("cp", filters, date_field="effective_from", include_vessel=False, include_status=False)),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def manual_vendor_offer(filters=None):
    filters = frappe._dict(filters or {})
    filters.price_source = "Manual Price"
    return price_comparison(filters)


def contract_vs_manual_price(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 180},
        {"label": "Currency", "fieldname": "currency", "fieldtype": "Link", "options": "Currency", "width": 90},
        {"label": "Latest Contract Price", "fieldname": "contract_price", "fieldtype": "Currency", "width": 150},
        {"label": "Latest Manual Price", "fieldname": "manual_price", "fieldtype": "Currency", "width": 150},
        {"label": "Variance", "fieldname": "variance", "fieldtype": "Currency", "width": 120},
    ]
    data = frappe.db.sql(
        """
        select
            base.company,
            base.item_code,
            base.supplier,
            base.currency,
            max(case when base.price_source = 'Contract Price' then base.unit_price end) contract_price,
            max(case when base.price_source = 'Manual Price' then base.unit_price end) manual_price,
            (
                max(case when base.price_source = 'Manual Price' then base.unit_price end)
                - max(case when base.price_source = 'Contract Price' then base.unit_price end)
            ) variance
        from (
            select pc.company, offer.item_code, offer.supplier, offer.currency, offer.price_source, offer.unit_price
            from `tabPAAS Price Comparison` pc
            inner join `tabPAAS Vendor Offer` offer on offer.parent = pc.name
            where pc.docstatus < 2
              {conditions}
        ) base
        group by base.company, base.item_code, base.supplier, base.currency
        order by base.company, base.item_code, base.supplier
        """.format(conditions=_conditions("pc", filters, date_field="comparison_date", include_vessel=False)),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def double_procurement_warning(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "PO No", "fieldname": "document_no", "fieldtype": "Link", "options": "Purchase Order", "width": 150},
        {"label": "Date", "fieldname": "document_date", "fieldtype": "Date", "width": 110},
        {"label": "Vessel", "fieldname": "vessel", "fieldtype": "Link", "options": "PAAS Vessel", "width": 150},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Override Reason", "fieldname": "override_reason", "fieldtype": "Data", "width": 260},
    ]
    data = frappe.db.sql(
        """
        select po.company, po.name document_no, po.transaction_date document_date,
               po.paas_vessel vessel, poi.item_code, po.paas_duplicate_override_reason override_reason
        from `tabPurchase Order` po
        inner join `tabPurchase Order Item` poi on poi.parent = po.name
        where po.docstatus < 2
          and coalesce(po.paas_duplicate_override_reason, '') != ''
          {conditions}
        order by po.transaction_date desc, po.name desc
        """.format(conditions=_conditions("po", filters, date_field="transaction_date")),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def warehouse_item_list(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 180},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 220},
        {"label": "Stock", "fieldname": "actual_qty", "fieldtype": "Float", "width": 100},
        {"label": "In Transit", "fieldname": "indented_qty", "fieldtype": "Float", "width": 100},
        {"label": "Reserved", "fieldname": "reserved_qty", "fieldtype": "Float", "width": 100},
    ]
    data = frappe.db.sql(
        """
        select wh.company, bin.warehouse, bin.item_code, item.item_name, bin.actual_qty,
               bin.indented_qty, bin.reserved_qty
        from `tabBin` bin
        left join `tabWarehouse` wh on wh.name = bin.warehouse
        left join `tabItem` item on item.name = bin.item_code
        where 1=1
          {conditions}
        order by bin.warehouse, bin.item_code
        """.format(conditions=_conditions("wh", filters, date_field=None, include_vessel=False, include_status=False)),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def warehouse_mutation_report(filters=None):
    filters = frappe._dict(filters or {})
    columns = [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": "Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 110},
        {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 180},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Voucher Type", "fieldname": "voucher_type", "fieldtype": "Data", "width": 140},
        {"label": "Source No", "fieldname": "voucher_no", "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 150},
        {"label": "Qty In", "fieldname": "qty_in", "fieldtype": "Float", "width": 100},
        {"label": "Qty Out", "fieldname": "qty_out", "fieldtype": "Float", "width": 100},
        {"label": "Balance", "fieldname": "qty_after_transaction", "fieldtype": "Float", "width": 100},
    ]
    data = frappe.db.sql(
        """
        select wh.company, sle.posting_date, sle.warehouse, sle.item_code, sle.voucher_type, sle.voucher_no,
               case when actual_qty > 0 then actual_qty else 0 end qty_in,
               case when actual_qty < 0 then abs(actual_qty) else 0 end qty_out,
               sle.qty_after_transaction
        from `tabStock Ledger Entry` sle
        left join `tabWarehouse` wh on wh.name = sle.warehouse
        where sle.is_cancelled = 0
          {conditions}
        order by sle.posting_date desc, sle.posting_time desc, sle.creation desc
        """.format(conditions=_conditions("wh", filters, date_alias="sle", date_field="posting_date", include_vessel=False, include_status=False)),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def _material_request_report(filters=None):
    filters = frappe._dict(filters or {})
    columns = _transaction_columns("PR No", "Material Request")
    data = frappe.db.sql(
        """
        select mr.company, mr.name document_no, mr.transaction_date document_date, mr.status, null vendor,
               mr.paas_vessel vessel, null cost_classification, mri.item_code, mri.description,
               mri.qty, mri.uom, null unit_price, null total_price, null grand_total,
               null currency, mr.paas_requirement_list rl_no, null comparison_no
        from `tabMaterial Request` mr
        inner join `tabMaterial Request Item` mri on mri.parent = mr.name
        where mr.docstatus < 2
          {conditions}
        order by mr.transaction_date desc, mr.name desc
        """.format(conditions=_conditions("mr", filters, date_field="transaction_date")),
        _condition_values(filters),
        as_dict=True,
    )
    return columns, data


def _transaction_columns(document_label, document_doctype):
    return [
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 160},
        {"label": document_label, "fieldname": "document_no", "fieldtype": "Link", "options": document_doctype, "width": 150},
        {"label": "Date", "fieldname": "document_date", "fieldtype": "Date", "width": 110},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 100},
        {"label": "Vendor", "fieldname": "vendor", "fieldtype": "Link", "options": "Supplier", "width": 160},
        {"label": "Ship Name/User", "fieldname": "vessel", "fieldtype": "Link", "options": "PAAS Vessel", "width": 150},
        {"label": "Cost Classification", "fieldname": "cost_classification", "fieldtype": "Data", "width": 160},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Description", "fieldname": "description", "fieldtype": "Data", "width": 220},
        {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 90},
        {"label": "Unit", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 90},
        {"label": "Unit Price", "fieldname": "unit_price", "fieldtype": "Currency", "width": 120},
        {"label": "Total Price", "fieldname": "total_price", "fieldtype": "Currency", "width": 120},
        {"label": "Grand Total", "fieldname": "grand_total", "fieldtype": "Currency", "width": 120},
        {"label": "Currency", "fieldname": "currency", "fieldtype": "Link", "options": "Currency", "width": 90},
        {"label": "RL No", "fieldname": "rl_no", "fieldtype": "Link", "options": "PAAS Requirement List", "width": 150},
        {"label": "Reference", "fieldname": "comparison_no", "fieldtype": "Data", "width": 150},
    ]


def _conditions(alias, filters, date_alias=None, date_field="rl_date", include_vessel=True, include_status=True, vessel_field="paas_vessel"):
    conditions = []
    date_alias = date_alias or alias
    permitted_companies = get_user_companies()

    if permitted_companies and filters.get("company") and filters.get("company") not in permitted_companies:
        frappe.throw(_("User is not permitted for company {0}.").format(filters.get("company")))

    if filters.get("company"):
        conditions.append(f"and {alias}.company = %(company)s")
    elif permitted_companies:
        conditions.append(f"and {alias}.company in %(permitted_companies)s")
    if include_vessel and filters.get("vessel"):
        conditions.append(f"and {alias}.{vessel_field} = %(vessel)s")
    if include_status and filters.get("status"):
        conditions.append(f"and {alias}.status = %(status)s")
    if date_field and filters.get("from_date"):
        conditions.append(f"and {date_alias}.{date_field} >= %(from_date)s")
    if date_field and filters.get("to_date"):
        conditions.append(f"and {date_alias}.{date_field} <= %(to_date)s")
    return "\n          ".join(conditions)


def _condition_values(filters):
    return {
        "company": filters.get("company"),
        "vessel": filters.get("vessel"),
        "status": filters.get("status"),
        "from_date": filters.get("from_date"),
        "to_date": filters.get("to_date"),
        "permitted_companies": tuple(get_user_companies() or [""]),
        "price_source": filters.get("price_source"),
    }
