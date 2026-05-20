import frappe
from frappe import _

from paas_client.procurement.access import validate_company_access


@frappe.whitelist()
def get_item_purchase_history(item_code: str, company: str | None = None, limit: int = 5):
    if not item_code:
        frappe.throw(_("Item Code is required."))

    if company:
        validate_company_access(company)

    conditions = ["poi.item_code = %(item_code)s", "po.docstatus < 2"]
    values = {"item_code": item_code, "company": company, "limit": int(limit or 5)}
    if company:
        conditions.append("po.company = %(company)s")

    purchases = frappe.db.sql(
        f"""
        select
            po.name purchase_order,
            po.company,
            po.transaction_date,
            po.supplier,
            po.currency,
            poi.rate unit_price,
            poi.qty,
            poi.uom,
            po.paas_vessel vessel
        from `tabPurchase Order` po
        inner join `tabPurchase Order Item` poi on poi.parent = po.name
        where {' and '.join(conditions)}
        order by po.transaction_date desc, po.creation desc
        limit %(limit)s
        """,
        values,
        as_dict=True,
    )

    offers = frappe.db.sql(
        f"""
        select
            pc.name price_comparison,
            pc.company,
            pc.comparison_date,
            offer.supplier,
            offer.price_source,
            offer.currency,
            offer.unit_price,
            offer.effective_total,
            offer.lead_time_days,
            offer.is_selected
        from `tabPAAS Price Comparison` pc
        inner join `tabPAAS Vendor Offer` offer on offer.parent = pc.name
        where offer.item_code = %(item_code)s
          {'and pc.company = %(company)s' if company else ''}
        order by pc.comparison_date desc, pc.creation desc
        limit %(limit)s
        """,
        values,
        as_dict=True,
    )

    return {
        "item_code": item_code,
        "last_purchase": purchases[0] if purchases else None,
        "purchase_frequency": len(purchases),
        "recent_purchases": purchases,
        "recent_offers": offers,
    }
