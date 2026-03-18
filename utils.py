import csv
import os
from datetime import datetime


HISTORY_FILE = os.path.join(os.path.dirname(__file__), "history.csv")

HEADERS = [
    "timestamp",
    "search_query",
    "product_name",
    "primary_keyword",
    "blog_title",
    "devto_url",
    "status",
]


def log_run(
    search_query: str,
    product_name: str,
    primary_keyword: str,
    blog_title: str,
    devto_url: str,
    status: str,
):
    """Append a row to history.csv. Creates the file with headers if it doesn't exist."""
    file_exists = os.path.isfile(HISTORY_FILE)

    with open(HISTORY_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if not file_exists:
            writer.writerow(HEADERS)

        writer.writerow([
            datetime.now().isoformat(),
            search_query,
            product_name,
            primary_keyword,
            blog_title,
            devto_url or "",
            status,
        ])
