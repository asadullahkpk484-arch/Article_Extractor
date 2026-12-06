# Static Website Article Extractor & NLP Data Pipeline

A Python-based end-to-end data pipeline that collects article information from multiple static websites using **RSS Feeds** and **XML Sitemaps**, cleans and merges the collected text data, removes duplicates, and engineers Machine Learning features exported to CSV files.

---

## Table of Contents
- [Project Overview](#project-overview)
- [Objectives](#objectives)
- [Websites Covered](#websites-covered)
- [Features](#features)
- [Technologies and Libraries](#technologies-and-libraries)
- [Project Structure](#project-structure)
- [How the Pipeline Works](#how-the-pipeline-works)
- [Extracted & Engineered Data Fields](#extracted--engineered-data-fields)
- [Installation](#installation)
- [How to Run](#how-to-run)

---

## Project Overview

This project automates the collection, cleaning, and feature engineering of news and technology articles from a selected group of websites:

1. **Web Scraping (`main.py` & `scraper/`)** — Discovers articles via **RSS Feeds** and **XML Sitemaps**, extracts metadata using `Requests` and `BeautifulSoup` (with session pooling and automatic retries), and supports auto-resuming interrupted runs.
2. **Data Cleaning & Merging (`New For_Cleaned/Cleaning.py`)** — Filters out media-only posts, normalizes text, standardizes mixed timezones to UTC, merges multiple scraped batches, and removes duplicate titles.
3. **Feature Engineering (`config/feature_engineering.py`)** — Extracts temporal, text-length, punctuation, and author-based numerical features ready for Machine Learning and NLP models.

---

## Objectives
- Collect article information from 10 selected news and tech websites.
- Use RSS feeds and XML sitemaps to discover article URLs and metadata.
- Support auto-resume so interrupted scraping sessions continue without duplicate URLs.
- Clean raw text, standardize dates to UTC, and merge scraped datasets cleanly.
- Generate engineered features (`featured_articles.csv`) for downstream NLP/ML tasks.

---

## Websites Covered

| # | Website | Homepage |
|---|---|---|
| 1 | TechCrunch | https://techcrunch.com/ |
| 2 | Engadget | https://www.engadget.com/ |
| 3 | Smashing Magazine | https://www.smashingmagazine.com/ |
| 4 | CSS-Tricks | https://css-tricks.com/ |
| 5 | Machine Learning Mastery | https://machinelearningmastery.com/ |
| 6 | freeCodeCamp News | https://www.freecodecamp.org/news/ |
| 7 | Android Authority | https://www.androidauthority.com/ |
| 8 | Tom's Hardware | https://www.tomshardware.com/ |
| 9 | ScienceDaily | https://www.sciencedaily.com/ |
| 10 | BBC News | https://www.bbc.com/news/ |

---

## Features
- **RSS & Sitemap Discovery:** Reads RSS/Atom feeds with `feedparser` and discovers XML sitemaps via `robots.txt` and common sitemap paths.
- **Session Pooling & Retry Logic:** Uses a persistent `requests.Session()` with backoff retries and randomized delays to avoid rate limits and timeouts.
- **Auto-Resume Support:** Loads existing URLs from `output/articles.csv` on startup to resume scraping seamlessly.
- **Data Cleaning & Batch Merging:** Removes video/image-only posts, strips HTML/URLs/emails, converts mixed timezones to UTC, and merges previous cleaned batches without duplicate titles.
- **Feature Engineering:** Creates 14 numerical and boolean features from dates, titles, article text, and author metadata.

---

## Technologies and Libraries

| Library | Purpose |
|---|---|
| `requests` & `urllib3` | Sends HTTP requests with session pooling and retry logic |
| `beautifulsoup4` & `lxml` | Parses HTML and XML sitemaps to extract article metadata |
| `feedparser` | Reads and parses RSS/Atom feeds |
| `pandas` & `numpy` | Organizes, cleans, merges, deduplicates, and engineers features |

Standard-library modules used: `time`, `random`, `logging`, `json`, `os`, `pathlib`, `urllib.parse`.

---

## Project Structure

```text
Article_Extractor/
│
├── config/
│   ├── settings.py              # Project paths, request settings, headers, and limits
│   └── feature_engineering.py   # Extracts temporal, text, punctuation, and author features
│
├── input/
│   └── websites.txt             # Target website list
│
├── logs/
│   └── scraper.log              # Scraper execution and error logs
│
├── New For_Cleaned/
│   └── Cleaning.py              # Text normalization, media filtering, and batch merging
│
├── output/
│   ├── articles.csv             # Raw scraped articles
│   ├── cleaned_articles.csv     # Cleaned & deduplicated articles
│   └── featured_articles.csv    # Final dataset with engineered ML features
│
├── scraper/
│   ├── __init__.py
│   ├── rss_parser.py            # RSS feed discovery and extraction
│   ├── sitemap_parser.py        # XML sitemap and sitemap index parser
│   ├── article_parser.py        # HTML and JSON-LD metadata extractor
│   └── data_cleaner.py          # Raw scraper cleaning helper
│
├── main.py                      # Main scraper coordinator with auto-resume
├── README.md                    # Project documentation
└── requirements.txt             # Python dependencies
```

---

## How the Pipeline Works

1. **Scrape Raw Articles (`main.py`):** Loads settings and any existing rows in `output/articles.csv`, extracts new articles from RSS feeds and XML sitemaps, and saves progress periodically.
2. **Clean & Merge Data (`New For_Cleaned/Cleaning.py`):** Loads existing cleaned data (`cleaned_articles.csv`) alongside new raw data (`articles.csv`), removes media-heavy posts, cleans text fields, converts dates to UTC, deduplicates by `Title`, and saves the updated `cleaned_articles.csv`.
3. **Engineer Features (`config/feature_engineering.py`):** Reads `cleaned_articles.csv` and generates date, text-length, punctuation, and author features into `output/featured_articles.csv`.

---

## Extracted & Engineered Data Fields

### 1. Raw Scraped Columns (`output/articles.csv`)
- `Website`, `Title`, `Published_Date`, `Author`, `Category`, `Description`, `Article_URL`, `Source`

### 2. Cleaned Columns (`output/cleaned_articles.csv`)
- `Title`, `Published_Date` (UTC), `Author`, `Category`, `Content`

### 3. Engineered Features (`output/featured_articles.csv`)
- **Temporal:** `pub_hour`, `pub_dayofweek`, `pub_month`, `is_weekend`
- **Text Metrics:** `title_word_count`, `content_word_count`, `content_char_count`, `avg_word_length`, `sentence_count`
- **Title Signals:** `has_question`, `has_exclamation`, `digit_count_title`
- **Author Signals:** `is_known_author`, `author_article_count`

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Article_Extractor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

1. **Step 1 — Run the Web Scraper:**
   ```bash
   python main.py
   ```

2. **Step 2 — Clean & Merge Datasets:**
   ```bash
   python "New For_Cleaned/Cleaning.py"
   ```

3. **Step 3 — Generate Engineered Features:**
   ```bash
   python config/feature_engineering.py
   ```
Author
Name: Asadullah

University: University of Sargodha

Degree Program: BS Software Engineering

Current Semester: 3rd Semester

Internship Project

This project was developed as part of an internship at LIMAX. It was assigned as a company internship project and provided practical experience in Python-based web scraping, working with RSS feeds and XML sitemaps, extracting article metadata, cleaning data, and exporting information to CSV files.


Project: Static Website Article Extractor Using Python

Project Context: Internship project at LIMAX
