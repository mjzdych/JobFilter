NL_GREENHOUSE_SLUGS = ['adyen', 'optiverus', 'imc', 'finom', 'vinteden', 'speechify', 'planetlabs', 'nebius', 'sytac', 'teampicnic', 'reddit', 'dept', 'schubergphilis', 'hsogroupbv', 'workwize', 'suitsupply', 'databricks', 'stripe', 'elastic', 'gitlab', 'grafanalabs', 'cognite', 'rubrik', 'celonis', 'contentful']

def fetch_nl_jobs(slugs):
    all_jobs = []
    for slug in slugs:
        # fetch, filter NL, append dicts with title/location/url/company
    return all_jobs

jobs = fetch_nl_jobs(GREENHOUSE_SLUGS)
print(f"Total NL jobs: {len(jobs)}")
print(jobs[0])  # see the structure

