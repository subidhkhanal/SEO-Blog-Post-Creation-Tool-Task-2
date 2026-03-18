import requests
import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


def get_autocomplete_suggestions(product_name: str) -> list[str]:
    """Returns 8-10 Google autocomplete suggestions for the given product name."""
    suggestions = []

    try:
        url = "https://suggestqueries.google.com/complete/search"
        params = {"q": product_name, "client": "firefox"}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        # Response format: [query, [suggestion1, suggestion2, ...]]
        if len(data) >= 2 and isinstance(data[1], list):
            suggestions = data[1][:10]
    except Exception:
        suggestions = []

    return suggestions


def cluster_keywords(product_name: str, raw_suggestions: list[str]) -> dict:
    """
    Uses Groq to cluster and prioritize keywords.
    Returns:
    {
        "primary": {"keyword": str, "type": str},
        "secondary": [{"keyword": str, "type": str}, ...],
        "long_tail": {"keyword": str, "type": str}
    }
    """
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    suggestions_text = "\n".join(f"- {s}" for s in raw_suggestions)

    prompt = f"""Analyze these Google autocomplete suggestions for the product "{product_name}" and return a JSON object with clustered SEO keywords.

Suggestions:
{suggestions_text}

Return ONLY a JSON object (no markdown, no explanation) with this exact structure:
{{
    "primary": {{"keyword": "the highest relevance keyword people search most", "type": "informational or transactional or navigational"}},
    "secondary": [
        {{"keyword": "second most relevant keyword", "type": "informational or transactional or navigational"}},
        {{"keyword": "third most relevant keyword", "type": "informational or transactional or navigational"}}
    ],
    "long_tail": {{"keyword": "a buyer-intent long-tail phrase", "type": "transactional"}}
}}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=500,
        )

        result_text = response.choices[0].message.content.strip()

        # Strip markdown fences if the model added them
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            result_text = "\n".join(lines[1:-1])

        return json.loads(result_text)

    except Exception as e:
        # Return a sensible default if Groq fails
        return {
            "primary": {"keyword": product_name, "type": "informational"},
            "secondary": [
                {"keyword": f"best {product_name}", "type": "transactional"},
                {"keyword": f"{product_name} review", "type": "informational"},
            ],
            "long_tail": {
                "keyword": f"best {product_name} to buy in 2025",
                "type": "transactional",
            },
        }
