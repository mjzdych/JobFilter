"""
Job Filter MVP - Day 1.5
Fetches job listings from free APIs and filters for Netherlands.
Flags: Dutch language required, inflated experience requirements.
Now with language detection for Dutch-written descriptions.
"""

import requests
import json
import re
from datetime import datetime

try:
    from lingua import LanguageDetectorBuilder, Language
    detector = LanguageDetectorBuilder.from_languages(
        Language.DUTCH, Language.ENGLISH, Language.GERMAN, Language.FRENCH
    ).build()
    HAS_LINGUA = True
    print("Language detection: lingua (high accuracy)")
except ImportError:
    try:
        from langdetect import detect as _langdetect
        HAS_LINGUA = False
        print("Language detection: langdetect (install lingua-language-detector for better results)")
    except ImportError:
        HAS_LINGUA = False
        _langdetect = None
        print("WARNING: No language detection library found.")
        print("  Install one:  pip install lingua-language-detector")
        print("  Or fallback:  pip install langdetect")


# --- CONFIG ---
NL_CITIES = [
    "amsterdam", "rotterdam", "utrecht", "eindhoven", "den haag",
    "the hague", "delft", "leiden", "groningen", "maastricht",
    "tilburg", "breda", "nijmegen", "arnhem", "haarlem",
    "almere", "zaandam", "hilversum", "hoofddorp", "schiphol",
    "netherlands", "nederland"
]

DUTCH_SIGNALS = [
    "dutch required", "dutch is required", "native dutch", "fluency dutch",
    "fluent dutch", "vloeiend nederlands", "nederlandse taal", "fluent in dutch"
    "beheersing van de nederlandse taal", "je spreekt vloeiend",
    "in het nederlands", "taal: nederlands", "dutch speaker",
    "dutch-speaking", "nederlandstalig", "moedertaal nederlands",
    "uitstekende beheersing", "goede beheersing van het nederlands",
    "je beheerst de nederlandse taal", "dutch language skills",
    "proficiency in dutch", "dutch is a must", "must speak dutch",
    "dutch fluency", "communiceren in het nederlands",
]

# Patterns in job descriptions that are actually written in Dutch
DUTCH_TEXT_SIGNALS = [
    "wat ga je doen", "wat bied je", "wat wij bieden",
    "jouw profiel", "wat verwachten wij", "jouw taken",
    "over de functie", "wij zoeken", "jouw rol",
    "wat breng je mee", "jouw werkzaamheden",
    "solliciteer", "arbeidsvoorwaarden",
]

# EXPERIENCE_PATTERN = re.compile(
#     r'(\d+)\+?\s*(?:years?|jaar|jr)\s*(?:of\s+)?(?:\w+\s+)?(?:experience|ervaring|work)',
#     re.IGNORECASE
# )

EXPERIENCE_PATTERN = re.compile(
    r'(\d+)\+?\s*(?:years?|jaar|jr)',
    re.IGNORECASE
)

def is_nl_location(location: str) -> bool:
    loc_lower = location.lower()
    return any(city in loc_lower for city in NL_CITIES)


def strip_html(text: str) -> str:
    """Remove HTML tags to get plain text for language detection."""
    clean = re.sub(r'<[^>]+>', ' ', text)
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def detect_language_is_dutch(text: str) -> bool:
    """Detect if text is primarily written in Dutch using available library."""
    plain = strip_html(text)
    if len(plain) < 50:
        return False

    if HAS_LINGUA:
        result = detector.detect_language_of(plain)
        return result == Language.DUTCH

    if _langdetect is not None:
        try:
            lang = _langdetect(plain)
            return lang == "nl"
        except Exception:
            return False

    return False


def detect_dutch_required(title: str, description: str) -> dict:
    """Returns (is_dutch_required: bool, reason: str)."""
    text = f"{title} {description}".lower()

    # 0. "native...dutch" in title
    if re.search(r'native\b.*\bdutch', title.lower()):
        return {"flagged": True, "reason": "explicit: 'native...dutch' in title"}

    # 1. Check explicit Dutch language requirements in text
    for signal in DUTCH_SIGNALS:
        if signal in text:
            return {"flagged": True, "reason": f"explicit: '{signal}'"}

    # 2. Check Dutch section headers / structural phrases
    dutch_text_count = sum(1 for signal in DUTCH_TEXT_SIGNALS if signal in text)
    if dutch_text_count >= 2:
        return {"flagged": True, "reason": f"dutch_sections: {dutch_text_count} matches"}

    # 3. Language detection on the description body
    if detect_language_is_dutch(description):
        return {"flagged": True, "reason": "language_detection: description is in Dutch"}

    return {"flagged": False, "reason": None}


def detect_experience_years(description: str) -> int | None:
    matches = EXPERIENCE_PATTERN.findall(description)
    if matches:
        return max(int(m) for m in matches)
    return None


def classify_job(job: dict) -> dict:
    title = job.get("title", "")
    description = job.get("description", "")

    dutch_result = detect_dutch_required(title, description)
    exp_years = detect_experience_years(description)

     # Title-based seniority check
    title_lower = title.lower()
    title_senior = any(w in title_lower for w in ["senior", "lead", "principal", "staff", "head of", "director"])


    job["_dutch_required"] = dutch_result["flagged"]
    job["_dutch_reason"] = dutch_result["reason"]
    job["_experience_years"] = exp_years
    job["_senior"] = exp_years is not None and exp_years >= 3 or title_senior

    return job


# --- FETCHERS ---

def fetch_arbeitnow(max_pages: int = 5) -> list[dict]:
    """Fetch jobs from Arbeitnow free API."""
    print("Fetching from Arbeitnow...")
    all_jobs = []
    page = 1

    while page <= max_pages:
        try:
            resp = requests.get(
                "https://www.arbeitnow.com/api/job-board-api",
                params={"page": page},
                timeout=15
            )
            resp.raise_for_status()
            data = resp.json()
            jobs = data.get("data", [])
            if not jobs:
                break

            for j in jobs:
                j["_source"] = "arbeitnow"
            all_jobs.extend(jobs)
            page += 1

        except Exception as e:
            print(f"  Error on page {page}: {e}")
            break

    print(f"  Got {len(all_jobs)} total listings")
    return all_jobs


def fetch_adzuna(app_id: str, app_key: str, max_pages: int = 3) -> list[dict]:
    """Fetch NL jobs from Adzuna API. Requires free API key from developer.adzuna.com"""
    print("Fetching from Adzuna (NL)...")
    all_jobs = []

    for page in range(1, max_pages + 1):
        try:
            resp = requests.get(
                f"https://api.adzuna.com/v1/api/jobs/nl/search/{page}",
                params={
                    "app_id": app_id,
                    "app_key": app_key,
                    "results_per_page": 50,
                    "content-type": "application/json",
                },
                timeout=15
            )
            resp.raise_for_status()
            data = resp.json()
            results = data.get("results", [])
            if not results:
                break

            for r in results:
                # Normalize to common format
                all_jobs.append({
                    "title": r.get("title", ""),
                    "company_name": r.get("company", {}).get("display_name", ""),
                    "location": r.get("location", {}).get("display_name", ""),
                    "description": r.get("description", ""),
                    "url": r.get("redirect_url", ""),
                    "created_at": r.get("created", ""),
                    "tags": [],
                    "_source": "adzuna",
                })

        except Exception as e:
            print(f"  Error on page {page}: {e}")
            break

    print(f"  Got {len(all_jobs)} NL listings")
    return all_jobs


# --- MAIN ---

def main():
    # 1. Fetch from Arbeitnow (always available, no key)
    arbeitnow_jobs = fetch_arbeitnow(max_pages=5)

    # 2. Filter for Netherlands
    nl_jobs = [j for j in arbeitnow_jobs if is_nl_location(j.get("location", ""))]
    print(f"\nNetherlands jobs from Arbeitnow: {len(nl_jobs)}")

    # 3. Optionally fetch from Adzuna (already NL-filtered)
    # Uncomment and add your keys after registering at developer.adzuna.com:
    # adzuna_jobs = fetch_adzuna("YOUR_APP_ID", "YOUR_APP_KEY")
    # nl_jobs.extend(adzuna_jobs)

    # 4.1 Classify each job
    for job in nl_jobs:
        classify_job(job)

    # 4.2 Filter by role keywords (if provided)
    import sys
    search_terms = []
    for i, arg in enumerate(sys.argv):
        if arg == "--search" and i + 1 < len(sys.argv):
            search_terms = [t.strip().lower() for t in sys.argv[i + 1].split(",")]

    if search_terms:
        def matches_role(job):
            title = job.get("title", "").lower()
            return any(term in title for term in search_terms)
        nl_jobs = [j for j in nl_jobs if matches_role(j)]
        print(f"After role filter: {len(nl_jobs)} jobs matching {search_terms}")

    # Exclude internships
    nl_jobs = [j for j in nl_jobs if not any(w in j.get("title", "").lower() for w in ["intern", "stage", "stagiair", "werkstudent"])]

    # 5 Summary
    dutch_required = [j for j in nl_jobs if j["_dutch_required"]]
    senior_roles = [j for j in nl_jobs if j["_senior"]]
    accessible = [j for j in nl_jobs if not j["_dutch_required"] and not j["_senior"]]

    print(f"\n{'='*60}")
    print(f"RESULTS SUMMARY")
    print(f"{'='*60}")
    print(f"Total NL jobs found:        {len(nl_jobs)}")
    print(f"Dutch language required:     {len(dutch_required)}")
    print(f"3+ years experience needed:  {len(senior_roles)}")
    print(f"Accessible for you:          {len(accessible)}")
    print(f"{'='*60}\n")

  

    # 6. Show accessible jobs
    if accessible:
        print("JOBS MATCHING YOUR PROFILE:\n")
        for j in accessible:
            exp = j["_experience_years"]
            exp_str = f" | {exp}y exp" if exp else ""
            print(f"  {j.get('title', 'N/A')}")
            print(f"  {j.get('company_name', 'N/A')} - {j.get('location', 'N/A')}{exp_str}")
            print(f"  {j.get('url', 'N/A')}")
            print()

    # 7. Show Dutch-required jobs (so user knows what they're missing)
    if dutch_required:
        print(f"\nFILTERED OUT (Dutch required): {len(dutch_required)} jobs")
        for j in dutch_required[:5]:
            print(f"  - {j.get('title')} @ {j.get('company_name')}")
        if len(dutch_required) > 5:
            print(f"  ... and {len(dutch_required) - 5} more")

    # 8. Save all results to JSON
    output = {
        "fetched_at": datetime.now().isoformat(),
        "total": len(nl_jobs),
        "dutch_required_count": len(dutch_required),
        "senior_count": len(senior_roles),
        "accessible_count": len(accessible),
        "jobs": nl_jobs,
    }

    with open("results.json", "w") as f:
        json.dump(output, f, indent=2, default=str)

    print(f"\nFull results saved to results.json")

    with open("accessible.json", "w") as f:
        json.dump([job for job in nl_jobs if not job["_dutch_required"] and not job["_senior"]], f, indent=2, default=str)
    print(f"Accessible jobs saved to accessible.json ({len(accessible)} jobs)")


if __name__ == "__main__":
    main()