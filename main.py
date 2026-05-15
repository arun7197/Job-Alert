import requests
from bs4 import BeautifulSoup
import json
import os
import time
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

URL = "https://freshershunt.in/off-campus-drive-jobs/off-campus-drive/"

def send_telegram(msg):
    api = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    requests.post(api, data={
        "chat_id": CHAT_ID,
        "text": msg
    })

def load_old_jobs():
    try:
        with open("jobs.json", "r") as f:
            return set(json.load(f))
    except:
        return set()

def save_jobs(jobs):
    with open("jobs.json", "w") as f:
        json.dump(list(jobs), f)

def scrape_jobs():

    print("Checking jobs...")

    r = requests.get(
        URL,
        timeout=10,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    soup = BeautifulSoup(r.text, "html.parser")

    jobs = []

    posts = soup.select("h2.entry-title a")[:5]

    for post in posts:

        title = post.text.strip()
        link = post.get("href")

        jobs.append({
            "title": title,
            "link": link
        })

    return jobs

def check_new_jobs():

    old_links = load_old_jobs()

    new_jobs = scrape_jobs()

    current_links = set()

    keywords = [
        "software",
        "developer",
        "frontend",
        "backend",
        "full stack",
        "python",
        "intern",
        "sde"
    ]

    for job in new_jobs:

        title = job["title"].lower()

        current_links.add(job["link"])

        # Skip unwanted roles
        if "qa" in title:
            continue

        # Only allow useful tech roles
        if not any(k in title for k in keywords):
            continue

        # Check if new
        if job["link"] not in old_links:

            message = f"""
🚀 NEW JOB POSTED

{job['title']}

{job['link']}
"""

            print(message)

            send_telegram(message)

    save_jobs(current_links)

while True:

    try:
        check_new_jobs()

    except Exception as e:
        print("Error:", e)

    time.sleep(3600)