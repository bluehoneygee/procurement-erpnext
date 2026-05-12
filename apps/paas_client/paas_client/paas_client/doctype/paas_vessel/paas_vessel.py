import frappe
from frappe import _
from frappe.model.document import Document


class PAASVessel(Document):
    def validate(self):
        if self.vessel_type == "Barge" and not self.size_feet:
            frappe.throw(_("Size feet is required for Barge."))

        if self.vessel_type == "Tugboat":
            self.size_feet = None

