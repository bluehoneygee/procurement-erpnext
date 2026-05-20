from paas_client.procurement.reports import manual_vendor_offer


def execute(filters=None):
    return manual_vendor_offer(filters)
