import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

from config.settings import (
    REQUEST_TIMEOUT,
    USER_AGENT,
    MAX_ARTICLES
)


# ==========================================
# REQUEST HEADERS
# ==========================================

HEADERS = {
    "User-Agent": USER_AGENT
}


# ==========================================
# CHECK VALID ARTICLE URL
# ==========================================

def is_valid_url(url):

    if not url:
        return False

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        return False

    path = parsed.path.lower()

    media_extensions = [
        ".jpg", ".jpeg", ".png", ".gif",
        ".webp", ".svg", ".mp4", ".avi",
        ".mov", ".webm", ".mp3", ".pdf"
    ]

    if path.endswith(tuple(media_extensions)):
        return False

    return True


# ==========================================
# DISCOVER SITEMAP
# ==========================================

def discover_sitemap(website_url):

    robots_url = urljoin(
        website_url,
        "/robots.txt"
    )

    try:

        response = requests.get(
            robots_url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 200:

            for line in response.text.splitlines():

                if line.lower().startswith("sitemap:"):

                    sitemap_url = line.split(
                        ":", 1
                    )[1].strip()

                    return sitemap_url

    except requests.RequestException as error:

        print("Robots.txt Error:", error)

    # Common sitemap locations

    common_paths = [
        "/sitemap.xml",
        "/sitemap_index.xml",
        "/sitemap-index.xml",
        "/wp-sitemap.xml"
    ]

    for path in common_paths:

        sitemap_url = urljoin(
            website_url,
            path
        )

        try:

            response = requests.get(
                sitemap_url,
                headers=HEADERS,
                timeout=REQUEST_TIMEOUT
            )

            if response.status_code == 200:

                soup = BeautifulSoup(
                    response.content,
                    "xml"
                )

                if soup.find("loc"):

                    return sitemap_url

        except requests.RequestException:

            continue

    return None


# ==========================================
# EXTRACT SITEMAP URLS
# ==========================================

def extract_sitemap_urls(sitemap_url):

    article_urls = []

    visited_sitemaps = set()

    def parse_sitemap(url):

        if url in visited_sitemaps:
            return

        if len(article_urls) >= MAX_ARTICLES:
            return

        visited_sitemaps.add(url)

        try:

            response = requests.get(
                url,
                headers=HEADERS,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.content,
                "xml"
            )

            # Check sitemap index

            sitemap_tags = soup.find_all(
                "sitemap"
            )

            if sitemap_tags:

                for sitemap in sitemap_tags:

                    loc = sitemap.find("loc")

                    if loc:

                        child_url = loc.text.strip()

                        parse_sitemap(child_url)

                        if len(article_urls) >= MAX_ARTICLES:
                            break

            else:

                # Extract normal URLs

                for url_tag in soup.find_all("url"):

                    loc = url_tag.find("loc")

                    if not loc:
                        continue

                    article_url = loc.text.strip()

                    if not is_valid_url(article_url):
                        continue

                    article_urls.append(
                        article_url
                    )

                    if len(article_urls) >= MAX_ARTICLES:
                        break

        except requests.RequestException as error:

            print("Sitemap Error:", error)

    # Start extraction

    parse_sitemap(sitemap_url)

    # Remove duplicates

    article_urls = list(
        dict.fromkeys(article_urls)
    )

    return article_urls