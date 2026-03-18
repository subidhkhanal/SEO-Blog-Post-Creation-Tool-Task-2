# SEO Blog Post Creation Tool

A Streamlit-based tool that scrapes trending products from Flipkart, researches SEO keywords, generates optimized blog posts using Groq LLM, and publishes them to Dev.to.

## Architecture

```
[User Input: search term]
    → Stage 1: Flipkart Product Search (with cached fallback)
    → Stage 2: Google Autocomplete + Groq keyword clustering
    → Stage 3: Groq single-shot blog generation (title + meta + body + tags as HTML)
    → Stage 4: Preview in Streamlit + Publish to Dev.to + local file fallback
    → Log run to history CSV
```

## Setup

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd seo-blog-tool
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your API keys:
   - `GROQ_API_KEY` — Get from [Groq Console](https://console.groq.com/)
   - `DEVTO_API_KEY` — Get from [Dev.to Settings > Extensions](https://dev.to/settings/extensions)

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

## How to Use

1. Enter a product search term (e.g., "wireless earbuds") and click **Search Products**
2. Browse the scraped products and select one using the radio buttons
3. The tool automatically fetches SEO keywords and generates a blog post
4. Review the blog preview — click **Regenerate Blog** if needed
5. Click **Publish to Dev.to** to publish the post publicly
6. The Dev.to URL will appear as a clickable link upon success

## Tech Stack

- **Python 3.10+**
- **Streamlit** — UI
- **curl_cffi + BeautifulSoup** — Flipkart product scraping (browser TLS fingerprint impersonation)
- **Groq SDK** — LLM calls (llama-3.3-70b-versatile)
- **Dev.to API** — Blog publishing
- **python-dotenv** — Environment variable management

## Fallback Behavior

- **Flipkart**: If scraping is blocked, the app loads cached products from `fallback_data.json` and shows a warning
- **Dev.to API**: If publishing fails (missing API key, API error), the blog is saved as a local HTML file in `generated_blogs/`
- **Groq API**: If keyword clustering or blog generation fails, sensible defaults are returned so the app never crashes

## Project Structure

```
├── app.py                  # Streamlit app (entry point)
├── scraper.py              # Flipkart product scraper
├── keyword_research.py     # Autocomplete + Groq clustering
├── blog_generator.py       # Blog content generation
├── publisher.py            # Dev.to API publishing
├── utils.py                # History logger
├── fallback_data.json      # Cached sample products
├── history.csv             # Run history log (auto-created)
├── requirements.txt
├── .env.example
└── README.md
```
