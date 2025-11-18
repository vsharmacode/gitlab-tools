---
description: List branches in the GitLab project
---

List and display branches in the current GitLab project with useful information.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine filtering options:
   - limit: number of results to show (default: 20)
4. List branches using GitLab MCP:
   ```
   Use mcp__gitlab__list_branches with:
   - project_id: The numeric project ID
   - limit: Maximum number of results to return
   ```
5. Display branches in a readable format showing:
   - Branch name
   - Protected status (if protected)
   - Default branch indicator
   - Last commit info (author, date, message)
6. Optionally group branches:
   - Default branch first
   - Protected branches next
   - Other branches last
7. Optionally show merged status:
   - Use git commands to check if branch is merged to default branch
   ```bash
   git branch -r --merged origin/<default-branch>
   ```

Variables:
- limit: Maximum results (default: 20)
- show_merged: Show merged status (default: no, options: yes, no)
- sort: Sort order (default: updated, options: name, updated)

Example usage:
- `/gitlab-list-branches` - List recent branches in current project
- `/gitlab-list-branches limit=50` - Show up to 50 branches
- `/gitlab-list-branches show_merged=yes` - Show branches with merged status
- `/gitlab-list-branches sort=name` - Sort branches alphabetically

Note: This command uses the GitLab MCP server to interact with GitLab. Branches are sorted by most recently updated by default.
