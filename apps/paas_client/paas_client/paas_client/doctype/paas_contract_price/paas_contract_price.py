import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import set_default_company, validate_doc_company_access


class PAASContractPrice(Document):
    def validate(self):
        set_default_company(self)
        validate_doc_company_access(self)

        if self.unit_price <= 0:
            frappe.throw(_("Contract price must be greater than zero."))

        if self.effective_to and self.effective_to < self.effective_from:
            frappe.throw(_("Effective To cannot be earlier than Effective From."))

        if self.is_active:
            overlap = frappe.db.sql(
                """
                select name
                from `tabPAAS Contract Price`
                where name != %(name)s
                  and docstatus < 2
                  and is_active = 1
                  and company = %(company)s
                  and supplier = %(supplier)s
                  and item_code = %(item_code)s
                  and currency = %(currency)s
                  and effective_from <= coalesce(%(effective_to)s, '9999-12-31')
                  and coalesce(effective_to, '9999-12-31') >= %(effective_from)s
                limit 1
                """,
                {
                    "name": self.name or "",
                    "company": self.company,
                    "supplier": self.supplier,
                    "item_code": self.item_code,
                    "currency": self.currency,
                    "effective_from": self.effective_from,
                    "effective_to": self.effective_to,
                },
            )
            if overlap:
                frappe.throw(
                    _("An active contract price already exists for this company, supplier, item, currency, and period.")
                )
