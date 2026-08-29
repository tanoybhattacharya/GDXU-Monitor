import logging

from newsapi import NewsApiClient

from . import config

logger = logging.getLogger(__name__)


def fetch_news(query: str = "GDXU OR \"gold miners\"", days: int = 7) -> list[dict]:
    if not config.NEWSAPI_KEY:
        logger.warning("NEWSAPI_KEY not set - skipping news fetch (news_count will be 0).")
        return []

    try:
        client = NewsApiClient(api_key=config.NEWSAPI_KEY)
        response = client.get_everything(
            q=query,
            language="en",
            sort_by="publishedAt",
            page_size=20,
        )
        return response.get("articles", [])
    except Exception as exc:
        logger.warning("News fetch failed: %s", exc)
        return []
