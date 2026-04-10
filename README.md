# dell_products

A Dell product explorer app with:
- FastAPI backend
- React-style frontend
- SQLite storage
- daily product collection flow

## Goal

At 8:00 AM, collect 5 Dell products, summarize them, store them, and present them as clickable cards in the web app.

## Notes

- scraping should be polite
- do not over-scrape
- after 3 denied attempts, skip or fall back to search discovery later

## Run locally

```bash
uvicorn backend.main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```
