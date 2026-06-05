#!/usr/bin/env python3
"""scraper.py - scrape book data from http://books.toscrape.com.

books.toscrape.com is a sandbox website built specifically for practicing
web scraping. This script walks through every catalogue page and, for each
book, collects:

    * title         - the book's title
    * price         - the price as shown on the page (e.g. "GBP 51.77")
    * rating        - star rating as an integer from 1 to 5
    * availability  - stock status text (e.g. "In stock")

The result is written to books.csv. The script is polite to the server:
it sends a normal User-Agent header and pauses briefly between requests.

Usage:
    python scraper.py
"""

import csv
import sys
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# First catalogue page; the script follows the "next" link from there.
START_URL = "http://books.toscrape.com/catalogue/page-1.html"
OUTPUT_FILE = "books.csv"
REQUEST_DELAY = 1.0  # seconds to wait between page requests (be gentle)
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; LearningScraper/1.0)"}

# The rating is encoded as a CSS class word: "star-rating Three".
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_rating(article) -> int:
    """Return the star rating (1-5) from a book's <p class="star-rating X">."""
    tag = article.select_one("p.star-rating")
    if tag is not None:
        for css_class in tag.get("class", []):
            if css_class in RATING_WORDS:
                return RATING_WORDS[css_class]
    return 0  # unknown / not found


def parse_book(article) -> dict:
    """Extract title, price, rating and availability from one book card."""
    return {
        "title": article.h3.a["title"].strip(),
        "price": article.select_one("p.price_color").get_text(strip=True),
        "rating": parse_rating(article),
        "availability": article.select_one("p.instock.availability").get_text(strip=True),
    }


def scrape(session: requests.Session) -> tuple[list[dict], int]:
    """Walk every catalogue page. Return (list_of_books, pages_visited)."""
    books: list[dict] = []
    pages = 0
    url = START_URL

    while url:
        response = session.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        response.encoding = "utf-8"  # site serves UTF-8; keeps the price symbol clean
        pages += 1

        soup = BeautifulSoup(response.text, "html.parser")
        cards = soup.select("article.product_pod")
        for article in cards:
            books.append(parse_book(article))

        print(f"  page {pages:>2}: {len(cards):>2} books")

        # Follow pagination: the "next" button exists on every page but the last.
        next_link = soup.select_one("li.next a")
        url = urljoin(url, next_link["href"]) if next_link else None

        # Be polite: pause before requesting the next page.
        if url:
            time.sleep(REQUEST_DELAY)

    return books, pages


def save_csv(books: list[dict], path: str) -> None:
    """Write the collected books to a CSV file (UTF-8)."""
    fieldnames = ["title", "price", "rating", "availability"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    print("Scraping http://books.toscrape.com ...")
    with requests.Session() as session:
        try:
            books, pages = scrape(session)
        except requests.RequestException as exc:
            print(f"Network error: {exc}")
            return 1

    save_csv(books, OUTPUT_FILE)

    print("-" * 40)
    print("Report")
    print(f"  Books collected: {len(books)}")
    print(f"  Pages visited:   {pages}")
    print(f"  Saved to:        {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
