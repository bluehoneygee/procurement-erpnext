from paas_client.procurement.reports import warehouse_item_list


def execute(filters=None):
    return warehouse_item_list(filters)
