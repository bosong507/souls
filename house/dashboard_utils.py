def compute_city_chart(city_stats, max_count):
    """Compute width percentages for city distribution bars.

    city_stats: iterable of dicts with keys 'city' and 'count'
    max_count: maximum count for normalization
    Returns a new list with dictionaries: {'city': ..., 'count': ..., 'width': int}
    """
    if not city_stats:
        return []
    max_count = max(max_count or 0, 1)
    result = []
    for item in city_stats:
        c = int(item.get('count', 0))
        width = int((c / max_count) * 100)
        result.append({'city': item.get('city', ''), 'count': c, 'width': max(0, min(100, width))})
    return result
