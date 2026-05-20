import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import validate_doc_company_access


class PAASApprovalDelegation(Document):
    def validate(self):
        validate_doc_company_access(self)

        if self.delegator == self.delegate_user:
            frappe.throw(_("Delegator and Delegate User cannot be the same."))
        if self.to_date < self.from_date:
            frappe.throw(_("To Date cannot be earlier than From Date."))

        delegator_roles = set(frappe.get_roles(self.delegator))
        delegate_roles = set(frappe.get_roles(self.delegate_user))
        approval_roles = {"Purchase Manager", "Stock Manager", "System Manager"}
        if not delegator_roles.intersection(approval_roles):
            frappe.throw(_("Delegator must have an approval role."))
        if not delegate_roles.intersection(delegator_roles.intersection(approval_roles)):
            frappe.throw(_("Delegate User must have an equivalent approval role."))
