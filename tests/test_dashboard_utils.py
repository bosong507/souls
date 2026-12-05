import json
import pytest

try:
    from dashboard_utils import compute_city_chart as compute_city_chart_root
except Exception:
    compute_city_chart_root = None

try:
    from house.dashboard_utils import compute_city_chart as compute_city_chart_house
except Exception:
    compute_city_chart_house = None


def test_compute_city_chart_basic_root():
    if compute_city_chart_root is None:
        pytest.skip("dashboard_utils not available in root path for test")
    city_stats = [ { 'city': 'A', 'count': 10 }, { 'city': 'B', 'count': 5 } ]
    res = compute_city_chart_root(city_stats, max(c['count'] for c in city_stats))
    assert isinstance(res, list)
    assert res[0]['city'] == 'A' and res[1]['city'] == 'B'
    assert 'width' in res[0] and res[0]['width'] >= 0


def test_compute_city_chart_empty_root():
    if compute_city_chart_root is None:
        pytest.skip("dashboard_utils not available in root path for test")
    res = compute_city_chart_root([], 0)
    assert res == []


def test_compute_city_chart_basic_house():
    if compute_city_chart_house is None:
        pytest.skip("house.dashboard_utils not available for test")
    city_stats = [ { 'city': 'X', 'count': 8 }, { 'city': 'Y', 'count': 4 } ]
    res = compute_city_chart_house(city_stats, max(c['count'] for c in city_stats))
    assert len(res) == 2
    assert res[0]['city'] == 'X' and res[0]['width'] >= 0
