from paas_client.procurement.reports import purchase_invoice


def execute(filters=None):
    return purchase_invoice(filters)
