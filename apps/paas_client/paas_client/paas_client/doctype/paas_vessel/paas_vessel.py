import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import set_default_company, validate_doc_company_access


class PAASVessel(Document):
    def validate(self):
        set_default_company(self)
        validate_doc_company_access(self)

        if self.vessel_type == "Barge" and not self.size_feet:
            frappe.throw(_("Size feet is required for Barge."))

        if self.vessel_type == "Tugboat":
            self.size_feet = None
