import requests
import json
from bs4 import BeautifulSoup

# response for greenhouse
# response = requests.get("https://boards-api.greenhouse.io/v1/boards/adyen/jobs")


# check if jobs exist
# print(response.status_code)
# print(len(response.json()["jobs"]))  # number of open jobs

# response = requests.get("https://boards-api.greenhouse.io/v1/boards/adyen/jobs")
# data = response.json()["jobs"]
# print(f"Total number of jobs: {len(data)}")

# # Look at one job's structure
# job = data[0]
# print(job.keys())
# print(f"Title: {job['title']}")
# print(f"Location: {job['location']['name']}")
# print(f"URL: {job['absolute_url']}")

# # NL specific roles
# nl_jobs = [job for job in data if "amsterdam" in job["location"]["name"].lower() or "netherlands" in job["location"]["name"].lower()]
# print(f"NL jobs: {len(nl_jobs)}")
# for j in nl_jobs[:5]:
#     print(f"  {j['title']} — {j['location']['name']}")


# GREENHOUSE_SLUGS = [
#     "adyen", "optiverus", "imc", "finom", "vinteden", "speechify",
#     "planetlabs", "nebius", "sytac", "teampicnic", "reddit", "dept",
#     "schubergphilis", "hsogroupbv", "workwize", "suitsupply",
#      "bird", "databricks", "stripe", "figma", "cloudflare",
#     "elastic", "gitlab", "grafanalabs", "cognite", "rubrik",
#     "celonis", "dataiku", "collibra", "contentful", "remotecom", "lyft", "pinterest", "twilio",
#     "okta", "mongodb"
# ]
# slugs = []
# for slug in GREENHOUSE_SLUGS:
#     r = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
#     if r.status_code == 200:
#         jobs = r.json().get("jobs", [])
#         nl = [j for j in jobs if "netherlands" in j["location"]["name"].lower() 
#               or "amsterdam" in j["location"]["name"].lower()]
#         if len(nl) != 0:
#             print(f"{slug}: {len(jobs)} total, {len(nl)} NL")
#             slugs.append(slug)
#     else:
#         print(f"{slug}: failed")
# print(slugs)


from bs4 import BeautifulSoup
test = "<p><strong>This is Adyen</strong></p>"
print(BeautifulSoup(test, "html.parser").get_text())