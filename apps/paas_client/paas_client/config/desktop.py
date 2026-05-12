from frappe import _


def get_data():
    return [
        {
            "module_name": "PAAS Client",
            "category": "Modules",
            "label": _("PAAS Client"),
            "color": "#1F6F8B",
            "icon": "octicon octicon-organization",
            "type": "module",
            "description": _("Maritime procurement, vessel, hour meter, and invoice handoff."),
        }
    ]

