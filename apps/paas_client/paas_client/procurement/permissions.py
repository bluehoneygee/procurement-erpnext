from paas_client.procurement.access import company_query_condition_for


def requirement_list_query(user):
    return company_query_condition_for("PAAS Requirement List", user)


def vessel_query(user):
    return company_query_condition_for("PAAS Vessel", user)


def vessel_equipment_query(user):
    return company_query_condition_for("PAAS Vessel Equipment", user)


def hour_meter_batch_query(user):
    return company_query_condition_for("PAAS Hour Meter Batch", user)


def price_comparison_query(user):
    return company_query_condition_for("PAAS Price Comparison", user)


def contract_price_query(user):
    return company_query_condition_for("PAAS Contract Price", user)


def approval_matrix_query(user):
    return company_query_condition_for("PAAS Approval Matrix", user)


def approval_audit_query(user):
    return company_query_condition_for("PAAS Approval Audit", user)


def approval_delegation_query(user):
    return company_query_condition_for("PAAS Approval Delegation", user)


def invoice_handoff_query(user):
    return company_query_condition_for("PAAS Invoice Handoff", user)


def material_request_query(user):
    return company_query_condition_for("Material Request", user)


def purchase_order_query(user):
    return company_query_condition_for("Purchase Order", user)


def purchase_receipt_query(user):
    return company_query_condition_for("Purchase Receipt", user)


def purchase_invoice_query(user):
    return company_query_condition_for("Purchase Invoice", user)


def delivery_note_query(user):
    return company_query_condition_for("Delivery Note", user)
