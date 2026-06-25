from pathlib import Path
from typing import Any


def create_markdown_report(result: dict[str, Any], output_path: Path) -> Path:
    overview, insights = result["overview"], result["insights"]
    lines = [
        f"# Data Analysis Report: {result['filename']}",
        "",
        f"_Generated {result['created_at']}_",
        "",
        "## Executive summary",
        "",
        insights["executive_summary"],
        "",
        "## Dataset overview",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Rows | {overview['rows']:,} |",
        f"| Columns | {overview['columns']} |",
        f"| Missing cells | {overview['missing_cells']:,} |",
        f"| Duplicate rows | {overview['duplicate_rows']:,} |",
        f"| Memory | {overview['memory_kb']} KB |",
        "",
        "## Key insights",
        "",
        *[f"- {item}" for item in insights["key_insights"]],
        "",
        "## Business recommendations",
        "",
        *[f"{index}. {item}" for index, item in enumerate(insights["recommendations"], 1)],
        "",
        "## Missing values",
        "",
        "| Column | Missing | Percentage |",
        "|---|---:|---:|",
        *[
            f"| {item['column']} | {item['count']} | {item['percentage']}% |"
            for item in result["missing_values"]
        ],
        "",
        "## Potential outliers (IQR method)",
        "",
        "| Column | Count | Percentage |",
        "|---|---:|---:|",
        *[f"| {item['column']} | {item['count']} | {item['percentage']}% |" for item in result["outliers"]],
        "",
        "## Suggested follow-up questions",
        "",
        *[f"- {item}" for item in insights["follow_up_questions"]],
        "",
        "> AI-generated insights should be reviewed with domain experts before business decisions are made.",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
