from trends import overall_kpis, spend_by_category


def test_overall_kpis_known_supplier(fixture_supplier):
    kpis = overall_kpis()
    # fixture inserts 10 purchases at $1000 each = $10,000 minimum contribution
    assert kpis["total_orders"] >= 10
    assert kpis["total_spend"] >= 10000


def test_spend_by_category_includes_fixture_category(fixture_supplier):
    df = spend_by_category()
    assert "IT Equipment" in df["category"].values
    it_row = df[df["category"] == "IT Equipment"].iloc[0]
    assert it_row["total_spend"] >= 10000
