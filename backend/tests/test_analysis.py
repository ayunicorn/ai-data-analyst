import pandas as pd
from app.analysis import analyze_dataframe, infer_dates


def test_analysis_finds_quality_signals_and_charts():
    df = pd.DataFrame(
        {
            "date": ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04", "2026-01-05"],
            "region": ["North", "South", "North", None, "West"],
            "sales": [100, 110, 105, 115, 1000],
            "units": [10, 11, 10, 12, 100],
        }
    )
    result = analyze_dataframe(df)
    assert result["overview"]["rows"] == 5
    assert result["overview"]["date_columns"] == ["date"]
    assert next(item for item in result["missing_values"] if item["column"] == "region")["count"] == 1
    assert result["correlations"][0]["value"] > 0.9
    assert {chart["type"] for chart in result["charts"]} >= {
        "histogram",
        "bar",
        "heatmap",
        "line",
        "scatter",
        "box",
    }


def test_infer_dates_does_not_convert_regular_text():
    converted, dates = infer_dates(pd.DataFrame({"label": ["red", "blue", "green"]}))
    assert dates == []
    assert not pd.api.types.is_datetime64_any_dtype(converted["label"])


def test_constant_numeric_columns_are_json_safe():
    result = analyze_dataframe(pd.DataFrame({"constant": [5, 5, 5], "value": [1, 2, 3]}))
    heatmap = next(chart for chart in result["charts"] if chart["type"] == "heatmap")
    assert any(value is None for row in heatmap["data"][0]["z"] for value in row)
    assert result["outliers"][0]["count"] == 0


def test_missingness_chart_is_only_added_when_needed():
    complete = analyze_dataframe(pd.DataFrame({"value": [1, 2, 3]}))
    incomplete = analyze_dataframe(pd.DataFrame({"value": [1, None, 3]}))
    assert "missingness" not in {chart["id"] for chart in complete["charts"]}
    assert "missingness" in {chart["id"] for chart in incomplete["charts"]}
