import math
from typing import Any

import numpy as np
import pandas as pd

PALETTE = ["#7C5CFC", "#20C997", "#FFB454", "#F06595", "#4DABF7", "#845EF7"]


def _clean(value: Any) -> Any:
    if value is None or (isinstance(value, float) and (math.isnan(value) or math.isinf(value))):
        return None
    if isinstance(value, (np.integer, np.floating)):
        return _clean(value.item())
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return value


def infer_dates(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    converted = df.copy()
    date_columns: list[str] = []
    for column in converted.select_dtypes(include=["object", "string"]).columns:
        non_null = converted[column].dropna()
        if non_null.empty:
            continue
        parsed = pd.to_datetime(non_null, errors="coerce", format="mixed")
        if parsed.notna().mean() >= 0.8:
            converted[column] = pd.to_datetime(converted[column], errors="coerce", format="mixed")
            date_columns.append(str(column))
    return converted, date_columns


def detect_outliers(df: pd.DataFrame) -> list[dict[str, Any]]:
    results = []
    for column in df.select_dtypes(include=np.number).columns:
        values = df[column].dropna()
        if values.empty:
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        count = int(((values < lower) | (values > upper)).sum()) if iqr > 0 else 0
        results.append(
            {
                "column": str(column),
                "count": count,
                "percentage": round(count / len(values) * 100, 2),
                "lower_bound": _clean(round(float(lower), 3)),
                "upper_bound": _clean(round(float(upper), 3)),
            }
        )
    return sorted(results, key=lambda item: item["count"], reverse=True)


def _chart(
    chart_id: str,
    title: str,
    chart_type: str,
    data: list[dict[str, Any]],
    layout: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {"id": chart_id, "title": title, "type": chart_type, "data": data, "layout": layout or {}}


def build_charts(df: pd.DataFrame, date_columns: list[str]) -> list[dict[str, Any]]:
    charts: list[dict[str, Any]] = []
    numeric = list(df.select_dtypes(include=np.number).columns)
    categorical = [
        column
        for column in df.columns
        if column not in numeric
        and column not in date_columns
        and 1 < df[column].nunique(dropna=True) <= min(30, max(2, len(df) // 2))
    ]

    for column in numeric[:2]:
        values = [_clean(v) for v in df[column].dropna().tolist()]
        charts.append(
            _chart(
                f"hist-{column}",
                f"Distribution of {column}",
                "histogram",
                [
                    {
                        "x": values,
                        "type": "histogram",
                        "marker": {"color": PALETTE[len(charts) % len(PALETTE)]},
                        "name": str(column),
                    }
                ],
                {"xaxis": {"title": str(column)}, "yaxis": {"title": "Count"}},
            )
        )

    for column in categorical[:2]:
        counts = df[column].fillna("Missing").astype(str).value_counts().head(10)
        charts.append(
            _chart(
                f"bar-{column}",
                f"Top {column} values",
                "bar",
                [
                    {
                        "x": counts.index.tolist(),
                        "y": counts.values.tolist(),
                        "type": "bar",
                        "marker": {"color": PALETTE},
                        "name": str(column),
                    }
                ],
                {"xaxis": {"title": str(column)}, "yaxis": {"title": "Rows"}},
            )
        )

    if len(numeric) >= 2:
        corr = df[numeric].corr().round(3)
        charts.append(
            _chart(
                "correlation",
                "Correlation heatmap",
                "heatmap",
                [
                    {
                        "z": [[_clean(value) for value in row] for row in corr.to_numpy()],
                        "x": [str(c) for c in corr.columns],
                        "y": [str(c) for c in corr.index],
                        "type": "heatmap",
                        "colorscale": [[0, "#F06595"], [0.5, "#16182A"], [1, "#20C997"]],
                        "zmid": 0,
                    }
                ],
            )
        )
        pairs = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool)).stack().dropna()
        if not pairs.empty:
            left, right = pairs.abs().idxmax()
            points = df[[left, right]].dropna().head(5_000)
            charts.append(
                _chart(
                    "strongest-relationship",
                    f"{left} vs {right}",
                    "scatter",
                    [
                        {
                            "x": [_clean(value) for value in points[left]],
                            "y": [_clean(value) for value in points[right]],
                            "type": "scattergl",
                            "mode": "markers",
                            "marker": {"color": PALETTE[0], "opacity": 0.65, "size": 7},
                            "name": f"r = {corr.loc[left, right]:.2f}",
                        }
                    ],
                    {"xaxis": {"title": str(left)}, "yaxis": {"title": str(right)}},
                )
            )

    if numeric:
        box_columns = numeric[: min(4, len(numeric))]
        charts.append(
            _chart(
                "numeric-spread",
                "Numeric spread and potential outliers",
                "box",
                [
                    {
                        "y": [_clean(value) for value in df[column].dropna().head(5_000)],
                        "type": "box",
                        "name": str(column),
                        "marker": {"color": PALETTE[index % len(PALETTE)]},
                        "boxpoints": "outliers",
                    }
                    for index, column in enumerate(box_columns)
                ],
                {"yaxis": {"title": "Value"}, "showlegend": False},
            )
        )

    missing_counts = df.isna().sum()
    missing_counts = missing_counts[missing_counts > 0].sort_values(ascending=False).head(10)
    if not missing_counts.empty:
        charts.append(
            _chart(
                "missingness",
                "Missing values by column",
                "bar",
                [
                    {
                        "x": [str(column) for column in missing_counts.index],
                        "y": missing_counts.tolist(),
                        "type": "bar",
                        "marker": {"color": PALETTE[3]},
                        "name": "Missing rows",
                    }
                ],
                {"yaxis": {"title": "Missing rows"}},
            )
        )

    if date_columns and numeric:
        date_col, value_col = date_columns[0], numeric[0]
        trend = df[[date_col, value_col]].dropna().sort_values(date_col)
        trend = trend.groupby(date_col, as_index=False)[value_col].mean()
        if len(trend) > 100:
            trend = trend.set_index(date_col)[value_col].resample("ME").mean().reset_index()
        charts.append(
            _chart(
                "trend",
                f"{value_col} over time",
                "line",
                [
                    {
                        "x": [v.isoformat() for v in trend[date_col]],
                        "y": [_clean(v) for v in trend[value_col]],
                        "type": "scatter",
                        "mode": "lines+markers",
                        "line": {"color": PALETTE[1], "width": 3},
                        "name": str(value_col),
                    }
                ],
                {"xaxis": {"title": str(date_col)}, "yaxis": {"title": str(value_col)}},
            )
        )
    return charts


def analyze_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    df, date_columns = infer_dates(df)
    numeric = list(df.select_dtypes(include=np.number).columns)
    missing = [
        {
            "column": str(c),
            "count": int(df[c].isna().sum()),
            "percentage": round(float(df[c].isna().mean() * 100), 2),
        }
        for c in df.columns
    ]
    columns = [
        {
            "name": str(c),
            "dtype": str(df[c].dtype),
            "unique": int(df[c].nunique(dropna=True)),
            "missing": int(df[c].isna().sum()),
        }
        for c in df.columns
    ]
    statistics: list[dict[str, Any]] = []
    if numeric:
        desc = df[numeric].describe().T
        for column, row in desc.iterrows():
            statistics.append(
                {"column": str(column), **{k: _clean(round(float(v), 3)) for k, v in row.items()}}
            )

    correlations: list[dict[str, Any]] = []
    if len(numeric) >= 2:
        matrix = df[numeric].corr()
        for i, left in enumerate(numeric):
            for right in numeric[i + 1 :]:
                value = matrix.loc[left, right]
                if pd.notna(value):
                    correlations.append(
                        {"left": str(left), "right": str(right), "value": round(float(value), 3)}
                    )
        correlations.sort(key=lambda item: abs(item["value"]), reverse=True)

    duplicate_rows = int(df.duplicated().sum())
    memory_bytes = int(df.memory_usage(deep=True).sum())
    return {
        "overview": {
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "missing_cells": int(df.isna().sum().sum()),
            "duplicate_rows": duplicate_rows,
            "numeric_columns": len(numeric),
            "categorical_columns": len(df.columns) - len(numeric) - len(date_columns),
            "date_columns": date_columns,
            "memory_kb": round(memory_bytes / 1024, 1),
        },
        "columns": columns,
        "missing_values": sorted(missing, key=lambda item: item["percentage"], reverse=True),
        "statistics": statistics,
        "correlations": correlations[:10],
        "outliers": detect_outliers(df),
        "charts": build_charts(df, date_columns),
    }
