# Web Scraping Portfolio Demos (Static & Dynamic)

Collection of Python web scraping samples covering static HTML catalog extraction with data cleaning/deduplication (`requests` + `BeautifulSoup`) and JavaScript-rendered page extraction (`Playwright`).

## Included Samples

### 1. Book Catalog Scraper & Data Cleaner (`scrapper.py`)
- **Target:** `https://books.toscrape.com/` (paginated listings + detail page category lookup)
- **Normalized Fields:** `title`, `category`, `price_gbp` (`float`), `rating` (`int` `1–5`), `in_stock` (`bool`), `product_url`
- **Sample Output:** `output/sample_books.csv` and `output/sample_books.json`

### 2. Dynamic Quotes Scraper (`dynamic-quotes/scrapper.py`)
- **Target:** `https://quotes.toscrape.com/js/` (JS-rendered cards + pagination via `Playwright`)
- **Normalized Fields:** `page`, `author`, `quote` (whitespace-normalized), `tags`, `tag_count`, `source_url`
- **Sample Output:** `dynamic-quotes/output/sample_quotes.csv` and `dynamic-quotes/output/sample_quotes.json`

## Project Structure
```text
.
├── dynamic-quotes/
│   ├── output/
│   │   ├── sample_quotes.csv
│   │   └── sample_quotes.json
│   └── scrapper.py
├── output/
│   ├── sample_books.csv
│   └── sample_books.json
├── .gitignore
├── README.md
└── scrapper.py