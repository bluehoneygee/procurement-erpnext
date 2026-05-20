app_name = "paas_client"
app_title = "PAAS Client"
app_publisher = "PAAS"
app_description = "Maritime procurement extensions for ERPNext"
app_email = "dev@example.com"
app_license = "MIT"

app_include_js = []
app_include_css = ["/assets/paas_client/css/paas_branding.css"]

doctype_js = {
    "PAAS Requirement List": "public/js/paas_requirement_list.js",
    "Purchase Order": "public/js/purchase_order.js",
}

doc_events = {
    "Material Request": {
        "validate": "paas_client.procurement.validators.validate_material_request",
    },
    "Purchase Order": {
        "validate": "paas_client.procurement.validators.validate_purchase_order",
        "on_update_after_submit": "paas_client.procurement.validators.validate_purchase_order_revision",
    },
    "Purchase Receipt": {
        "validate": "paas_client.procurement.validators.validate_purchase_receipt",
    },
    "Purchase Invoice": {
        "validate": "paas_client.procurement.validators.validate_purchase_invoice",
    },
    "Delivery Note": {
        "validate": "paas_client.procurement.validators.validate_delivery_note",
    },
}

permission_query_conditions = {
    "PAAS Requirement List": "paas_client.procurement.permissions.requirement_list_query",
    "PAAS Vessel": "paas_client.procurement.permissions.vessel_query",
    "PAAS Vessel Equipment": "paas_client.procurement.permissions.vessel_equipment_query",
    "PAAS Hour Meter Batch": "paas_client.procurement.permissions.hour_meter_batch_query",
    "PAAS Price Comparison": "paas_client.procurement.permissions.price_comparison_query",
    "PAAS Contract Price": "paas_client.procurement.permissions.contract_price_query",
    "PAAS Approval Matrix": "paas_client.procurement.permissions.approval_matrix_query",
    "PAAS Approval Audit": "paas_client.procurement.permissions.approval_audit_query",
    "PAAS Approval Delegation": "paas_client.procurement.permissions.approval_delegation_query",
    "PAAS Invoice Handoff": "paas_client.procurement.permissions.invoice_handoff_query",
    "Material Request": "paas_client.procurement.permissions.material_request_query",
    "Purchase Order": "paas_client.procurement.permissions.purchase_order_query",
    "Purchase Receipt": "paas_client.procurement.permissions.purchase_receipt_query",
    "Purchase Invoice": "paas_client.procurement.permissions.purchase_invoice_query",
    "Delivery Note": "paas_client.procurement.permissions.delivery_note_query",
}

fixtures = ["Custom Field"]

after_migrate = "paas_client.procurement.setup.after_migrate"
