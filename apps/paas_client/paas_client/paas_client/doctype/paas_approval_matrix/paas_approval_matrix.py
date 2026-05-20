import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import validate_doc_company_access


class PAASApprovalMatrix(Document):
    def validate(self):
        validate_doc_company_access(self)

        if self.threshold_amount < 0:
            frappe.throw(_("Threshold Amount cannot be negative."))

        duplicate = frappe.db.exists(
            "PAAS Approval Matrix",
            {
                "name": ["!=", self.name or ""],
                "company": self.company,
                "document_type": self.document_type,
                "department": self.department,
                "location": self.location,
                "procurement_category": self.procurement_category,
                "currency": self.currency,
                "threshold_amount": self.threshold_amount,
                "approval_level": self.approval_level,
                "is_active": 1,
            },
        )
        if duplicate and self.is_active:
            frappe.throw(_("An active approval matrix row already exists for this scope."))
