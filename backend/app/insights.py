import json
import logging
from typing import Any

from app.config import get_settings

logger = logging.getLogger(__name__)


def fallback_insights(filename: str, analysis: dict[str, Any]) -> dict[str, Any]:
    overview = analysis["overview"]
    missing = [item for item in analysis["missing_values"] if item["count"] > 0]
    outliers = [item for item in analysis["outliers"] if item["count"] > 0]
    correlations = analysis["correlations"]
    key_insights = [
        f"The dataset contains {overview['rows']:,} rows across {overview['columns']} columns.",
        f"Data completeness is {100 - (overview['missing_cells'] / max(1, overview['rows'] * overview['columns']) * 100):.1f}%.",
    ]
    if correlations:
        strongest = correlations[0]
        key_insights.append(
            f"{strongest['left']} and {strongest['right']} show the strongest correlation ({strongest['value']:+.2f})."
        )
    if outliers:
        key_insights.append(
            f"{outliers[0]['column']} has the most potential outliers ({outliers[0]['count']} rows)."
        )
    recommendations = []
    if missing:
        recommendations.append(
            f"Review missing values in {missing[0]['column']} before using the data for decisions or modeling."
        )
    if outliers:
        recommendations.append(
            f"Validate extreme values in {outliers[0]['column']} against source systems and business rules."
        )
    recommendations.extend(
        [
            "Segment the main performance metrics by category to identify high- and low-performing groups.",
            "Track the dataset over time and define alerts for material changes in quality or performance.",
        ]
    )
    return {
        "source": "automated",
        "executive_summary": f"{filename} is a {overview['rows']:,}-row dataset with {overview['columns']} variables. The automated review found {overview['missing_cells']:,} missing cells, {overview['duplicate_rows']:,} duplicate rows, and {sum(i['count'] for i in outliers):,} potential outlier observations. Use the findings below as a starting point for business validation.",
        "key_insights": key_insights,
        "recommendations": recommendations[:4],
        "follow_up_questions": [
            "Which segments contribute most to the primary business metric?",
            "Do missing values or outliers cluster around a specific time period or category?",
            "Which metrics are leading indicators of future performance?",
            "What additional business context would change the interpretation of these results?",
        ],
    }


def generate_insights(filename: str, analysis: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    if not settings.gemini_api_key:
        return fallback_insights(filename, analysis)
    try:
        from google import genai

        client = genai.Client(api_key=settings.gemini_api_key)
        compact = {
            key: analysis[key]
            for key in ("overview", "missing_values", "statistics", "correlations", "outliers")
        }
        prompt = f"""You are a senior data analyst. Analyze this profile for {filename}.
Return ONLY valid JSON with keys: executive_summary (string), key_insights (array of 3-5 strings),
recommendations (array of 3-5 practical business actions), follow_up_questions (array of 4 strings).
Do not invent domain context or claim causation. Mention uncertainty and data quality where relevant.
Profile: {json.dumps(compact, default=str)}"""
        response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
        text = (response.text or "").strip().removeprefix("```json").removesuffix("```").strip()
        result = json.loads(text)
        result["source"] = "gemini"
        return result
    except Exception:
        logger.exception("Gemini insight generation failed; using local fallback")
        result = fallback_insights(filename, analysis)
        result["source"] = "automated_fallback"
        return result
