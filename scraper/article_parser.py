import requests
import json

from urllib.parse import urlparse
from bs4 import BeautifulSoup

from config.settings import (
    REQUEST_TIMEOUT,
    USER_AGENT
)


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):

    if not text:
        return ""

    soup = BeautifulSoup(
        str(text),
        "html.parser"
    )

    return soup.get_text(
        separator=" ",
        strip=True
    )


# ==========================================
# EXTRACT ARTICLE CONTENT
# ==========================================

def extract_content(soup):

    for tag in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "aside",
        "form",
        "iframe",
        "noscript"
    ]):

        tag.decompose()

    selectors = [
        '[itemprop="articleBody"]',
        "article",
        ".article-content",
        ".article-body",
        ".post-content",
        ".entry-content"
    ]

    for selector in selectors:

        content = soup.select_one(selector)

        if content:

            text = content.get_text(
                separator=" ",
                strip=True
            )

            if len(text) >= 300:
                return text

    return ""


# ==========================================
# EXTRACT ARTICLE DATA
# ==========================================

def extract_article_data(article_url, website_url):

    parsed_url = urlparse(article_url)

    # Reject homepage URLs

    if parsed_url.path.strip("/") == "":
        return None

    # ======================================
    # REJECT VIDEO AND GALLERY URLS
    # ======================================

    excluded_paths = [
        "/video/",
        "/videos/",
        "/gallery/",
        "/photo-gallery/",
        "/photos/"
    ]

    if any(
        path in parsed_url.path.lower()
        for path in excluded_paths
    ):

        return None

    # ======================================
    # REQUEST SETTINGS
    # ======================================

    headers = {
        "User-Agent": USER_AGENT
    }

    try:

        response = requests.get(
            article_url,
            headers=headers,
            timeout=(10, 20)
        )

        response.raise_for_status()

        # Check HTML content type

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" not in content_type:
            return None

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        article = {

            "Website": website_url,
            "Title": "",
            "Published_Date": "",
            "Author": "",
            "Category": "",
            "Description": "",
            "Article_URL": article_url,
            "Source": "Sitemap"

        }

        # ==================================
        # TITLE
        # ==================================

        title = soup.find(
            "meta",
            property="og:title"
        )

        if title:

            article["Title"] = title.get(
                "content", ""
            )

        if not article["Title"] and soup.title:

            article["Title"] = soup.title.get_text(
                strip=True
            )

        # ==================================
        # DESCRIPTION
        # ==================================

        description = soup.find(
            "meta",
            attrs={"name": "description"}
        )

        if description:

            article["Description"] = description.get(
                "content", ""
            )

        if not article["Description"]:

            description = soup.find(
                "meta",
                property="og:description"
            )

            if description:

                article["Description"] = description.get(
                    "content", ""
                )

        # ==================================
        # PUBLISHED DATE
        # ==================================

        published = soup.find(
            "meta",
            property="article:published_time"
        )

        if published:

            article["Published_Date"] = published.get(
                "content", ""
            )

        if not article["Published_Date"]:

            published = soup.find("time")

            if published:

                article["Published_Date"] = (
                    published.get("datetime", "")
                    or published.get_text(strip=True)
                )

        # ==================================
        # AUTHOR
        # ==================================

        author = soup.find(
            "meta",
            attrs={"name": "author"}
        )

        if author:

            article["Author"] = author.get(
                "content", ""
            )

        # ==================================
        # CATEGORY
        # ==================================

        category = soup.find(
            "meta",
            property="article:section"
        )

        if category:

            article["Category"] = category.get(
                "content", ""
            )

        # ==================================
        # JSON-LD STRUCTURED DATA
        # ==================================

        scripts = soup.find_all(
            "script",
            type="application/ld+json"
        )

        for script in scripts:

            try:

                data = json.loads(
                    script.string or script.get_text()
                )

                if isinstance(data, dict):

                    items = [data]

                    if "@graph" in data:

                        graph = data["@graph"]

                        if isinstance(graph, list):
                            items.extend(graph)

                elif isinstance(data, list):

                    items = data

                else:
                    continue

                for item in items:

                    if not isinstance(item, dict):
                        continue

                    article_type = item.get(
                        "@type", ""
                    )

                    if isinstance(article_type, list):

                        article_type = " ".join(
                            article_type
                        )

                    valid_types = [
                        "Article",
                        "NewsArticle",
                        "BlogPosting"
                    ]

                    if not any(
                        name in article_type
                        for name in valid_types
                    ):
                        continue

                    article["Title"] = (
                        article["Title"]
                        or item.get("headline", "")
                    )

                    article["Published_Date"] = (
                        article["Published_Date"]
                        or item.get("datePublished", "")
                    )

                    article["Description"] = (
                        article["Description"]
                        or item.get("description", "")
                    )

                    author_data = item.get(
                        "author", ""
                    )

                    if isinstance(author_data, dict):

                        author_data = author_data.get(
                            "name", ""
                        )

                    elif isinstance(author_data, list):

                        author_data = ", ".join(
                            a.get("name", "")
                            if isinstance(a, dict)
                            else str(a)
                            for a in author_data
                        )

                    article["Author"] = (
                        article["Author"]
                        or str(author_data)
                    )

                    category = item.get(
                        "articleSection", ""
                    )

                    if isinstance(category, list):

                        category = ", ".join(category)

                    article["Category"] = (
                        article["Category"]
                        or str(category)
                    )

            except (json.JSONDecodeError, TypeError):
                continue

        # ==================================
        # EXTRACT FULL WRITTEN CONTENT
        # ==================================

        full_content = extract_content(soup)

        if not full_content:
            return None

        # ==================================
        # VALIDATE TITLE
        # ==================================

        article["Title"] = clean_text(
            article["Title"]
        )

        if not article["Title"]:
            return None

        # ==================================
        # SAVE ACTUAL ARTICLE CONTENT
        # ==================================

        article["Description"] = full_content

        if len(article["Description"]) < 300:
            return None

        return article

    # ======================================
    # REQUEST ERRORS
    # ======================================

    except requests.RequestException as error:

        print(
            f"Article Error: {article_url} | {error}"
        )

        return None

    except Exception as error:

        print(
            f"Unexpected Article Error: {article_url} | {error}"
        )

        return None