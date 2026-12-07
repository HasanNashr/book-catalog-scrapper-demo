import csv
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
OUTPUT_DIR = Path("output")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def fetch_html(session: requests.Session, url: str) -> str:
    resp = session.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def parse_price(raw: str) -> float | None:
    match = re.search(r"\d+(?:\.\d+)?", raw.replace(",", ""))
    return float(match.group(0)) if match else None


def parse_rating(card: BeautifulSoup) -> int | None:
    star_el = card.select_one("p.star-rating")
    if not star_el:
        return None
    for cls in star_el.get("class", []):
        if cls in RATING_MAP:
            return RATING_MAP[cls]
    return None


def parse_category(session: requests.Session, detail_url: str) -> str:
    html = fetch_html(session, detail_url)
    soup = BeautifulSoup(html, "html.parser")
    crumbs = [li.get_text(strip=True) for li in soup.select("ul.breadcrumb li")]
    # Urutan breadcrumb: Home > Books > [Kategori] > [Judul]
    return crumbs[2] if len(crumbs) >= 4 else "Unknown"


def scrape_catalog(max_pages: int = 2, delay: float = 0.5) -> list[dict]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    seen_urls: set[str] = set()
    records: list[dict] = []
    current_url: str | None = BASE_URL

    with requests.Session() as session:
        for page_num in range(1, max_pages + 1):
            if not current_url:
                break

            print(f"[PAGE {page_num}] Mengambil daftar dari: {current_url}")
            html = fetch_html(session, current_url)
            soup = BeautifulSoup(html, "html.parser")

            for card in soup.select("article.product_pod"):
                link = card.select_one("h3 a")
                if not link:
                    continue

                title = link.get("title", "").strip()
                detail_url = urljoin(current_url, link.get("href", ""))
                if not title or not detail_url or detail_url in seen_urls:
                    continue

                seen_urls.add(detail_url)
                price_el = card.select_one("p.price_color")
                stock_el = card.select_one("p.instock.availability")

                price = parse_price(price_el.get_text(strip=True)) if price_el else None
                in_stock = ("in stock" in stock_el.get_text().lower()) if stock_el else False
                rating = parse_rating(card)
                category = parse_category(session, detail_url)

                records.append({
                    "title": title,
                    "category": category,
                    "price_gbp": price,
                    "rating": rating,
                    "in_stock": in_stock,
                    "product_url": detail_url,
                })

                if delay > 0:
                    time.sleep(delay)

            next_btn = soup.select_one("li.next a")
            current_url = urljoin(current_url, next_btn.get("href", "")) if next_btn else None

    return records


def export_data(rows: list[dict]) -> None:
    if not rows:
        print("Tidak ada data untuk diekspor.")
        return

    csv_path = OUTPUT_DIR / "sample_books.csv"
    json_path = OUTPUT_DIR / "sample_books.json"

    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Selesai! {len(rows)} baris bersih disimpan ke {csv_path} dan {json_path}")


if __name__ == "__main__":
    data = scrape_catalog(max_pages=2, delay=0.3)
    export_data(data)