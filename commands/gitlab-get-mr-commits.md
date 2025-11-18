---
description: Get commits from a GitLab Merge Request
---

Retrieve and display the list of commits for a specific GitLab Merge Request using GitLab MCP.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL (e.g., from `git@gitlab.com:group/project.git` extract `group/project`)
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine the MR IID (Internal ID):
   - If user provides an MR number, use that
   - If no MR number is provided, ask the user for it
   - Alternatively, use `mcp__gitlab__list_merge_requests` with the project_id to show open MRs
4. Fetch the MR details using GitLab MCP:
   ```
   Use mcp__gitlab__get_merge_request with:
   - project_id: The numeric project ID
   - mr_iid: The MR internal ID number
   ```
5. Get commits using git commands:
   ```bash
   # Fetch the branches
   git fetch origin <source-branch> <target-branch>

   # Get commits in the MR
   git log origin/<target-branch>..origin/<source-branch> --oneline --format="%h - %s (%an, %ar)"
   ```
6. Display the commits in a readable format showing:
   - Commit SHA (short version)
   - Commit message (first line)
   - Author name
   - Commit date
7. Optionally provide a link to view the MR on GitLab

Variables:
- mr_iid: The MR internal ID number (required)

Example usage:
- `/gitlab-get-mr-commits mr_iid=64` - Get commits for MR !64
- `/gitlab-get-mr-commits` - Prompts for MR number

Note: This command uses the GitLab MCP server to interact with GitLab. The project_id can be obtained from the MR details or by listing projects.
