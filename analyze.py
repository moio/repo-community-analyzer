import subprocess
import datetime
import csv

def get_contributors(start_date, end_date):
    """
    Returns all contributors to the Git repository in the current directory within a specified date range.
    """
    try:
        log_output = subprocess.check_output([
            'git', 'log',
            f'--since={start_date}',
            f'--until={end_date}',
            '--pretty=format:%aN,%aE',
            '--no-merges'
        ], stderr=subprocess.STDOUT, text=True)
    except subprocess.CalledProcessError as e:
        raise f"Error executing git log: {e}"

    contributors = {}
    for name in log_output.strip().split('\n'):
        contributors[name] = contributors.get(name, 0) + 1

    return sorted(contributors.items(), key=lambda item: item[1], reverse=True)

def get_contributors_quarterly(quarters=4):
    """
    Returns all contributors to the Git repository in the current directory within a number of quarters.
    """
    result = {}
    today = datetime.date.today()
    today_quarter = (today.month - 1) // 3 + 1
    today_quarter_start_month = (today_quarter - 1) * 3 + 1
    today_first_quarter_day = today.replace(month=today_quarter_start_month, day=1)
    
    for i in range(quarters):
        quarter_start = today_first_quarter_day + datetime.timedelta(days=90 * -(i+1))
        quarter_end = today_first_quarter_day+ datetime.timedelta(days=90 * -i)

        quarter_str = f"{quarter_start.year}-Q{quarter_start.month // 3 + 1}"
        contributors = get_contributors(quarter_start.strftime('%Y-%m-%d'), quarter_end.strftime('%Y-%m-%d'))

        result[quarter_str] = contributors

    return result

def export_to_csv(data, filename="analysis_results.csv"):
    """Exports the analysis results to a CSV file."""
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Quarter", "Contributor Name", "Contributor Email", "Contributor Email Domain", "Commits"])
        for quarter, contributors in sorted(data.items()):
            for contributor, commits in contributors:
                name, email = contributor.split(",")
                email_domain = email.split('@')[1]
                writer.writerow([quarter, name, email, email_domain, commits])

if __name__ == "__main__":
    quarterly_top_contributors = get_contributors_quarterly()
    print("Top 10 Contributors:")
    for quarter, contributors in sorted(quarterly_top_contributors.items()):
        print(f"\n{quarter}:")
        for contributor, commits in contributors[:10]:
            print(f"  - {contributor}: {commits} commits")
        print()

    # Export results to CSV
    export_to_csv(quarterly_top_contributors)
    print("\nAnalysis results exported to analysis_results.csv")
