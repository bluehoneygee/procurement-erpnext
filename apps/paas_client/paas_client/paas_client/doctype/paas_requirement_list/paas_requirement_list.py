import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import set_default_company, validate_doc_company_access


class PAASRequirementList(Document):
    def validate(self):
        set_default_company(self)
        validate_doc_company_access(self)

        if not self.items:
            frappe.throw(_("At least one requirement item is required."))

        for row in self.items:
            if row.qty <= 0:
                frappe.throw(_("Quantity must be greater than zero for item {0}.").format(row.item_code))

            if row.is_engine_part and row.side == "None":
                frappe.throw(_("Side is required for engine part item {0}.").format(row.item_code))

    def before_submit(self):
        if self.workflow_state and self.workflow_state not in {"Approved", "Submitted"}:
            frappe.throw(_("Requirement List can only be submitted from Approved state."))
