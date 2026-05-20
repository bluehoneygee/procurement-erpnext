from paas_client.procurement.reports import double_procurement_warning


def execute(filters=None):
    return double_procurement_warning(filters)
