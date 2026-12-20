# Job Filter NL

LLM-powered job listing aggregator that pulls from company career pages (Greenhouse ATS) and classifies listings for international job seekers in the Netherlands.

Built to solve a real problem: job boards label roles "junior" while requiring 2+ years of experience, and don't tell you Dutch is required until you've read the whole posting.

## Quick start

```bash
python -m venv jobfilter_venv
source jobfilter_venv/bin/activate
pip install -r requirements.txt
```

Fetch jobs:
```bash
python greenhouse_fetcher.py
```

Classify jobs (requires [Ollama](https://ollama.com) running locally):
```bash
ollama pull llama3.2
python classifier.py
```

## What it does

1. Fetches job listings from Greenhouse ATS API across 25 NL-market companies (Adyen, Databricks, Stripe, Picnic, IMC, etc.)
2. Filters for Netherlands locations
3. Strips double-encoded HTML from job descriptions
4. Classifies each listing with a local LLM (llama3.2 via Ollama):
   - `dutch_required` (boolean): is Dutch language required?
   - `seniority` (intern / junior / mid / senior): based on actual requirements, not title
   - `is_ai_ml` (boolean): is this an AI/ML/data science role?
   - `years_experience` (integer or null): minimum years required

## Seniority labeling rules

The classifier uses requirements-based seniority, not job titles:

- **intern**: explicitly named internship, traineeship, or early talent programme
- **junior**: 0-1 years experience required, regardless of title
- **mid**: 2-4 years experience required, regardless of title
- **senior**: 5+ years, or 4 years with leadership/ownership expectations

When a job title says "junior" but requires 2+ years, we label it **mid** because the actual barrier to entry is what matters to job seekers.

## Eval dataset

`eval_dataset.json` contains 23 manually labeled jobs used as a golden dataset to measure classifier accuracy. Labels were assigned by reading the full job description and applying the seniority rules above.

## Data source

Jobs are fetched from the public Greenhouse ATS API:
```
https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true
```
No API key needed. No scraping. No ToS violations.

## Tech stack

- Python, Requests, BeautifulSoup
- Ollama (local LLM inference, llama3.2)
- Greenhouse ATS API

## Roadmap

- [ ] Eval framework: score classifier accuracy against golden dataset
- [ ] Pydantic structured output validation
- [ ] Few-shot prompt improvements (guided by eval results)
- [ ] FastAPI wrapper
- [ ] Docker containerization
- [ ] RAG + embeddings for CV-to-job matching
- [ ] Market analysis dashboard
