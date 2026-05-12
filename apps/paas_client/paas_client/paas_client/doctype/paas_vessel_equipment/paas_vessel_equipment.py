import frappe
from frappe import _
from frappe.model.document import Document


class PAASVesselEquipment(Document):
    def validate(self):
        if self.side in {"Port", "Starboard"} and not self.serial_number:
            frappe.throw(_("Serial number is required for left/right equipment."))

        if not self.hour_meter_tracked:
            self.current_hour_meter = None

