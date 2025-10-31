#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "requests",
#   "matplotlib",
# ]
# ///

import argparse
import csv
import os
import sys
import datetime
import requests
import matplotlib.pyplot as plt


def get_github_commit_data(owner, repo, token=None):
    """
    Fetches commit data from the GitHub API.
    """
    api_url = f"https://api.github.com/repos/{owner}/{repo}/commits"
    commits = []
    page = 1
    headers = {"User-Agent": "GitHub Contributor Analyzer"}
    if token:
        headers["Authorization"] = f"token {token}"
    while True:
        response = requests.get(
            api_url,
            params={"per_page": 100, "page": page},
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            break
        commits.extend(data)
        page += 1
    return commits


def process_commit_data(commits):
    """
    Processes the commit data from the GitHub API.
    """
    quarterly_data = {}
    today = datetime.date.today()

    for commit in commits:
        if commit["author"] and (
            commit["author"]["login"] == "dependabot[bot]"
            or commit["commit"]["author"]["name"] == "Kubernetes Prow Robot"
        ):
            continue

        commit_date = datetime.datetime.fromisoformat(
            commit["commit"]["author"]["date"].replace("Z", "+00:00")
        ).date()

        # Determine the quarter of the commit
        quarter = f"{commit_date.year}-Q{(commit_date.month - 1) // 3 + 1}"

        if quarter not in quarterly_data:
            quarterly_data[quarter] = {}

        author_name = commit["commit"]["author"]["name"]
        author_email = commit["commit"]["author"]["email"]
        author = f"{author_name},{author_email}"

        if author not in quarterly_data[quarter]:
            quarterly_data[quarter][author] = 0
        quarterly_data[quarter][author] += 1

    # Get the last 8 complete quarters
    last_8_quarters = {}
    today_quarter = (today.month - 1) // 3 + 1
    current_year = today.year
    for i in range(5, 1, -1):
        quarter = today_quarter - i
        year = current_year
        if quarter <= 0:
            quarter += 4
            year -= 1
        quarter_str = f"{year}-Q{quarter}"
        if quarter_str in quarterly_data:
            last_8_quarters[quarter_str] = quarterly_data[quarter_str]

    return last_8_quarters


def create_contributor_chart(data, repo_name, filename, show_chart=False):
    """
    Creates a stacked bar chart of commits by email domain per quarter.
    """
    domain_data = {}
    for quarter, quarter_data in data.items():
        domain_data[quarter] = {}
        for author, commits in quarter_data.items():
            domain = author.split(",")[1].split("@")[1]
            if domain not in domain_data[quarter]:
                domain_data[quarter][domain] = 0
            domain_data[quarter][domain] += commits

    quarters = sorted(domain_data.keys())
    domains = sorted(
        list(
            set(
                domain
                for quarter_data in domain_data.values()
                for domain in quarter_data.keys()
            )
        )
    )

    x = range(len(quarters))

    fig, ax = plt.subplots(figsize=(12, 6))

    bottom = [0] * len(quarters)
    for domain in domains:
        counts = [domain_data.get(quarter, {}).get(domain, 0) for quarter in quarters]
        bars = ax.bar(x, counts, bottom=bottom, label=domain)
        ax.bar_label(bars, labels=[domain if count > 0 else "" for count in counts], label_type='center')
        bottom = [bottom[i] + counts[i] for i in range(len(quarters))]

    ax.set_ylabel("Commits")
    ax.set_title(f"Commits by Email Domain per Quarter for {repo_name}")
    ax.set_xticks(x)
    ax.set_xticklabels(quarters)

    plt.tight_layout()
    plt.savefig(filename)
    print(f"Chart saved to {filename}")
    if show_chart:
        plt.show()


def export_to_csv(data, filename):
    """Exports the analysis results to a CSV file."""
    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Quarter", "Name", "Email", "Commits"])
        for quarter, quarter_data in data.items():
            sorted_contributors = sorted(
                quarter_data.items(), key=lambda item: item[1], reverse=True
            )
            for i, (author, commits) in enumerate(sorted_contributors):
                if i >= 10:
                    break
                name, email = author.split(",")
                writer.writerow([quarter, name, email, commits])


def main():
    """
    Main function to run the script.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("github_repo_url", help="The URL of the GitHub repository.")
    parser.add_argument(
        "--show-chart",
        action="store_true",
        help="Display the chart in an interactive window.",
    )
    args = parser.parse_args()

    github_url = args.github_repo_url
    token = os.environ.get("GITHUB_TOKEN")

    if not token:
        print(
            "GITHUB_TOKEN environment variable not set. "
            "Please set it to your GitHub personal access token."
        )

    try:
        owner, repo = github_url.split("/")[-2:]
    except ValueError:
        print(
            "Invalid GitHub URL format. "
            "Please use the format: https://github.com/owner/repo"
        )
        sys.exit(1)

    try:
        commits = get_github_commit_data(owner, repo, token)
        processed_data = process_commit_data(commits)

        repo_name = f"{owner}-{repo}"
        chart_filename = f"{repo_name}-contributors.png"
        csv_filename = f"{repo_name}-contributors.csv"

        create_contributor_chart(
            processed_data, f"{owner}/{repo}", chart_filename, args.show_chart
        )
        export_to_csv(processed_data, csv_filename)
        print(f"Data saved to {csv_filename}")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from GitHub API: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
