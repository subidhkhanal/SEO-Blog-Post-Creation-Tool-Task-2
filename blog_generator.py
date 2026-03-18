import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


def generate_blog(product: dict, keywords: dict) -> dict:
    """
    Generates a complete SEO blog post using Groq.
    Returns:
    {
        "title": str,
        "meta_description": str,
        "body_html": str,
        "tags": list[str]
    }
    """
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    primary_kw = keywords["primary"]["keyword"]
    secondary_kws = [kw["keyword"] for kw in keywords["secondary"]]
    long_tail_kw = keywords["long_tail"]["keyword"]

    all_keywords = [primary_kw] + secondary_kws + [long_tail_kw]
    keywords_list = ", ".join(all_keywords)

    prompt = f"""Write an SEO blog post about this product. Return ONLY a JSON object with no markdown fences or extra text.

PRODUCT:
- Name: {product["name"]}
- Price: {product.get("price", "N/A")}
- Rating: {product.get("rating", "N/A")}
- Store: {product.get("store", "N/A")}

SEO KEYWORDS TO INCLUDE NATURALLY:
- Primary: {primary_kw}
- Secondary: {", ".join(secondary_kws)}
- Long-tail: {long_tail_kw}

STRICT RULES:
1. Blog body MUST be 200-250 words. Count carefully. Do NOT write fewer than 200 words.
2. Tone: Conversational, second person ("you"), benefit-focused.
3. CRITICAL — The body MUST contain at least 4 separate <p> paragraphs. Do NOT write a single paragraph. Structure:
   - Paragraph 1 (~50 words): Hook sentence + product intro
   - Paragraph 2 (~80 words): Key features and benefits woven with keywords
   - Paragraph 3 (~50 words): Value proposition, why it stands out
   - Paragraph 4 (~30 words): Call to action
4. All 4 keywords ({keywords_list}) must appear naturally in the body. Do NOT stuff them.
5. Body must be HTML using <h2>, <p>, <strong> tags. No <h1> tag in the body. Each paragraph must be wrapped in its own <p> tag.
6. Do NOT start with generic openings like "In today's fast-paced world" or "Looking for the perfect...". Start with something specific about the product.
7. Title must include the primary keyword naturally.
8. Meta description must be max 155 characters.
9. Provide exactly 5 tags relevant for Dev.to.

Return this exact JSON structure:
{{
    "title": "Blog title here",
    "meta_description": "Max 155 character description here",
    "body_html": "<h2>...</h2><p>...</p><p>...</p><p>...</p><p>...</p>",
    "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
}}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1500,
        )

        result_text = response.choices[0].message.content.strip()

        # Strip markdown fences if present
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            result_text = "\n".join(lines[1:-1])

        return json.loads(result_text)

    except Exception as e:
        # Return a basic fallback blog
        return {
            "title": f"{primary_kw} — Is It Worth Your Money?",
            "meta_description": f"Discover why {product['name']} stands out. Read our honest take on features, pricing, and value.",
            "body_html": (
                f"<h2>{product['name']} — A Closer Look</h2>"
                f"<p>If you've been searching for <strong>{primary_kw}</strong>, "
                f"the {product['name']} deserves your attention. "
                f"Priced at {product.get('price', 'a competitive price')}, "
                f"it delivers solid value for what you get.</p>"
                f"<p>Whether you care about <strong>{secondary_kws[0]}</strong> or "
                f"<strong>{secondary_kws[1] if len(secondary_kws) > 1 else 'quality'}</strong>, "
                f"this product checks the right boxes. "
                f"For anyone wondering about <strong>{long_tail_kw}</strong>, "
                f"this is a strong contender worth considering.</p>"
                f"<p>Available at {product.get('store', 'major retailers')}, "
                f"grab yours before stock runs out.</p>"
            ),
            "tags": [primary_kw, product["name"].split()[0], "review", "shopping", "deals"],
        }
