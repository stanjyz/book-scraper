# Book Scraper

`scraper.py` collects the full book catalogue from
[books.toscrape.com](http://books.toscrape.com) — a sandbox website built for
practicing web scraping. It walks through all 50 catalogue pages and, for each
book, records four fields:

- **title** — book title
- **price** — price as shown (e.g. `£51.77`)
- **rating** — star rating as an integer 1–5
- **availability** — stock status (e.g. `In stock`)

The results are written to **`books.csv`** (a sample output is included in this
folder). The scraper is polite to the server: it sends a normal User-Agent
header and pauses 1 second between page requests.

## Requirements

- Python 3.9+
- Dependencies listed in `requirements.txt` (`requests`, `beautifulsoup4`)

## Install

Install the dependencies (ideally inside a virtual environment):

```bash
pip install -r requirements.txt
```

## Run

```bash
python scraper.py
```

The script prints progress per page and a short report at the end:

```
Report
  Books collected: 1000
  Pages visited:   50
  Saved to:        books.csv
```

## Files

| File               | Purpose                                  |
|--------------------|------------------------------------------|
| `scraper.py`       | The scraper script                       |
| `requirements.txt` | Python dependencies                      |
| `books.csv`        | Example output (1000 books)              |
| `.gitignore`       | Ignore caches, virtual envs, temp files  |
| `README.md`        | This file                                |
