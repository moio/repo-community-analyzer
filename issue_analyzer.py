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


def get_github_issue_data(owner, repo, token=None):
    """
    Fetches issue data from the GitHub API for the last year.
    """
    api_url = f"https://api.github.com/repos/{owner}/{repo}/issues"
    issues = []
    page = 1
    headers = {"User-Agent": "GitHub Issue Analyzer"}
    if token:
        headers["Authorization"] = f"token {token}"
    while True:
        response = requests.get(
            api_url,
            params={"state": "all", "per_page": 1000, "page": page},
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            break
        issues.extend([issue for issue in data if "pull_request" not in issue])
        page += 1
    return issues


def process_issue_data(issues):
    """
    Processes the raw issue data from the GitHub API.
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    weeks = [now - datetime.timedelta(weeks=i) for i in range(52)]
    weeks.reverse()

    # Calculate baseline
    baseline_week = weeks[0]
    baseline_opened = 0
    baseline_closed = 0
    for issue in issues:
        created_at = datetime.datetime.fromisoformat(
            issue["created_at"].replace("Z", "+00:00")
        )
        if created_at <= baseline_week:
            baseline_opened += 1
            if issue["closed_at"]:
                closed_at = datetime.datetime.fromisoformat(
                    issue["closed_at"].replace("Z", "+00:00")
                )
                if closed_at <= baseline_week:
                    baseline_closed += 1

    opened_in_week = []
    closed_in_week = []
    open_in_week = []

    for week_start in weeks:
        opened_count = 0
        closed_count = 0
        for issue in issues:
            created_at = datetime.datetime.fromisoformat(
                issue["created_at"].replace("Z", "+00:00")
            )
            if created_at <= week_start:
                opened_count += 1
                if issue["closed_at"]:
                    closed_at = datetime.datetime.fromisoformat(
                        issue["closed_at"].replace("Z", "+00:00")
                    )
                    if closed_at <= week_start:
                        closed_count += 1

        opened_in_week.append(opened_count - baseline_opened)
        closed_in_week.append(closed_count - baseline_closed)
        open_in_week.append(opened_count - closed_count)

    return {
        "opened_in_week": opened_in_week,
        "closed_in_week": closed_in_week,
        "open_in_week": open_in_week,
    }


def export_to_csv(issues, filename):
    """Exports the analysis results to a CSV file."""
    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(
            [
                "id",
                "number",
                "title",
                "user",
                "state",
                "created_at",
                "closed_at",
                "updated_at",
            ]
        )
        for issue in issues:
            writer.writerow(
                [
                    issue["id"],
                    issue["number"],
                    issue["title"],
                    issue["user"]["login"],
                    issue["state"],
                    issue["created_at"],
                    issue["closed_at"],
                    issue["updated_at"],
                ]
            )


def create_issue_chart(weekly_data, repo_name, filename, show_chart=False):
    """
    Creates a line chart of opened and closed issues.
    """
    weeks = range(len(weekly_data["opened_in_week"]))
    plt.figure(figsize=(12, 6))
    plt.plot(weeks, weekly_data["opened_in_week"], label="Opened Issues (since week 0)")
    plt.plot(weeks, weekly_data["closed_in_week"], label="Closed Issues (since week 0)")
    plt.plot(weeks, weekly_data["open_in_week"], label="Open Issues (at start of week)")
    plt.xlabel("Weeks")
    plt.ylabel("Issue Count")
    plt.title(f"Issue Trends for {repo_name} (Last Year)")
    plt.legend()
    plt.grid(True)
    plt.savefig(filename)
    print(f"Chart saved to {filename}")
    if show_chart:
        plt.show()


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
        issues = get_github_issue_data(owner, repo, token)
        weekly_data = process_issue_data(issues)

        repo_name = f"{owner}-{repo}"
        chart_filename = f"{repo_name}-issues.png"
        csv_filename = f"{repo_name}-issues.csv"

        export_to_csv(issues, csv_filename)
        print(f"Data saved to {csv_filename}")
        create_issue_chart(
            weekly_data, f"{owner}/{repo}", chart_filename, args.show_chart
        )

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from GitHub API: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
