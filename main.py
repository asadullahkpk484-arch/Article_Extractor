import time
import logging
from urllib.parse import urlparse
import pandas as pd

from config.settings import (
    OUTPUT_CSV,
    LOG_FILE,
    REQUEST_DELAY,
    MAX_ARTICLES
)

from scraper.rss_parser import extract_rss_articles

from scraper.sitemap_parser import (
    extract_sitemap_urls,
    discover_sitemap
)

from scraper.article_parser import extract_article_data

from scraper.data_cleaner import save_articles


# ==========================================
# PROJECT SETTINGS
# ==========================================

OUTPUT_FILE = OUTPUT_CSV

# RSS feeds and website homepages

Channels_With_RSS = {

    "TechCrunch": "https://techcrunch.com/feed/",

    "Engadget": "https://www.engadget.com/rss",

    "Smashing Magazine":
        "https://www.smashingmagazine.com/feed/",

    "CSS Tricks": "https://css-tricks.com/feed/",

    "Machine Learning Mastery":
        "https://machinelearningmastery.com/feed/",

    "FreeCodeCamp":
        "https://www.freecodecamp.org/news/rss/",

    "Android Authority":
        "https://www.androidauthority.com/feed/",

    "Tom's Hardware":
        "https://www.tomshardware.com/feeds/all",

    "ScienceDaily":
        "https://www.sciencedaily.com/rss/all.xml",

    "BBC News":
        "http://feeds.bbci.co.uk/news/rss.xml"
}


# ==========================================
# WEBSITE HOMEPAGES
# ==========================================

Websites = {

    "TechCrunch": "https://techcrunch.com/",

    "Engadget": "https://www.engadget.com/",

    "Smashing Magazine":
        "https://www.smashingmagazine.com/",

    "CSS Tricks": "https://css-tricks.com/",

    "Machine Learning Mastery":
        "https://machinelearningmastery.com/",

    "FreeCodeCamp":
        "https://www.freecodecamp.org/news/",

    "Android Authority":
        "https://www.androidauthority.com/",

    "Tom's Hardware":
        "https://www.tomshardware.com/",

    "ScienceDaily":
        "https://www.sciencedaily.com/",

    "BBC News":
        "https://www.bbc.com/news/"
}


# ==========================================
# LOGGING
# ==========================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

LOG_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==========================================
# ARTICLE VALIDATION
# ==========================================

def is_valid_article(article):

    if not isinstance(article, dict):
        return False

    title = str(
        article.get("Title", "")
    ).strip()

    description = str(
        article.get("Description", "")
    ).strip()

    url = str(
        article.get("Article_URL", "")
    ).strip()

    if not title or not url:
        return False

    # Validate URL

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https"):
        return False

    # Reject media files

    # Reject video and gallery pages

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
        return False


    media_extensions = (
        ".jpg", ".jpeg", ".png", ".gif",
        ".webp", ".svg", ".mp4", ".avi",
        ".mov", ".webm", ".mp3"
    )

    if parsed_url.path.lower().endswith(media_extensions):
        return False

    # Reject obvious media-only titles

    media_words = [
        "video gallery",
        "photo gallery",
        "image gallery",
        "watch video",
        "video:",
        "photos:"
    ]

    title_lower = title.lower()

    if any(
        word in title_lower
        for word in media_words
    ):
        return False

    # Require actual written content

    if len(description) < 300:
        return False

    return True


# ==========================================
# NORMALIZE URL
# ==========================================

def normalize_url(url):

    return url.strip().rstrip("/").lower()


# ==========================================
# SAVE PROGRESS
# ==========================================

def save_progress(all_articles):

    save_articles(
        all_articles,
        OUTPUT_FILE
    )

    print("\nProgress Saved:", len(all_articles))


# ==========================================
# MAIN SCRAPER
# ==========================================

def run_scraper():

    # Load previous articles from CSV
    all_articles = load_existing_articles()

    # Load previous URLs to avoid duplicates
    collected_urls = {
        normalize_url(article.get("Article_URL", ""))
        for article in all_articles
        if article.get("Article_URL", "").strip()
    }

    print("\n")
    print("=" * 55)
    print("       ARTICLE EXTRACTOR - 7K PROJECT")
    print("=" * 55)

    print("Target Articles:", MAX_ARTICLES)
    print("Output File:", OUTPUT_FILE)

    # ======================================
    # PROCESS EACH WEBSITE
    # ======================================

    for website_name, homepage_url in Websites.items():

        if len(all_articles) >= MAX_ARTICLES:
            break

        print("\n")
        print("-" * 55)
        print("Processing:", website_name)
        print("-" * 55)

        # ==================================
        # STEP 1: RSS EXTRACTION
        # ==================================

        try:

            feed_url = Channels_With_RSS.get(
                website_name
            )

            if feed_url:

                print("\nExtracting RSS entries...")

                rss_articles = extract_rss_articles(
                    feed_url,
                    homepage_url
                )

                print(
                    "RSS Entries Found:",
                    len(rss_articles)
                )

                rss_count = 0

                for rss_article in rss_articles:

                    if len(all_articles) >= MAX_ARTICLES:
                        break

                    article_url = rss_article.get(
                        "Article_URL", ""
                    ).strip()

                    if not article_url:
                        continue

                    normalized_url = normalize_url(
                        article_url
                    )

                    if normalized_url in collected_urls:
                        continue

                    # Fetch actual article page.
                    # Do not trust RSS summary as full content.

                    article = extract_article_data(
                        article_url,
                        homepage_url
                    )

                    if not is_valid_article(article):
                        continue

                    # Use RSS metadata if page metadata is missing

                    for field in [
                        "Published_Date",
                        "Author",
                        "Category"
                    ]:

                        if not article.get(field):

                            article[field] = rss_article.get(
                                field, ""
                            )

                    # Keep actual full page content

                    article["Source"] = "RSS"

                    if not is_valid_article(article):
                        continue

                    all_articles.append(article)

                    collected_urls.add(
                        normalized_url
                    )

                    rss_count += 1

                    print(
                        "Total Valid Articles:",
                        len(all_articles),
                        "/",
                        MAX_ARTICLES
                    )

                    if len(all_articles) % 100 == 0:
                        save_progress(all_articles)

                    time.sleep(REQUEST_DELAY)

                print(
                    "\nRSS Valid Articles:",
                    rss_count
                )

        except Exception as error:

            print("RSS Error:", error)

            logging.exception(
                "RSS Error: %s",
                website_name
            )

        # ==================================
        # STEP 2: SITEMAP DISCOVERY
        # ==================================

        if len(all_articles) >= MAX_ARTICLES:
            break

        try:

            print("\nDiscovering Sitemap...")

            sitemap_url = discover_sitemap(
                homepage_url
            )

            if not sitemap_url:

                print("No Sitemap Found")

                continue

            print("Sitemap Found:", sitemap_url)

            sitemap_urls = extract_sitemap_urls(
                sitemap_url
            )

            print(
                "Sitemap URLs Found:",
                len(sitemap_urls)
            )

            # ==================================
            # STEP 3: EXTRACT ARTICLE CONTENT
            # ==================================

            sitemap_count = 0

            for article_url in sitemap_urls:

                if len(all_articles) >= MAX_ARTICLES:
                    break

                normalized_url = normalize_url(
                    article_url
                )

                if normalized_url in collected_urls:
                    continue

                try:

                    article = extract_article_data(
                        article_url,
                        homepage_url
                    )

                    if not is_valid_article(article):
                        continue

                    all_articles.append(article)

                    collected_urls.add(
                        normalized_url
                    )

                    sitemap_count += 1

                    print(
                        "Total Valid Articles:",
                        len(all_articles),
                        "/",
                        MAX_ARTICLES
                    )

                    # Save every 100 articles

                    if len(all_articles) % 100 == 0:

                        save_progress(all_articles)

                    time.sleep(REQUEST_DELAY)

                except Exception as error:

                    logging.exception(
                        "Article Error: %s",
                        article_url
                    )

                    continue

            print(
                "\nSitemap Valid Articles:",
                sitemap_count
            )

        except Exception as error:

            print("Sitemap Error:", error)

            logging.exception(
                "Sitemap Error: %s",
                website_name
            )

    # ======================================
    # STEP 4: FINAL SAVE
    # ======================================

    print("\n")
    print("=" * 55)

    print("Saving Final Articles...")

    save_articles(
        all_articles[:MAX_ARTICLES],
        OUTPUT_FILE
    )

    print("\nSCRAPING COMPLETED!")

    print(
        "Total Valid Articles:",
        len(all_articles)
    )

    print(
        "Target Articles:",
        MAX_ARTICLES
    )

    print(
        "Output File:",
        OUTPUT_FILE
    )

    print("=" * 55)


def load_existing_articles():

    try:
        df = pd.read_csv(
            OUTPUT_FILE,
            dtype=str
        ).fillna("")

        articles = df.to_dict("records")

        print("Existing Articles Loaded:", len(articles))

        return articles

    except FileNotFoundError:

        print("No Existing CSV Found. Starting Fresh.")

        return []

# ==========================================
# RUN PROJECT
# ==========================================

if __name__ == "__main__":

    run_scraper()