---
description: Create a new GitLab merge request
---

Create a new merge request in GitLab from the current or specified branch.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine the source branch:
   - If user provides source_branch, use that
   - Otherwise, use current branch: `git branch --show-current`
   - Ensure branch is pushed to remote
4. Determine the target branch:
   - If user provides target_branch, use that
   - Otherwise, prompt for target or default to 'main' or 'master'
5. Generate or get MR title:
   - If user provides title, use that
   - Otherwise, generate from recent commits: `git log origin/<target-branch>..HEAD --oneline --format=%s`
   - Or prompt user for title
6. Generate or get MR description:
   - If user provides description, use that
   - Otherwise, generate from commit messages or prompt user
7. Determine additional options:
   - draft: Whether to create as draft (default: false)
   - labels: Comma-separated list of labels
   - assignee_ids: User IDs to assign (optional)
8. Create the MR using GitLab MCP:
   ```
   Use mcp__gitlab__create_merge_request with:
   - project_id: The numeric project ID
   - source_branch: The source branch name
   - target_branch: The target branch name
   - title: The MR title
   - description: The MR description (optional)
   - labels: Array of label names (optional)
   - assignee_ids: Array of user IDs (optional)
   ```
9. Display the created MR details:
   - MR IID (e.g., !123)
   - Title
   - Link to view/edit on GitLab
10. Optionally remind user to push branch if not already pushed

Variables:
- source_branch: Source branch (default: current branch)
- target_branch: Target branch (default: prompt or 'main')
- title: MR title (default: generate from commits)
- description: MR description (optional)
- draft: Create as draft (default: false, options: true, false)
- labels: Comma-separated labels (optional)

Example usage:
- `/gitlab-create-mr` - Create MR from current branch, prompt for details
- `/gitlab-create-mr target_branch=develop` - Create MR targeting develop
- `/gitlab-create-mr title="Add new feature" draft=true` - Create draft MR
- `/gitlab-create-mr source_branch=feature-x target_branch=main title="Feature X" description="This adds feature X"` - Full specification
- `/gitlab-create-mr labels="bug,urgent"` - Create MR with labels

Note: This command uses the GitLab MCP server. Make sure your branch is pushed to remote before creating the MR.
