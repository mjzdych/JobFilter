import requests
import json
from bs4 import BeautifulSoup
import html

# companies with postings on the greenhouse 
NL_GREENHOUSE_SLUGS = ['adyen', 'optiverus', 'imc', 'finom', 'vinteden', 'speechify', 'planetlabs', 
                       'nebius', 'sytac', 'teampicnic', 'reddit', 'dept', 'schubergphilis', 'hsogroupbv', 'workwize', 'suitsupply', 'databricks', 'stripe', 
                       'elastic', 'gitlab', 'grafanalabs', 'cognite', 'rubrik', 'celonis', 'contentful']

def strip_html(html_string):
    unescaped = html.unescape(html_string)
    return BeautifulSoup(unescaped, "html.parser").get_text()

def fetch_nl_jobs(slugs_list):
    all_jobs = []
    for slug in slugs_list: # fetch, filter NL, append dicts with title/location/url/company
        r = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true")
        if r.status_code == 200:
            jobs = r.json().get("jobs", [])
            nl = [j for j in jobs if "netherlands" in j["location"]["name"].lower() 
                  or "amsterdam" in j["location"]["name"].lower()]
            if len(nl) != 0:
                print(f"{slug}: {len(jobs)} total, {len(nl)} NL")
                for job in nl: 
                    all_jobs.append({"title": job["title"], "location": job["location"]["name"], "url": job["absolute_url"], "company": job.get("company_name", slug), "description": strip_html(job.get("content", ""))})
        else:
            print(f"{slug}: failed")
    return all_jobs


jobs = fetch_nl_jobs(NL_GREENHOUSE_SLUGS)
print(f"Total NL jobs: {len(jobs)}")
print(jobs[0]) 

# save the file 
with open("nl_jobs.json", "w") as f:
    json.dump(jobs, f, indent=2)