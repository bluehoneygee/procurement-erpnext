from paas_client.procurement.reports import procurement_kpi


def execute(filters=None):
    return procurement_kpi(filters)
