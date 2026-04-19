# Notes

## Daily collection behavior

- Run the Dell product collector at 8:00 AM
- Collect 5 products
- Store them in SQLite
- Show them in the web app as clickable cards

## Scraping policy

- Keep requests light
- If denied repeatedly, stop trying for that cycle
- Use a few Dell storefront/category entry pages instead of broad crawling
- Fallback from product-card extraction to product-ish link extraction
- Later we can add a search fallback and richer per-product page extraction

## Notification goal

Later, connect this to an OpenClaw-driven alert so Mr. John can be told when the 8:00 AM refresh is happening or has completed.
