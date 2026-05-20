import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import validate_doc_company_access


class PAASPriceComparison(Document):
    def validate(self):
        self.company = frappe.db.get_value("PAAS Requirement List", self.requirement_list, "company")
        validate_doc_company_access(self)

        selected_by_item = {}
        for row in self.offers:
            self._validate_offer_basics(row)

            if row.price_source == "Contract Price":
                self._validate_contract_price(row)
            elif row.contract_price:
                frappe.throw(_("Contract Price must be empty for manual offer {0}.").format(row.item_code))

            row.effective_total = (row.qty or 0) * (row.unit_price or 0) + (row.tax_amount or 0) + (row.other_cost or 0)
            if row.is_selected:
                if row.item_code in selected_by_item:
                    frappe.throw(_("Only one selected vendor offer is allowed for item {0}.").format(row.item_code))
                selected_by_item[row.item_code] = row

        selected = [row for row in self.offers if row.is_selected]
        if not selected:
            frappe.throw(_("At least one vendor offer must be selected."))

        offered_items = {row.item_code for row in self.offers if row.item_code}
        missing_selected_items = sorted(offered_items - set(selected_by_item))
        if missing_selected_items:
            frappe.throw(_("Each item must have one selected vendor offer: {0}").format(", ".join(missing_selected_items)))

        for row in selected:
            supplier_disabled, approval_status = frappe.db.get_value(
                "Supplier",
                row.supplier,
                ["disabled", "paas_vendor_approval_status"],
            )
            if supplier_disabled:
                frappe.throw(_("Selected supplier {0} is disabled.").format(row.supplier))
            if approval_status and approval_status != "Approved":
                frappe.throw(_("Selected supplier {0} must be approved before PO creation.").format(row.supplier))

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

    def _validate_offer_basics(self, row):
        if (row.qty or 0) <= 0:
            frappe.throw(_("Quantity must be greater than zero for offer {0}.").format(row.item_code))
        if (row.unit_price or 0) <= 0 and row.price_source != "Contract Price":
            frappe.throw(_("Manual unit price must be greater than zero for offer {0}.").format(row.item_code))
        if (row.tax_amount or 0) < 0 or (row.other_cost or 0) < 0:
            frappe.throw(_("Tax Amount and Other Cost cannot be negative for offer {0}.").format(row.item_code))
        if row.lead_time_days is not None and row.lead_time_days < 0:
            frappe.throw(_("Lead Time Days cannot be negative for offer {0}.").format(row.item_code))

    def _validate_contract_price(self, row):
        if not row.contract_price:
            frappe.throw(_("Contract Price is required for offer {0}.").format(row.item_code))

        contract = frappe.get_doc("PAAS Contract Price", row.contract_price)
        row.unit_price = contract.unit_price
        row.currency = contract.currency

        if contract.docstatus == 2 or not contract.is_active:
            frappe.throw(_("Contract Price {0} is not active.").format(contract.name))

        if contract.company != self.company:
            frappe.throw(_("Contract Price {0} belongs to a different company.").format(contract.name))
        if contract.supplier != row.supplier:
            frappe.throw(_("Contract Price {0} belongs to a different supplier.").format(contract.name))
        if contract.item_code != row.item_code:
            frappe.throw(_("Contract Price {0} belongs to a different item.").format(contract.name))
        if contract.currency != row.currency:
            frappe.throw(_("Contract Price {0} belongs to a different currency.").format(contract.name))
        if contract.effective_from > self.comparison_date:
            frappe.throw(_("Contract Price {0} is not yet effective.").format(contract.name))
        if contract.effective_to and contract.effective_to < self.comparison_date:
            frappe.throw(_("Contract Price {0} has expired.").format(contract.name))
