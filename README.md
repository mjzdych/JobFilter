# Job Filter NL

Filters Netherlands job listings to flag Dutch language requirements and inflated experience demands. Built for international job seekers in the NL market.

## Quick start

```bash
pip install -r requirements.txt
python fetch_jobs.py
```

## What it does

1. Pulls job listings from free APIs (Arbeitnow, optionally Adzuna)
2. Filters for Netherlands locations
3. Detects Dutch language requirements (explicit mentions + Dutch-language postings)
4. Flags experience requirements (3+ years = "senior")
5. Shows you only the jobs you can actually apply to

## Adding Adzuna (more NL jobs)

1. Register free at https://developer.adzuna.com
2. Uncomment the Adzuna lines in `fetch_jobs.py`
3. Add your `app_id` and `app_key`

## Roadmap

- [ ] Adzuna integration
- [ ] Browser extension for LinkedIn/Indeed (process page you're viewing)
- [ ] LLM classification for better Dutch/experience detection
- [ ] Web dashboard (Streamlit or FastAPI)
- [ ] Deploy on AWS free tier


pip install -r requirements.txt

python -m venv jobfilter_venv
source jobfilter_venv/bin/activate
pip install requests beautifulsoup4