from pathlib import Path

# Project Root Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input Directory
INPUT_DIR = BASE_DIR / "input"

# Output Directory
OUTPUT_DIR = BASE_DIR / "output"

# Logs Directory
LOG_DIR = BASE_DIR / "logs"

# Input File
WEBSITES_FILE = INPUT_DIR / "websites.txt"

# Output CSV File
OUTPUT_CSV = OUTPUT_DIR / "articles.csv"

# Log File
LOG_FILE = LOG_DIR / "scraper.log"

# Request Settings
REQUEST_TIMEOUT = 20

REQUEST_DELAY = 0.8

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
)

# Scraping Settings
MAX_ARTICLES = 7000

# CSV Columns
CSV_COLUMNS = [
    "Website",
    "Title",
    "Published_Date",
    "Author",
    "Category",
    "Description",
    "Article_URL",
    "Source"
]



