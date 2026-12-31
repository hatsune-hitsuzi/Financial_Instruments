from datetime import datetime, timezone
from unittest.mock import Mock, patch

import pytest

import Product


def test_expiration_code():
    assert Product.convert_to_expiration_code("202601") == "F26"
    assert Product.convert_to_expiration_code("202612") == "Z26"


def test_invalid_month():
    assert Product.convert_to_expiration_code("202613") is None


@pytest.mark.parametrize("now, expected", [
    # 周一 -> 上周五
    (datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc), "20261211"),
    # 圣诞节后的周一 -> 12 月 24 日
    (datetime(2026, 12, 28, 17, 0, tzinfo=timezone.utc), "20261224"),
    # UTC 已经是周三，纽约还是周二 -> 周一
    (datetime(2026, 12, 16, 2, 0, tzinfo=timezone.utc), "20261214"),
    # 夏令时：UTC 04:30 是纽约 00:30，已经是周三 -> 周二
    (datetime(2026, 7, 15, 4, 30, tzinfo=timezone.utc), "20260714"),
])
def test_previous_trading_date(now, expected):
    assert Product.get_previous_us_trading_date(now) == expected


def test_request_sends_date_string():
    response = Mock(status_code=200)
    response.json.return_value = {"monthData": []}
    with patch.object(Product.requests, "get", return_value=response) as get:
        Product.fetch_option_data("Z26")

    trade_date = get.call_args.kwargs["params"]["tradedate"]
    assert isinstance(trade_date, str)
    datetime.strptime(trade_date, "%Y%m%d")
