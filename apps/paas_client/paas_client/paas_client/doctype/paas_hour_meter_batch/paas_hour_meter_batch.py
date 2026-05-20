import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import validate_doc_company_access


class PAASHourMeterBatch(Document):
    def validate(self):
        self.company = frappe.db.get_value("PAAS Vessel", self.vessel, "company")
        validate_doc_company_access(self)

        seen = set()
        if not self.logs:
            frappe.throw(_("At least one hour meter log is required."))

        for row in self.logs:
            if row.equipment in seen:
                frappe.throw(_("Equipment {0} is duplicated in hour meter logs.").format(row.equipment))
            seen.add(row.equipment)

            equipment_vessel, equipment_company = frappe.db.get_value(
                "PAAS Vessel Equipment",
                row.equipment,
                ["vessel", "company"],
            )
            if equipment_vessel != self.vessel:
                frappe.throw(_("Equipment {0} does not belong to vessel {1}.").format(row.equipment, self.vessel))
            if equipment_company and equipment_company != self.company:
                frappe.throw(_("Equipment {0} belongs to a different company.").format(row.equipment))

            previous = frappe.db.get_value(
                "PAAS Vessel Equipment",
                row.equipment,
                "current_hour_meter",
            )
            if previous is not None and row.total_hour < previous and not row.reset_flag:
                frappe.throw(
                    _("Total hour for {0} cannot be lower than current hour meter without reset flag.").format(
                        row.equipment
                    )
                )

            if row.is_override and not row.override_reason:
                frappe.throw(_("Override reason is required for equipment {0}.").format(row.equipment))

    def on_submit(self):
        for row in self.logs:
            frappe.db.set_value("PAAS Vessel Equipment", row.equipment, "current_hour_meter", row.total_hour)
