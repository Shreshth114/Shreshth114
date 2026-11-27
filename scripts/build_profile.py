"""Refresh public profile statistics and render the GitHub README artwork."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
from design import render

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
DATA = ROOT / 'data'


def get_json(url, payload=None):
    command = ['curl', '--http1.1', '--fail', '--silent', '--show-error', '--max-time', '25',
               '--retry', '1', '-A', 'Mozilla/5.0', '-H', 'Content-Type: application/json',
               '-H', 'Referer: https://leetcode.com/', url]
    if payload:
        command += ['--data-binary', '@-']
    result = subprocess.run(command, input=json.dumps(payload) if payload else None,
                            text=True, capture_output=True, check=True, timeout=60)
    return json.loads(result.stdout)


def refresh_github():
    query = '''query { search(query: "type:pr author:Shreshth114 is:public", type: ISSUE) { issueCount }
      user(login: "Shreshth114") {
      repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
        totalCount pageInfo { hasNextPage } nodes { stargazerCount } }
      contributionsCollection { totalRepositoriesWithContributedCommits totalCommitContributions contributionCalendar { totalContributions weeks {
        contributionDays { date contributionCount contributionLevel } } } } } }'''
    result = subprocess.run(['gh', 'api', 'graphql', '-f', 'query='+query], check=True,
                            capture_output=True, text=True, timeout=45,
                            env={**os.environ, 'GODEBUG': 'http2client=0'})
    response = json.loads(result.stdout)
    if response.get('errors'):
        raise ValueError('GitHub GraphQL returned errors')
    u = response['data']['user']
    repos = u['repositories']
    if repos['pageInfo']['hasNextPage']:
        raise ValueError('Repository pagination required before calculating stars')
    return {'updated': dt.datetime.now(dt.timezone.utc).isoformat(),
            'repositories': repos['totalCount'],
            'contributed_repositories': u['contributionsCollection']['totalRepositoriesWithContributedCommits'],
            'commits_last_year': u['contributionsCollection']['totalCommitContributions'],
            'public_pull_requests': response['data']['search']['issueCount'],
            'stars': sum(r['stargazerCount'] for r in repos['nodes']),
            'calendar': u['contributionsCollection']['contributionCalendar']}


def refresh_leetcode():
    query = '''query { allQuestionsCount { difficulty count }
      matchedUser(username: "7SjePAVcHI") { username profile { ranking }
      submitStatsGlobal { acSubmissionNum { difficulty count } } } }'''
    response = get_json('https://leetcode.com/graphql/', {'query': query})
    if response.get('errors') or not response.get('data', {}).get('matchedUser'):
        raise ValueError('LeetCode profile not returned')
    u = response['data']['matchedUser']
    counts = {row['difficulty']: row['count'] for row in u['submitStatsGlobal']['acSubmissionNum']}
    if set(counts) != {'All', 'Easy', 'Medium', 'Hard'} or any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError('Invalid LeetCode counts')
    if counts['All'] != counts['Easy'] + counts['Medium'] + counts['Hard']:
        raise ValueError('LeetCode breakdown does not match total')
    available = {row['difficulty']: row['count'] for row in response['data']['allQuestionsCount']}
    if set(available) != set(counts) or any(type(v) is not int or v < counts[k] for k,v in available.items()):
        raise ValueError('Invalid available problem counts')
    return {'updated': dt.datetime.now(dt.timezone.utc).isoformat(), 'counts': counts,
            'available': available, 'ranking': u['profile']['ranking']}


def sync(name, fetcher, offline):
    path = DATA / (name + '.json')
    old = json.loads(path.read_text()) if path.exists() else None
    if offline:
        return old
    try:
        value = fetcher()
        path.write_text(json.dumps(value, indent=2) + '\n')
        print(f'{name}: refreshed')
        return value
    except Exception as exc:
        print(f'::warning::{name}: {type(exc).__name__}; preserving last successful snapshot')
        return old


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    ASSETS.mkdir(exist_ok=True, parents=True)
    DATA.mkdir(exist_ok=True, parents=True)
    github = sync('github', refresh_github, args.offline)
    leetcode = sync('leetcode', refresh_leetcode, args.offline)
    render(ASSETS, github, leetcode)
    if not args.offline and (github is None or leetcode is None):
        raise SystemExit('First sync incomplete; retry after the source is available.')


if __name__ == '__main__':
    main()
