from paas_client.procurement.reports import price_comparison


def execute(filters=None):
    return price_comparison(filters)
