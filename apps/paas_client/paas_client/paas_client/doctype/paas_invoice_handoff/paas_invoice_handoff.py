import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import validate_doc_company_access


class PAASInvoiceHandoff(Document):
    def validate(self):
        self.company = frappe.db.get_value("Purchase Invoice", self.purchase_invoice, "company")
        validate_doc_company_access(self)

        match_status = frappe.db.get_value(
            "Purchase Invoice",
            self.purchase_invoice,
            "paas_procurement_match_status",
        )
        if self.status in {"Ready for Finance", "Sent to Finance", "Finance Received"} and match_status != "Matched":
            frappe.throw(_("Purchase Invoice must be matched before handoff to Finance."))

        if self.status == "Rejected by Finance" and not self.rejection_reason:
            frappe.throw(_("Rejection reason is required when Finance rejects a handoff."))

        if self.status in {"Sent to Finance", "Finance Received"}:
            self.sent_by = self.sent_by or frappe.session.user
            self.sent_at = self.sent_at or frappe.utils.now()

        if self.status == "Finance Received":
            self.received_by = self.received_by or frappe.session.user
            self.received_at = self.received_at or frappe.utils.now()

        if self.status == "Cancelled" and not self.notes:
            frappe.throw(_("Notes are required when cancelling a Finance Handoff."))
