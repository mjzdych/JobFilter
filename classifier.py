import requests
import json
from dotenv import load_dotenv

load_dotenv()

def classify_job(job):
    prompt = f"""Analyze this job posting and return ONLY valid JSON with these fields:
- dutch_required (boolean): is Dutch language required?
- seniority (string): "intern", "junior", "mid", or "senior" based on actual requirements, not title
- is_ai_ml (boolean): is this an AI, ML, data science, or data engineering role? is this a role that would be a good fit for Master of AI graduate?
- years_experience (integer or null): minimum years of experience required

Job title: {job["title"]}
Company: {job["company"]}
Description: {job["description"]}"""

    response = requests.post("http://localhost:11434/api/chat", json={
        "model": "llama3.2",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    })

    content = response.json()["message"]["content"]
    start = content.find("{")
    end = content.rfind("}") + 1
    try:
        return json.loads(content[start:end])
    except json.JSONDecodeError:
        return None