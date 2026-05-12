import frappe
from frappe import _
from frappe.model.document import Document


class PAASPriceComparison(Document):
    def validate(self):
        selected = [row for row in self.offers if row.is_selected]
        if not selected:
            frappe.throw(_("At least one vendor offer must be selected."))

        for row in selected:
            supplier_disabled = frappe.db.get_value("Supplier", row.supplier, "disabled")
            if supplier_disabled:
                frappe.throw(_("Selected supplier {0} is disabled.").format(row.supplier))

            cheapest = min(
                (
                    offer.effective_total
                    for offer in self.offers
                    if offer.item_code == row.item_code and offer.effective_total is not None
                ),
                default=row.effective_total,
            )
            if row.effective_total > cheapest and not row.selection_reason:
                frappe.throw(_("Selection reason is required when selected offer is not cheapest."))

