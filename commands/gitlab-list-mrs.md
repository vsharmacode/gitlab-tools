---
description: List merge requests in the current GitLab project
---

List and display merge requests in the current GitLab project with filtering options.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL (e.g., from `git@gitlab.com:group/project.git` extract `group/project`)
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine filtering options:
   - state: opened (default), closed, merged, or all
   - scope: all (default), created_by_me, or assigned_to_me
   - limit: number of results to show (default: 20)
4. List merge requests using GitLab MCP:
   ```
   Use mcp__gitlab__list_merge_requests with:
   - project_id: The numeric project ID
   - state: The state filter (opened/closed/merged/all)
   - scope: The scope filter (all/created_by_me/assigned_to_me)
   - limit: Maximum number of results to return
   ```
5. Display MRs in a readable format showing:
   - MR IID (e.g., !64)
   - Title
   - Author
   - State
   - Updated date
   - Link to view on GitLab
6. Group by state if showing "all" states

Variables:
- state: Filter by state (default: opened, options: opened, closed, merged, all)
- scope: Filter by scope (default: all, options: all, created_by_me, assigned_to_me)
- limit: Maximum results (default: 20)

Example usage:
- `/gitlab-list-mrs` - List open MRs in current project
- `/gitlab-list-mrs state=all` - List all MRs regardless of state
- `/gitlab-list-mrs scope=assigned_to_me` - List MRs assigned to me
- `/gitlab-list-mrs state=merged limit=10` - Show last 10 merged MRs
- `/gitlab-list-mrs scope=created_by_me state=opened` - Show my open MRs

Note: This command uses the GitLab MCP server to interact with GitLab. If not in a git repository, you can still use this by specifying a project_id directly.
