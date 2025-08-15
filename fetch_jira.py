import requests
from requests.auth import HTTPBasicAuth
import os
from dotenv import load_dotenv
import certifi

# Load environment variables from .env file
load_dotenv()

# Get values from environment variables
JIRA_URL = os.getenv("JIRA_URL")
EMAIL = os.getenv("EMAIL")
API_TOKEN = os.getenv("API_TOKEN")


def fetch_issues(project_keys, max_results=500):
    url = f"{JIRA_URL}/rest/api/3/search"
    headers = {"Accept": "application/json"}

    project_str = ",".join(project_keys)
    jql = f"project in ({project_str}) ORDER BY created DESC"
    params = {"jql": jql, "maxResults": max_results}
    auth = HTTPBasicAuth(EMAIL, API_TOKEN)

    response = requests.get(url, headers=headers, auth=auth, params=params)
    # print("Response is: ", response)
    data = response.json()
    print("\n")
    # print("DATA IS :::::" , data)
    issues = []

    for issue in data.get("issues", []):
        fields = issue["fields"]
        summary = fields.get("summary", "")
        description = extract_description_text(fields.get("description"))
        
        assignee_obj = fields.get("assignee")
        print(" fields.getassignee" , fields.get("assignee"))
        assignee = assignee_obj["displayName"] if assignee_obj else "Unassigned"
        
        reporter_obj = fields.get("reporter")
        reporter = reporter_obj["displayName"] if reporter_obj else "Unknown"
        
        status = fields.get("status", {}).get("name", "")
        priority = fields.get("priority", {}).get("name", "")
        issuetype = fields.get("issuetype", {}).get("name", "")
        created = fields.get("created", "")
        updated = fields.get("updated", "")
        labels = fields.get("labels", [])
    
        content = f"""
        Ticket: {issue['key']}
        Type: {issuetype}
        Status: {status}
        Priority: {priority}
        Assignee: {assignee}
        Reporter: {reporter}
        Created: {created}
        Updated: {updated}
        Labels: {', '.join(labels)}
        
        Summary:
        {summary}
        
        Description:
        {description}
        """

        issues.append(content.strip())
        

    return issues

def fetch_issues_by_version(project_key, version_name):
    url = f"{JIRA_URL}/rest/api/3/search"
    headers = {"Accept": "application/json"}
    auth = HTTPBasicAuth(EMAIL, API_TOKEN)

    start_at = 0
    max_results = 1000
    all_issues = []

    # Base JQL
    jql = f'project = {project_key}'
    if version_name:
        jql += f' AND fixVersion = "{version_name}"'
    jql += ' ORDER BY created ASC'

    while True:
        params = {
            "jql": jql,
            "startAt": start_at,
            "maxResults": max_results
        }

        response = requests.get(url, headers=headers, auth=auth, params=params)
        data = response.json()

        issues = data.get("issues", [])
        if not issues:
            break  # No more data

        for issue in issues:
            fields = issue["fields"]
            key = issue["key"]
            summary = fields.get("summary", "")
            description = extract_description_text(fields.get("description"))
            assignee_obj = fields.get("assignee")
            assignee = assignee_obj["displayName"] if assignee_obj else "Unassigned"
            reporter_obj = fields.get("reporter")
            reporter = reporter_obj["displayName"] if reporter_obj else "Unknown"
            status = fields.get("status", {}).get("name", "")
            priority = fields.get("priority", {}).get("name", "")
            issuetype = fields.get("issuetype", {}).get("name", "")
            created = fields.get("created", "")
            updated = fields.get("updated", "")
            labels = fields.get("labels", [])

            issue_text = f"""
            Ticket: {key}
            Type: {issuetype}
            Status: {status}
            Priority: {priority}
            Assignee: {assignee}
            Reporter: {reporter}
            Created: {created}
            Updated: {updated}
            Labels: {', '.join(labels)}

            Summary:
            {summary}

            Description:
            {description or 'No description'}
            """
            all_issues.append(issue_text.strip())

        start_at += max_results  # Move to next page
        print("Fetched issues sample:", issues[0])
        print("Type of each issue:", type(issues[0]))
    return all_issues



# Helper function to extract plain text from rich Jira descriptions
def extract_description_text(description_field):
    if not description_field or "content" not in description_field:
        return "No description available."

    text = ""
    for block in description_field["content"]:
        for p in block.get("content", []):
            if p.get("type") == "text":
                text += p.get("text", "") + "\n"
    return text.strip()

def fetch_version(project_key):
    url = f"{JIRA_URL}/rest/api/3/project/{project_key}/versions"
    print("URL IS:", url , "\n")
    headers = {"Accept":"application/json"}
    auth = HTTPBasicAuth(EMAIL, API_TOKEN)
    
    response = requests.get(url, headers= headers, auth=auth)
    versions = response.json()
    print('versions:', versions)
    
    return [v["name"] for v in versions if not v.get("archived")]


    