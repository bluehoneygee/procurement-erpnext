import frappe
from frappe import _
from frappe.utils import nowdate


@frappe.whitelist()
def make_material_request(requirement_list: str, target_warehouse: str | None = None):
    rl = frappe.get_doc("PAAS Requirement List", requirement_list)
    rl.check_permission("read")

    if rl.docstatus != 1:
        frappe.throw(_("Requirement List must be submitted before creating a Material Request."))

    if not target_warehouse:
        frappe.throw(_("Target warehouse is required to create a Material Request."))

    existing = frappe.db.get_value(
        "Material Request",
        {"paas_requirement_list": rl.name, "docstatus": ["<", 2]},
        "name",
    )
    if existing:
        return {"name": existing, "created": False}

    mr = frappe.new_doc("Material Request")
    mr.material_request_type = "Purchase"
    mr.company = rl.company
    mr.transaction_date = nowdate()
    mr.schedule_date = nowdate()
    mr.paas_requirement_list = rl.name
    mr.paas_vessel = rl.vessel

    for row in rl.items:
        mr.append(
            "items",
            {
                "item_code": row.item_code,
                "qty": row.qty,
                "uom": row.uom,
                "schedule_date": nowdate(),
                "warehouse": target_warehouse,
                "paas_side": row.side,
                "paas_requirement_list_item": row.name,
                "description": row.notes,
            },
        )

    mr.insert()
    return {"name": mr.name, "created": True}
