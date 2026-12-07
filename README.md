# Book Catalog Scraper & Data Cleaner

Python web scraper built to extract book catalog listings and detail-page category metadata across paginated pages, normalize values (`price_gbp`, `rating`, `in_stock`), deduplicate product URLs, and export clean `CSV` and `JSON` outputs.

## Overview
- **Target Source:** `https://books.toscrape.com/` (paginated catalog + product detail pages)
- **Extracted & Normalized Fields:**
  - `title` (`str`): Cleaned book title
  - `category` (`str`): Extracted from breadcrumb navigation on each book's detail page
  - `price_gbp` (`float`): Numeric price value stripped of currency symbols
  - `rating` (`int`): Star rating mapped from text labels (`One`–`Five`) to `1`–`5`
  - `in_stock` (`bool`): Availability status parsed as boolean
  - `product_url` (`str`): Resolved absolute product detail URL used for deduplication
- **Sample Output:** Included in `output/sample_books.csv` and `output/sample_books.json`

## Project Structure
```text
portfolio-book-scraper/
├── output/
│   ├── sample_books.csv
│   └── sample_books.json
├── scraper.py
├── .gitignore
└── README.md
