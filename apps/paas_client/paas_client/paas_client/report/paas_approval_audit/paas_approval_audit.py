from paas_client.procurement.reports import approval_audit


def execute(filters=None):
    return approval_audit(filters)
