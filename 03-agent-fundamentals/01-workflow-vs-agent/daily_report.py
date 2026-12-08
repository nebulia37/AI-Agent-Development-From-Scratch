import os
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from datetime import date

API_KEY = os.environ.get("API_KEY")
BASE_URL = os.environ.get("BASE_URL")

if not API_KEY or not BASE_URL:
    raise RuntimeError("Please set API_KEY and BASE_UEL environment variables first")

# first step: get the github trending page
def fetch_trending():
    url="https://github.com/trending?since=daily"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text

def parse_repos(html):
    soup = BeautifulSoup(html, "html.parser")
    repos = []
    for article in soup.select("article.Box-row"):
        link = article.select_one("h2 a")
        name = link["href"].strip("/") if link else "unknown"

        desc_tag = article.select_one("p.col-9")
        desc = desc_tag.text.strip() if desc_tag else "no description"

        lang_tag = article.select_one('span[itemprop="programminglanguage"]')
        lang = lang_tag.text.strip() if lang_tag else ""

        # 今日新增 star
        stars_tag = article.select_one("span.d-inline-block.float-sm-right")
        stars = stars_tag.text.strip() if stars_tag else ""

        repos.append(f"- {name} ({lang}) {stars}\n {desc}")
    return repos

def summarize(repos):
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    repo_text = "\n".join(repos[:15])
    response = client.chat.completions.create(
        model = "deepseek-flash",
        messages = [{
            "role": "user",
            "content": f"面是今天 GitHub Trending 的热门项目列表，"
                       f"请用中文写一份简短的日报摘要，"
                       f"挑出最值得关注的 5 个项目，"
                       f"简要说明每个项目是做什么的、为什么值得关注。"
                       f"\n\n{repo_text}"
        }],
        extra_body={"thinking":{"type": "disabled"}}
    )
    return response.choices[0].message.content

def save_report(summary):
    filename=f"trending_{date.today()}.md"
    with open(filename, "w") as f:
        f.write(f"#github trending report ({date.today()})\n\n")
        f.write(summary)
    print(f"report is already stored in {filename}")

html = fetch_trending()
repos = parse_repos(html)
summary = summarize(repos)
save_report(summary)
