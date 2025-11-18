---
description: Checkout a GitLab merge request branch locally
---

Fetch and checkout a merge request's source branch locally for testing.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine the MR IID:
   - If user provides mr_iid, use that
   - Otherwise, ask user for MR number
   - Alternatively, use `mcp__gitlab__list_merge_requests` to show open MRs
4. Fetch MR details using GitLab MCP:
   ```
   Use mcp__gitlab__get_merge_request with:
   - project_id: The numeric project ID
   - mr_iid: The MR internal ID number
   ```
5. Extract the source branch name from MR details
6. Fetch and checkout the branch:
   ```bash
   # Fetch the branch from remote
   git fetch origin <source-branch>

   # Checkout the branch (create local tracking branch)
   git checkout -b <source-branch> origin/<source-branch>

   # Or if branch already exists locally, switch and pull
   git checkout <source-branch>
   git pull origin <source-branch>
   ```
7. Display confirmation:
   - Branch name checked out
   - MR title and description
   - Link to MR on GitLab
8. Optionally show recent commits on this branch:
   ```bash
   git log --oneline -5
   ```

Variables:
- mr_iid: The MR internal ID number (required)
- show_commits: Show recent commits (default: yes, options: yes, no)

Example usage:
- `/gitlab-checkout-mr mr_iid=64` - Checkout MR !64's source branch
- `/gitlab-checkout-mr mr_iid=64 show_commits=no` - Checkout without showing commits
- `/gitlab-checkout-mr` - Prompts for MR number

Note: This command uses the GitLab MCP server to get MR details, then uses git commands to checkout the branch locally. Useful for testing MRs locally.
