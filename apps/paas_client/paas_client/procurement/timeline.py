import frappe


@frappe.whitelist()
def get_purchase_order_timeline(purchase_order: str):
    po = frappe.get_doc("Purchase Order", purchase_order)
    po.check_permission("read")

    events = [
        {
            "event_type": "Purchase Order",
            "document_type": "Purchase Order",
            "document_name": po.name,
            "status": po.status,
            "date": po.transaction_date,
            "owner": po.owner,
            "summary": f"PO {po.name} for {po.supplier}",
        }
    ]

    requirement_list = po.get("paas_requirement_list")
    if requirement_list and frappe.db.exists("PAAS Requirement List", requirement_list):
        rl = frappe.get_doc("PAAS Requirement List", requirement_list)
        events.append(
            {
                "event_type": "Requirement List",
                "document_type": "PAAS Requirement List",
                "document_name": rl.name,
                "status": rl.get("workflow_state") or rl.docstatus,
                "date": rl.rl_date,
                "owner": rl.owner,
                "summary": rl.title,
            }
        )

    comparison = po.get("paas_price_comparison")
    if comparison and frappe.db.exists("PAAS Price Comparison", comparison):
        pc = frappe.get_doc("PAAS Price Comparison", comparison)
        selected = [offer for offer in pc.offers if offer.get("is_selected")]
        events.append(
            {
                "event_type": "Price Comparison",
                "document_type": "PAAS Price Comparison",
                "document_name": pc.name,
                "status": pc.docstatus,
                "date": pc.comparison_date,
                "owner": pc.owner,
                "summary": "; ".join(
                    f"{offer.supplier} ({offer.price_source}, {offer.currency} {offer.unit_price}, lead {offer.lead_time_days or 0}d)"
                    for offer in selected
                )
                or "No selected vendor",
            }
        )

    events.extend(_linked_material_requests(requirement_list))
    events.extend(_linked_purchase_receipts(po.name))
    events.extend(_linked_delivery_notes(po.name, requirement_list))
    events.extend(_linked_purchase_invoices(po.name))
    events.extend(_linked_invoice_handoffs(po.name))
    events.extend(_workflow_actions("Purchase Order", po.name))

    return {
        "purchase_order": po.name,
        "supplier": po.supplier,
        "vessel": po.get("paas_vessel"),
        "requirement_list": requirement_list,
        "price_comparison": comparison,
        "events": sorted(events, key=lambda row: str(row.get("date") or "")),
    }


def _linked_purchase_receipts(purchase_order):
    return frappe.db.sql(
        """
        select distinct
            'Receive Item' as event_type,
            'Purchase Receipt' as document_type,
            pr.name as document_name,
            pr.status,
            pr.posting_date as date,
            pr.owner,
            concat('Received from PO ', pri.purchase_order) as summary
        from `tabPurchase Receipt` pr
        inner join `tabPurchase Receipt Item` pri on pri.parent = pr.name
        where pri.purchase_order = %s and pr.docstatus < 2
        """,
        purchase_order,
        as_dict=True,
    )


def _linked_material_requests(requirement_list=None):
    if not requirement_list:
        return []

    return frappe.db.sql(
        """
        select distinct
            'Purchase Request' as event_type,
            'Material Request' as document_type,
            mr.name as document_name,
            mr.status,
            mr.transaction_date as date,
            mr.owner,
            concat('From RL ', mr.paas_requirement_list) as summary
        from `tabMaterial Request` mr
        where mr.paas_requirement_list = %s and mr.docstatus < 2
        """,
        requirement_list,
        as_dict=True,
    )


def _linked_delivery_notes(purchase_order, requirement_list=None):
    conditions = ["dn.docstatus < 2"]
    values = {"purchase_order": purchase_order, "requirement_list": requirement_list}
    conditions.append(
        """(
            dni.against_sales_order = %(purchase_order)s
            or dn.paas_purchase_receipt in (
                select distinct pri.parent
                from `tabPurchase Receipt Item` pri
                where pri.purchase_order = %(purchase_order)s
            )
            or (%(requirement_list)s is not null and dn.paas_requirement_list = %(requirement_list)s)
        )"""
    )
    return frappe.db.sql(
        f"""
        select distinct
            'Delivery Item' as event_type,
            'Delivery Note' as document_type,
            dn.name as document_name,
            dn.status,
            dn.posting_date as date,
            dn.owner,
            concat('Source: ', coalesce(dn.paas_source_document_type, '-')) as summary
        from `tabDelivery Note` dn
        left join `tabDelivery Note Item` dni on dni.parent = dn.name
        where {' and '.join(conditions)}
        """,
        values,
        as_dict=True,
    )


def _linked_purchase_invoices(purchase_order):
    return frappe.db.sql(
        """
        select distinct
            'Purchase Invoice' as event_type,
            'Purchase Invoice' as document_type,
            pi.name as document_name,
            pi.status,
            pi.posting_date as date,
            pi.owner,
            concat('Match: ', coalesce(pi.paas_procurement_match_status, '-'), ', Finance: ', coalesce(pi.paas_finance_handoff_status, '-')) as summary
        from `tabPurchase Invoice` pi
        inner join `tabPurchase Invoice Item` pii on pii.parent = pi.name
        where pii.purchase_order = %s and pi.docstatus < 2
        """,
        purchase_order,
        as_dict=True,
    )


def _linked_invoice_handoffs(purchase_order):
    return frappe.db.sql(
        """
        select distinct
            'Finance Handoff' as event_type,
            'PAAS Invoice Handoff' as document_type,
            fh.name as document_name,
            fh.status,
            coalesce(fh.received_at, fh.sent_at, fh.modified) as date,
            fh.owner,
            concat('Invoice: ', fh.purchase_invoice, ', Status: ', fh.status) as summary
        from `tabPAAS Invoice Handoff` fh
        inner join `tabPurchase Invoice Item` pii on pii.parent = fh.purchase_invoice
        where pii.purchase_order = %s and fh.docstatus < 2
        """,
        purchase_order,
        as_dict=True,
    )


def _workflow_actions(reference_doctype, reference_name):
    if not frappe.db.table_exists("Workflow Action"):
        return []

    return frappe.db.sql(
        """
        select
            'Approval Action' as event_type,
            'Workflow Action' as document_type,
            name as document_name,
            status,
            creation as date,
            owner,
            concat(action, ': ', coalesce(reference_name, '')) as summary
        from `tabWorkflow Action`
        where reference_doctype = %s and reference_name = %s
        """,
        (reference_doctype, reference_name),
        as_dict=True,
    )
