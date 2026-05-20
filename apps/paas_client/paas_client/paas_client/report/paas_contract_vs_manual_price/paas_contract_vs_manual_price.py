from paas_client.procurement.reports import contract_vs_manual_price


def execute(filters=None):
    return contract_vs_manual_price(filters)
