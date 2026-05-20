import frappe
from frappe import _
from frappe.model.document import Document

from paas_client.procurement.access import validate_doc_company_access


class PAASVesselEquipment(Document):
    def validate(self):
        self.company = frappe.db.get_value("PAAS Vessel", self.vessel, "company")
        validate_doc_company_access(self)

        if self.side in {"Port", "Starboard"} and not self.serial_number:
            frappe.throw(_("Serial number is required for left/right equipment."))

        if not self.hour_meter_tracked:
            self.current_hour_meter = None
