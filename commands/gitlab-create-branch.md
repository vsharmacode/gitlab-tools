---
description: Create a new branch in GitLab
---

Create a new branch in the GitLab repository and optionally check it out locally.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine the branch name:
   - If user provides branch_name, use that
   - Otherwise, prompt user for branch name
   - Validate branch name format (no spaces, special chars)
4. Determine the ref (source):
   - If user provides ref, use that
   - Otherwise, default to 'main' or 'master'
   - Can be a branch name, tag, or commit SHA
5. Create branch in GitLab using MCP:
   ```
   Use mcp__gitlab__create_branch with:
   - project_id: The numeric project ID
   - branch_name: Name for the new branch
   - ref: Reference to create from (branch/tag/commit SHA)
   ```
6. Display success message with branch details
7. Ask user if they want to checkout locally:
   - If yes, run:
     ```bash
     git fetch origin
     git checkout -b <branch_name> origin/<branch_name>
     ```
   - If no, just confirm branch created remotely

Variables:
- branch_name: Name for the new branch (required)
- ref: Source branch/tag/commit (default: main)
- checkout: Whether to checkout locally (default: ask, options: yes, no, ask)

Example usage:
- `/gitlab-create-branch branch_name=feature/new-api` - Create branch from main
- `/gitlab-create-branch branch_name=hotfix/bug-123 ref=develop` - Create from develop
- `/gitlab-create-branch branch_name=release/v2.0 ref=v1.9.0` - Create from tag
- `/gitlab-create-branch branch_name=experiment checkout=yes` - Create and checkout
- `/gitlab-create-branch` - Prompts for branch name

Note: This command uses the GitLab MCP server to create the branch remotely. You can optionally check it out locally after creation.
