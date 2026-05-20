from paas_client.procurement.reports import invoice_handoff


def execute(filters=None):
    return invoice_handoff(filters)
