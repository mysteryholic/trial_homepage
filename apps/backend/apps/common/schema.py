def exclude_non_public_api(endpoints):
    """Keep Wagtail's internal admin API out of the public storefront schema."""
    return [
        endpoint
        for endpoint in endpoints
        if endpoint[0].startswith("/api/") or endpoint[0] == "/api/health"
    ]

