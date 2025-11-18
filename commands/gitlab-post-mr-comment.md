---
description: Post a comment to a GitLab Merge Request
---

Add a comment to a specific GitLab Merge Request using GitLab MCP.

Instructions:
1. Check if in a git repository: `git remote -v`
2. Extract the GitLab project information:
   - Get the project path from remote URL (e.g., from `git@gitlab.com:group/project.git` extract `group/project`)
   - Use `mcp__gitlab__list_projects` if needed to find the project_id
3. Determine the MR IID (Internal ID):
   - If user provides an MR number, use that
   - If no MR number is provided, ask the user for it
   - Alternatively, use `mcp__gitlab__list_merge_requests` with the project_id to show open MRs
4. Determine the comment text:
   - If user provides comment text, use that
   - If no comment is provided, ask the user what they want to say
   - The comment can include GitLab markdown formatting
5. Post the comment using GitLab MCP:
   ```
   Use mcp__gitlab__add_mr_comment with:
   - project_id: The numeric project ID
   - mr_iid: The MR internal ID number
   - body: The comment text (supports Markdown)
   ```
6. Confirm the comment was posted successfully and provide a link to view it on GitLab

Variables:
- mr_iid: The MR internal ID number (required)
- comment: The comment text to post (required)

Example usage:
- `/gitlab-post-mr-comment mr_iid=64 comment="Looks good to me!"` - Post comment to MR !64
- `/gitlab-post-mr-comment mr_iid=64` - Prompts for comment text
- `/gitlab-post-mr-comment` - Prompts for both MR number and comment text

Note: Comments support GitLab Flavored Markdown (GFM) including mentions (@username), emojis, code blocks, etc. This command uses the GitLab MCP server to interact with GitLab.
