import streamlit as st
from fetch_jira import fetch_issues, fetch_issues_by_version, fetch_version
from rag_engine import create_qa_chain

st.set_page_config(page_title="Jira AI Assistant", layout="wide")
st.title("Jira AI Assistant")

# Multi-select project keys
# projects = st.multiselect(
#     "Select Jira Projects",
#     options=["EVST", "SE4D", "RAIN", "BR"]
#     # default=["EVST"] 
# )

# Text input for Jira project keys
project_input = st.text_input(
    "Please type Jira project key(s) exactly as they appear in Jira (comma-separated if multiple)",
    placeholder="e.g., EVST, SE4D"
)

# Process input into a list of project keys
projects = [proj.strip() for proj in project_input.split(",") if proj.strip()]

project_versions = {}
for project in projects:
    try:
        versions = fetch_version(project)
        for v in versions:
            print("v", v)
            key= f"{project}-{v}"
        
            project_versions[key]= (project,v)
            print('\n')
            print("(project,v)", (project,v))
            if key in project_versions:
                print("\n project_version[key]:", project_versions[key])
            else:
                print(f"Key '{key}' not found")
            
    except Exception as e:
        st.error(f"Failed to fetch versions for {project}:{e}")

if project_versions:
    selected_version_label = st.selectbox("Select a Release Version", options=project_versions.keys())
    selected_version_project, selected_version = project_versions[selected_version_label]


    issues = fetch_issues_by_version(project_key=selected_version_project, version_name=selected_version)
    print("Total issues fetched:", len(issues))
    with st.expander(" Ask AI about these VERSION/RELEASE tickets"):
            prompt = st.text_area("Ask something like: 'Summarize bugs' or 'List unassigned tickets'")
            if st.button("Run AI"):
                with st.spinner("Gemini is thinking..."):
                    chain = create_qa_chain(issues)
                    response = chain.run(prompt)
                st.markdown("###  Gemini Response")
                st.success(response)
    
    # Pagination settings
    page_size = 5
    total_pages = (len(issues) + page_size - 1) // page_size

    if total_pages == 0:
        st.warning("No tickets found for this release version.")
    else:
        selected_page = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)

        # Slice issues for current page
        start = (selected_page - 1) * page_size
        end = start + page_size
        paged_issues = issues[start:end]

        st.markdown(f"### Tickets for {selected_version_label} (Page {selected_page}/{total_pages})")

        for issue in paged_issues:
            st.markdown(f"- {issue}")
else:
    st.info("Please select at least one project to continue.")    
            
st.markdown("---")
if projects:
    st.markdown(f"## Ask AI about All Tickets in Projects {', '.join(projects)}")
    max_count = st.slider("How many recent tickets to include?", 10, 300, 50)
    general_prompt = st.text_area("Ask something like: 'List all open bugs across projects'")
    if st.button("Run Project-wide AI Query"):
        with st.spinner("Fetching tickets and thinking..."):
            all_issues = fetch_issues(projects, max_results=max_count)
            if not all_issues:
                st.warning("No tickets found for selected projects.")
            else:
                chain = create_qa_chain(all_issues)
                response = chain.run(general_prompt)
                st.markdown("### Gemini Response")
                st.success(response)            

