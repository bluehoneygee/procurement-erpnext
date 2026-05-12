from paas_client.procurement.reports import po_detailed


def execute(filters=None):
    return po_detailed(filters)
