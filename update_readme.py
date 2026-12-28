
import os
import json
import urllib.request
from datetime import datetime, timezone

USERNAME = "MehediNoorNeo"
TOKEN = os.environ["GITHUB_TOKEN"]

# Fetch public repositories
url = (
    f"https://api.github.com/users/{USERNAME}/repos"
    "?type=owner&sort=updated&per_page=100"
)

request = urllib.request.Request(
    url,
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
)

with urllib.request.urlopen(request) as response:
    repositories = json.loads(response.read().decode("utf-8"))

# Select latest 5 public, non-fork repositories
repositories = [
    repo for repo in repositories
    if not repo["fork"]
    and not repo["private"]
    and repo["name"] != USERNAME
][:5]

# Generate Markdown
project_lines = []

for repo in repositories:
    name = repo["name"]
    description = repo["description"] or "No description available."
    language = repo["language"] or "Not specified"
    stars = repo["stargazers_count"]
    link = repo["html_url"]

    project_lines.append(
        f"- **[{name}]({link})** — {description} "
        f"| {language} | ⭐ {stars}"
    )

projects_content = "\n".join(project_lines)

if not projects_content:
    projects_content = "No public repositories found."

# Generate update timestamp
updated = datetime.now(timezone.utc).strftime(
    "%d %B %Y, %H:%M UTC"
)

# Read README
with open("README.md", "r", encoding="utf-8") as file:
    readme = file.read()

# Replace content between markers
def update_section(readme, start_marker, end_marker, new_content):
    if start_marker not in readme or end_marker not in readme:
        raise ValueError(f"Missing README markers: {start_marker}")

    before, remaining = readme.split(start_marker, 1)
    _, after = remaining.split(end_marker, 1)

    return (
        before
        + start_marker
        + "\n"
        + new_content
        + "\n"
        + end_marker
        + after
    )

readme = update_section(
    readme,
    "<!-- REPOSITORIES:START -->",
    "<!-- REPOSITORIES:END -->",
    projects_content
)

readme = update_section(
    readme,
    "<!-- LAST_UPDATED:START -->",
    "<!-- LAST_UPDATED:END -->",
    f"Last successfully updated: **{updated}**"
)

# Save updated README
with open("README.md", "w", encoding="utf-8") as file:
    file.write(readme)

print("GitHub Profile README updated successfully!")
