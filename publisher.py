import requests
import re
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


def _sanitize_tag(tag: str) -> str:
    """Sanitize a tag for Dev.to: lowercase, alphanumeric only, max 30 chars."""
    tag = tag.lower().strip()
    tag = re.sub(r"[^a-z0-9]", "", tag)
    return tag[:30]


def publish_to_devto(blog: dict) -> dict:
    """
    Publishes a blog post to Dev.to as a public article.
    Returns:
    {
        "success": bool,
        "url": str or None,         # Dev.to URL if published
        "local_path": str or None,  # Local file path if failed
        "error": str or None
    }
    """
    api_key = os.getenv("DEVTO_API_KEY")

    if not api_key:
        return _save_locally(blog, error="DEVTO_API_KEY not set in environment")

    headers = {
        "api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    # Sanitize tags: max 4, lowercase alphanumeric
    raw_tags = blog.get("tags", [])[:4]
    tags = [_sanitize_tag(t) for t in raw_tags if _sanitize_tag(t)]

    post_data = {
        "article": {
            "title": blog["title"],
            "body_markdown": blog["body_html"],
            "published": True,
            "tags": tags,
        }
    }

    try:
        response = requests.post(
            "https://dev.to/api/articles",
            headers=headers,
            json=post_data,
            timeout=15,
        )
        response.raise_for_status()
        post_url = response.json().get("url", "")

        return {
            "success": True,
            "url": post_url,
            "local_path": None,
            "error": None,
        }

    except Exception as e:
        return _save_locally(blog, error=f"Failed to publish to Dev.to: {str(e)}")


def _save_locally(blog: dict, error: str) -> dict:
    """Save blog as a local HTML file as fallback."""
    output_dir = os.path.join(os.path.dirname(__file__), "generated_blogs")
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in " -_" else "" for c in blog["title"])
    safe_title = safe_title[:50].strip().replace(" ", "_")
    filename = f"{timestamp}_{safe_title}.html"
    filepath = os.path.join(output_dir, filename)

    tags_html = " | ".join(blog.get("tags", []))
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="description" content="{blog.get('meta_description', '')}">
    <title>{blog['title']}</title>
    <style>
        body {{ font-family: Georgia, serif; max-width: 700px; margin: 40px auto; padding: 0 20px; line-height: 1.7; color: #333; }}
        h1 {{ font-size: 2em; margin-bottom: 0.3em; }}
        .meta {{ color: #666; font-size: 0.9em; margin-bottom: 2em; }}
        .tags {{ margin-top: 2em; color: #666; font-size: 0.85em; }}
    </style>
</head>
<body>
    <h1>{blog['title']}</h1>
    <div class="meta">{blog.get('meta_description', '')}</div>
    {blog['body_html']}
    <div class="tags">Tags: {tags_html}</div>
</body>
</html>"""

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)
    except Exception:
        filepath = "failed_to_save"

    return {
        "success": False,
        "url": None,
        "local_path": filepath,
        "error": error,
    }
