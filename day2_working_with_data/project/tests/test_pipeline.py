import json

import pytest

from order_analytics.cli import main
from order_analytics.loader import DataFileError, read_csv_as_text


def test_read_csv_as_text_keeps_everything_as_text(data_dir):
    df = read_csv_as_text(data_dir / "orders_messy.csv")
    assert len(df) == 288
    assert df["qty"].map(type).eq(str).all()
    assert (df["qty"] == "").any()  # blanks stay "" instead of NaN


def test_read_csv_as_text_missing_file(tmp_path):
    with pytest.raises(DataFileError):
        read_csv_as_text(tmp_path / "nope.csv")


def run_cli(data_dir, out_dir, *extra):
    return main(
        [
            str(data_dir / "orders_messy.csv"),
            "--products",
            str(data_dir / "products.csv"),
            "--customers",
            str(data_dir / "customers.csv"),
            "--out",
            str(out_dir),
            "--log-level",
            "ERROR",
            *extra,
        ]
    )


def test_end_to_end(data_dir, tmp_path):
    assert run_cli(data_dir, tmp_path) == 0
    for name in [
        "summary.json",
        "clean_orders.csv",
        "rejected_rows.csv",
        "top_products.csv",
        "monthly_revenue.png",
    ]:
        assert (tmp_path / name).is_file(), f"{name} was not written"

    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["orders"] == 209
    assert summary["revenue"] == pytest.approx(17970.90)
    assert summary["profit"] == pytest.approx(8682.40)
    assert summary["rejected_rows"] == 12
    assert summary["top_products"][0]["sku"] == "SKU-104"
    assert list(summary["revenue_by_region"])[0] == "West"
    assert len(summary["monthly_revenue"]) == 6


def test_top_option(data_dir, tmp_path):
    assert run_cli(data_dir, tmp_path, "--top", "3") == 0
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert len(summary["top_products"]) == 3


def test_missing_input_returns_error_code(data_dir, tmp_path):
    assert (
        main([str(tmp_path / "missing.csv"), "--products", "x", "--customers", "y"])
        == 1
    )
