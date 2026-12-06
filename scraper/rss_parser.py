import requests
import feedparser

from bs4 import BeautifulSoup
from urllib.parse import urljoin

from config.settings import (
    REQUEST_TIMEOUT,
    USER_AGENT
)


def clean_text(html):

    soup = BeautifulSoup(
        html or "",
        "html.parser"
    )

    return soup.get_text(
        separator=" ",
        strip=True
    )


def discover_rss_feed(website_url):

    headers = {
        "User-Agent": USER_AGENT
    }

    try:

        response = requests.get(
            website_url,
            headers=headers,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        feed_links = soup.find_all(
            "link",
            type=lambda value: value and (
                "rss" in value.lower()
                or "atom" in value.lower()
            )
        )

        for link in feed_links:

            href = link.get("href")

            if href:
                return urljoin(website_url, href)

        common_paths = [
            "/feed/",
            "/feed",
            "/rss/",
            "/rss.xml",
            "/atom.xml",
            "/feed.xml"
        ]

        for path in common_paths:

            feed_url = urljoin(
                website_url,
                path
            )

            feed_response = requests.get(
                feed_url,
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            if feed_response.status_code == 200:

                feed = feedparser.parse(
                    feed_response.content
                )

                if feed.entries:
                    return feed_url

    except requests.RequestException as error:

        print("RSS Discovery Error:", error)

    return None


def extract_rss_articles(feed_url, website_url):

    articles = []

    headers = {
        "User-Agent": USER_AGENT
    }

    try:

        response = requests.get(
            feed_url,
            headers=headers,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        feed = feedparser.parse(
            response.content
        )

        if not feed.entries:

            print("No RSS Entries:", feed_url)

            return articles

        for entry in feed.entries:

            title = clean_text(
                entry.get("title", "")
            )

            description = clean_text(
                entry.get("summary", "")
            )

            # Get full content if available

            if not description:

                content = entry.get(
                    "content", []
                )

                if content:

                    description = clean_text(
                        content[0].get("value", "")
                    )

            article_url = entry.get(
                "link", ""
            )

            # Basic validation

            if not title or not article_url:
                continue

            if len(description) < 80:
                continue

            # Identify obvious media-only posts

            title_lower = title.lower()

            media_keywords = [
                "watch:",
                "video gallery",
                "photo gallery",
                "image gallery",
                "watch video"
            ]

            if any(
                word in title_lower
                for word in media_keywords
            ):
                continue

            article = {

                "Website": website_url,

                "Title": title,

                "Published_Date": entry.get(
                    "published",
                    entry.get("updated", "")
                ),

                "Author": entry.get(
                    "author", ""
                ),

                "Category": ", ".join(
                    tag.get("term", "")
                    for tag in entry.get("tags", [])
                ),

                "Description": description,

                "Article_URL": article_url,

                "Source": "RSS"

            }

            articles.append(article)

    except Exception as error:

        print(
            "RSS Extraction Error:",
            feed_url,
            error
        )

    return articles