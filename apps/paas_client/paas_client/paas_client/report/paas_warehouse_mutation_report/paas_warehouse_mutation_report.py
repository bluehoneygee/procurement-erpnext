from paas_client.procurement.reports import warehouse_mutation_report


def execute(filters=None):
    return warehouse_mutation_report(filters)
