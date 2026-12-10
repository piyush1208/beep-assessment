# Notes

- **Broke:** `min_years` took the last number. "0-2 yrs" gave 2. Now it takes the smallest.
- **Broke:** city aliases matched lowercase only. Now case and extra spaces are ignored.
- **Broke:** `dedupe` was case-sensitive and kept `?utm_source=` copies. Now fixed. Feed: 325 → 300 unique → 206 fresher.
- **Assumption:** a duplicate is now company + title + city + link (tracking params dropped). Company + title + city alone merged 56 groups of different posts, which hid freshers. A job with no `url` falls back to the old rule.
- **Built both tracks:** `search()` + `GET /jobs?city=&q=` (`server.py`, stdlib only), and a mobile-first page (`index.html`). The task asks for one.
- **Server:** cleans the data once at start, then only filters. Errors return a JSON 500.
- **Threw away:** a framework (Flask/FastAPI) and a copy of the filter logic in JavaScript.
- **Left alone:** odd data like "Senior Software Engineer" marked "Fresher". The feed trusts the experience field.
- Run: `pytest -q`, then `python server.py` → http://localhost:8000
