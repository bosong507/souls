"""dashboard 城市分布图表宽度计算的单元测试。

被测代码：house/dashboard_utils.py（纯函数，不依赖 Flask，可直接导入）
"""
import sys
from pathlib import Path

HOUSE_DIR = Path(__file__).resolve().parent.parent / 'house'
if str(HOUSE_DIR) not in sys.path:
    sys.path.insert(0, str(HOUSE_DIR))

from dashboard_utils import compute_city_chart  # noqa: E402


def test_basic_proportions():
    """最大值的柱宽应为 100%，其余按比例缩放。"""
    stats = [{'city': 'A', 'count': 10}, {'city': 'B', 'count': 5}]
    result = compute_city_chart(stats, 10)

    assert len(result) == 2
    assert result[0]['city'] == 'A'
    assert result[0]['width'] == 100
    assert result[1]['width'] == 50


def test_empty_returns_empty_list():
    assert compute_city_chart([], 0) == []


def test_zero_max_count_no_division_by_zero():
    """max_count 为 0 时应兜底为 1，不能抛 ZeroDivisionError。"""
    result = compute_city_chart([{'city': 'A', 'count': 0}], 0)

    assert len(result) == 1
    assert result[0]['width'] == 0


def test_width_clamped_to_100():
    """count 超过 max_count 时宽度封顶在 100。"""
    result = compute_city_chart([{'city': 'A', 'count': 100}], 10)

    assert result[0]['width'] == 100


def test_preserves_order_and_returns_new_list():
    stats = [{'city': 'A', 'count': 3}, {'city': 'B', 'count': 6}]
    result = compute_city_chart(stats, 6)

    assert [r['city'] for r in result] == ['A', 'B']
    assert result is not stats
