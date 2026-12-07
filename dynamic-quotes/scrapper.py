import csv
import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

START_URL = "https://quotes.toscrape.com/js/"
OUTPUT_DIR = Path("output")


def scrape_dynamic_quotes(max_pages: int = 3, delay: float = 0.8) -> list[dict]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    seen_keys: set[tuple[str, str]] = set()
    records: list[dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.set_default_timeout(15000)

        try:
            page.goto(START_URL, wait_until="networkidle")

            for page_num in range(1, max_pages + 1):
                page.wait_for_selector("div.quote")
                print(f"[PAGE {page_num}] Extracting rendered quotes from: {page.url}")

                cards = page.locator("div.quote")
                total_cards = cards.count()

                for i in range(total_cards):
                    card = cards.nth(i)
                    quote_text = " ".join(card.locator("span.text").inner_text().strip().split())
                    author = card.locator("small.author").inner_text().strip()
                    tags = [t.strip() for t in card.locator("div.tags a.tag").all_inner_texts() if t.strip()]

                    dedup_key = (author, quote_text)
                    if not quote_text or not author or dedup_key in seen_keys:
                        continue

                    seen_keys.add(dedup_key)
                    records.append({
                        "page": page_num,
                        "author": author,
                        "quote": quote_text,
                        "tags": ", ".join(tags),
                        "tag_count": len(tags),
                        "source_url": page.url,
                    })

                next_btn = page.locator("li.next a")
                if next_btn.count() == 0 or page_num == max_pages:
                    break

                if delay > 0:
                    time.sleep(delay)

                next_btn.first.click()
                page.wait_for_load_state("domcontentloaded")

        except PlaywrightTimeoutError as e:
            print(f"[TIMEOUT] Timed out waiting for dynamic content: {e}")
        except Exception as e:
            print(f"[ERROR] Unexpected error during dynamic scraping: {e}")
        finally:
            browser.close()

    return records


def export_data(rows: list[dict]) -> None:
    if not rows:
        print("No data to export.")
        return

    csv_path = OUTPUT_DIR / "sample_quotes.csv"
    json_path = OUTPUT_DIR / "sample_quotes.json"

    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done! Saved {len(rows)} clean records to {csv_path} and {json_path}")


if __name__ == "__main__":
    data = scrape_dynamic_quotes(max_pages=3, delay=0.8)
    export_data(data)