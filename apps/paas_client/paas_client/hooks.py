app_name = "paas_client"
app_title = "PAAS Client"
app_publisher = "PAAS"
app_description = "Maritime procurement extensions for ERPNext"
app_email = "dev@example.com"
app_license = "MIT"

app_include_js = []
app_include_css = []

doctype_js = {
    "PAAS Requirement List": "public/js/paas_requirement_list.js",
    "Purchase Order": "public/js/purchase_order.js",
}

doc_events = {
    "Purchase Order": {
        "validate": "paas_client.procurement.validators.validate_purchase_order",
        "on_update_after_submit": "paas_client.procurement.validators.validate_purchase_order_revision",
    },
    "Purchase Invoice": {
        "validate": "paas_client.procurement.validators.validate_purchase_invoice",
    },
    "Delivery Note": {
        "validate": "paas_client.procurement.validators.validate_delivery_note",
    },
}

fixtures = ["Custom Field"]

after_migrate = "paas_client.procurement.setup.after_migrate"
