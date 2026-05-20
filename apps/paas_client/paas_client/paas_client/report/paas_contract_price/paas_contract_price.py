from paas_client.procurement.reports import contract_price


def execute(filters=None):
    return contract_price(filters)
