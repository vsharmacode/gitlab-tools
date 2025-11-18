"""GitLab MCP Server - Main server implementation."""

import json
import logging
from typing import Any, Optional
from mcp.server import Server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)
from pydantic import AnyUrl

from .gitlab_client import get_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize MCP server
app = Server("gitlab-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available GitLab tools."""
    return [
        # Info tools
        Tool(
            name="gitlab_info",
            description="Get information about the GitLab connection and current user",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        # Group tools
        Tool(
            name="get_group",
            description="Get details of a specific GitLab group by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "group_id": {
                        "type": "integer",
                        "description": "The group ID",
                    },
                },
                "required": ["group_id"],
            },
        ),
        Tool(
            name="list_subgroups",
            description="List subgroups under a GitLab group",
            inputSchema={
                "type": "object",
                "properties": {
                    "group_id": {
                        "type": "integer",
                        "description": "The group ID",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of subgroups to return",
                        "default": 20,
                    },
                },
                "required": ["group_id"],
            },
        ),
        Tool(
            name="list_group_projects",
            description="List projects under a GitLab group",
            inputSchema={
                "type": "object",
                "properties": {
                    "group_id": {
                        "type": "integer",
                        "description": "The group ID",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of projects to return",
                        "default": 20,
                    },
                },
                "required": ["group_id"],
            },
        ),
        # Project tools
        Tool(
            name="get_project",
            description="Get details of a specific GitLab project by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                },
                "required": ["project_id"],
            },
        ),
        Tool(
            name="list_projects",
            description="List GitLab projects accessible to the user",
            inputSchema={
                "type": "object",
                "properties": {
                    "owned": {
                        "type": "boolean",
                        "description": "Only show owned projects",
                        "default": False,
                    },
                    "starred": {
                        "type": "boolean",
                        "description": "Only show starred projects",
                        "default": False,
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of projects to return",
                        "default": 20,
                    },
                },
            },
        ),
        # Merge Request tools
        Tool(
            name="get_merge_request",
            description="Get a specific GitLab merge request by project ID and MR IID",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "mr_iid": {
                        "type": "integer",
                        "description": "The merge request IID (not ID)",
                    },
                },
                "required": ["project_id", "mr_iid"],
            },
        ),
        Tool(
            name="list_merge_requests",
            description="List merge requests for a project or all MRs assigned to the user",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": ["integer", "null"],
                        "description": "The project ID (omit to list all user MRs)",
                    },
                    "state": {
                        "type": "string",
                        "description": "MR state: opened, closed, merged, or all",
                        "default": "opened",
                    },
                    "scope": {
                        "type": "string",
                        "description": "Scope: created_by_me, assigned_to_me, or all",
                        "default": "all",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of MRs to return",
                        "default": 20,
                    },
                },
            },
        ),
        Tool(
            name="create_merge_request",
            description="Create a new merge request in a GitLab project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "source_branch": {
                        "type": "string",
                        "description": "Source branch name",
                    },
                    "target_branch": {
                        "type": "string",
                        "description": "Target branch name",
                    },
                    "title": {
                        "type": "string",
                        "description": "Merge request title",
                    },
                    "description": {
                        "type": "string",
                        "description": "Merge request description (supports Markdown)",
                    },
                    "assignee_ids": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "User IDs to assign to the MR",
                    },
                    "labels": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Labels to add to the MR",
                    },
                },
                "required": ["project_id", "source_branch", "target_branch", "title"],
            },
        ),
        Tool(
            name="update_merge_request",
            description="Update an existing GitLab merge request",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "mr_iid": {
                        "type": "integer",
                        "description": "The merge request IID (not ID)",
                    },
                    "title": {
                        "type": "string",
                        "description": "New MR title",
                    },
                    "description": {
                        "type": "string",
                        "description": "New MR description",
                    },
                    "state_event": {
                        "type": "string",
                        "description": "State event: close or reopen",
                    },
                    "labels": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "New labels (replaces existing)",
                    },
                },
                "required": ["project_id", "mr_iid"],
            },
        ),
        Tool(
            name="merge_merge_request",
            description="Merge a merge request",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "mr_iid": {
                        "type": "integer",
                        "description": "The merge request IID (not ID)",
                    },
                    "merge_commit_message": {
                        "type": "string",
                        "description": "Custom merge commit message",
                    },
                },
                "required": ["project_id", "mr_iid"],
            },
        ),
        Tool(
            name="add_mr_comment",
            description="Add a general comment to a GitLab merge request",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "mr_iid": {
                        "type": "integer",
                        "description": "The merge request IID (not ID)",
                    },
                    "body": {
                        "type": "string",
                        "description": "Comment body (supports Markdown)",
                    },
                },
                "required": ["project_id", "mr_iid", "body"],
            },
        ),
        Tool(
            name="add_mr_file_comment",
            description="Add a comment to a specific file and line in a merge request",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "mr_iid": {
                        "type": "integer",
                        "description": "The merge request IID (not ID)",
                    },
                    "body": {
                        "type": "string",
                        "description": "Comment body (supports Markdown)",
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file in the repository",
                    },
                    "line_number": {
                        "type": "integer",
                        "description": "Line number to comment on",
                    },
                    "line_type": {
                        "type": "string",
                        "description": "Type of line: 'new' (default) or 'old'",
                        "default": "new",
                    },
                },
                "required": ["project_id", "mr_iid", "body", "file_path", "line_number"],
            },
        ),
        # Repository tools
        Tool(
            name="list_branches",
            description="List branches in a project repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of branches to return",
                        "default": 20,
                    },
                },
                "required": ["project_id"],
            },
        ),
        Tool(
            name="create_branch",
            description="Create a new branch from a reference (branch, tag, or commit)",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "branch_name": {
                        "type": "string",
                        "description": "Name for the new branch",
                    },
                    "ref": {
                        "type": "string",
                        "description": "Reference to create from (branch name, tag, or commit SHA)",
                    },
                },
                "required": ["project_id", "branch_name", "ref"],
            },
        ),
        Tool(
            name="delete_branch",
            description="Delete a branch from the repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "branch_name": {
                        "type": "string",
                        "description": "Name of the branch to delete",
                    },
                },
                "required": ["project_id", "branch_name"],
            },
        ),
        Tool(
            name="get_file_content",
            description="Get the content of a file from a project repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file in the repository",
                    },
                    "ref": {
                        "type": "string",
                        "description": "Branch, tag, or commit SHA",
                        "default": "main",
                    },
                },
                "required": ["project_id", "file_path"],
            },
        ),
        Tool(
            name="create_file",
            description="Create a new file in the repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Path where the file should be created",
                    },
                    "content": {
                        "type": "string",
                        "description": "File content",
                    },
                    "branch": {
                        "type": "string",
                        "description": "Branch name",
                    },
                    "commit_message": {
                        "type": "string",
                        "description": "Commit message",
                    },
                    "encoding": {
                        "type": "string",
                        "description": "File encoding: text or base64",
                        "default": "text",
                    },
                },
                "required": ["project_id", "file_path", "content", "branch", "commit_message"],
            },
        ),
        Tool(
            name="update_file",
            description="Update an existing file in the repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to update",
                    },
                    "content": {
                        "type": "string",
                        "description": "New file content",
                    },
                    "branch": {
                        "type": "string",
                        "description": "Branch name",
                    },
                    "commit_message": {
                        "type": "string",
                        "description": "Commit message",
                    },
                    "encoding": {
                        "type": "string",
                        "description": "File encoding: text or base64",
                        "default": "text",
                    },
                },
                "required": ["project_id", "file_path", "content", "branch", "commit_message"],
            },
        ),
        Tool(
            name="delete_file",
            description="Delete a file from the repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to delete",
                    },
                    "branch": {
                        "type": "string",
                        "description": "Branch name",
                    },
                    "commit_message": {
                        "type": "string",
                        "description": "Commit message",
                    },
                },
                "required": ["project_id", "file_path", "branch", "commit_message"],
            },
        ),
        Tool(
            name="create_commit",
            description="Create a commit with multiple file operations (create, update, delete, move)",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "The project ID",
                    },
                    "branch": {
                        "type": "string",
                        "description": "Branch name",
                    },
                    "commit_message": {
                        "type": "string",
                        "description": "Commit message",
                    },
                    "actions": {
                        "type": "array",
                        "description": "List of file actions",
                        "items": {
                            "type": "object",
                            "properties": {
                                "action": {
                                    "type": "string",
                                    "description": "Action type: create, update, delete, or move",
                                },
                                "file_path": {
                                    "type": "string",
                                    "description": "File path",
                                },
                                "content": {
                                    "type": "string",
                                    "description": "File content (for create/update)",
                                },
                                "encoding": {
                                    "type": "string",
                                    "description": "Encoding: text or base64",
                                },
                                "previous_path": {
                                    "type": "string",
                                    "description": "Previous path (for move action)",
                                },
                            },
                            "required": ["action", "file_path"],
                        },
                    },
                },
                "required": ["project_id", "branch", "commit_message", "actions"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    try:
        client = get_client()

        # Info tools
        if name == "gitlab_info":
            user = client.get_current_user()
            return [
                TextContent(
                    type="text",
                    text=f"Connected to GitLab as {user['name']} (@{user['username']})\n"
                    f"Email: {user.get('email', 'N/A')}\n"
                    f"User ID: {user['id']}\n"
                    f"Profile: {user['web_url']}",
                )
            ]

        # Group tools
        elif name == "get_group":
            group = client.get_group(arguments["group_id"])
            return [TextContent(type="text", text=json.dumps(group, indent=2))]

        elif name == "list_subgroups":
            subgroups = client.list_subgroups(
                group_id=arguments["group_id"],
                limit=arguments.get("limit", 20),
            )
            return [TextContent(type="text", text=json.dumps(subgroups, indent=2))]

        elif name == "list_group_projects":
            projects = client.list_group_projects(
                group_id=arguments["group_id"],
                limit=arguments.get("limit", 20),
            )
            return [TextContent(type="text", text=json.dumps(projects, indent=2))]

        # Project tools
        elif name == "get_project":
            project = client.get_project(arguments["project_id"])
            return [
                TextContent(
                    type="text",
                    text=json.dumps(
                        {
                            "id": project.id,
                            "name": project.name,
                            "path": project.path,
                            "path_with_namespace": project.path_with_namespace,
                            "description": getattr(project, "description", None),
                            "web_url": project.web_url,
                            "default_branch": getattr(project, "default_branch", None),
                            "visibility": getattr(project, "visibility", None),
                            "created_at": getattr(project, "created_at", None),
                        },
                        indent=2,
                    ),
                )
            ]

        elif name == "list_projects":
            projects = client.list_projects(
                owned=arguments.get("owned", False),
                starred=arguments.get("starred", False),
                limit=arguments.get("limit", 20),
            )
            return [TextContent(type="text", text=json.dumps(projects, indent=2))]

        # Merge Request tools
        elif name == "get_merge_request":
            mr = client.get_merge_request(arguments["project_id"], arguments["mr_iid"])
            return [TextContent(type="text", text=json.dumps(mr, indent=2))]

        elif name == "list_merge_requests":
            mrs = client.list_merge_requests(
                project_id=arguments.get("project_id"),
                state=arguments.get("state", "opened"),
                scope=arguments.get("scope", "all"),
                limit=arguments.get("limit", 20),
            )
            return [TextContent(type="text", text=json.dumps(mrs, indent=2))]

        elif name == "create_merge_request":
            mr = client.create_merge_request(
                project_id=arguments["project_id"],
                source_branch=arguments["source_branch"],
                target_branch=arguments["target_branch"],
                title=arguments["title"],
                description=arguments.get("description"),
                assignee_ids=arguments.get("assignee_ids"),
                labels=arguments.get("labels"),
            )
            return [
                TextContent(
                    type="text",
                    text=f"Merge request created successfully!\n{json.dumps(mr, indent=2)}",
                )
            ]

        elif name == "update_merge_request":
            mr = client.update_merge_request(
                project_id=arguments["project_id"],
                mr_iid=arguments["mr_iid"],
                title=arguments.get("title"),
                description=arguments.get("description"),
                state_event=arguments.get("state_event"),
                labels=arguments.get("labels"),
            )
            return [
                TextContent(
                    type="text",
                    text=f"Merge request updated successfully!\n{json.dumps(mr, indent=2)}",
                )
            ]

        elif name == "merge_merge_request":
            mr = client.merge_merge_request(
                arguments["project_id"],
                arguments["mr_iid"],
                arguments.get("merge_commit_message"),
            )
            return [
                TextContent(
                    type="text",
                    text=f"Merge request merged successfully!\n{json.dumps(mr, indent=2)}",
                )
            ]

        elif name == "add_mr_comment":
            comment = client.add_mr_note(
                arguments["project_id"], arguments["mr_iid"], arguments["body"]
            )
            return [
                TextContent(
                    type="text",
                    text=f"Comment added successfully!\n{json.dumps(comment, indent=2)}",
                )
            ]

        elif name == "add_mr_file_comment":
            discussion = client.add_mr_discussion(
                project_id=arguments["project_id"],
                mr_iid=arguments["mr_iid"],
                body=arguments["body"],
                file_path=arguments["file_path"],
                line_number=arguments["line_number"],
                line_type=arguments.get("line_type", "new"),
            )
            return [
                TextContent(
                    type="text",
                    text=f"File comment added successfully!\n{json.dumps(discussion, indent=2)}",
                )
            ]

        # Repository tools
        elif name == "list_branches":
            branches = client.list_branches(
                project_id=arguments["project_id"], limit=arguments.get("limit", 20)
            )
            return [TextContent(type="text", text=json.dumps(branches, indent=2))]

        elif name == "create_branch":
            branch = client.create_branch(
                project_id=arguments["project_id"],
                branch_name=arguments["branch_name"],
                ref=arguments["ref"],
            )
            return [
                TextContent(
                    type="text",
                    text=f"Branch created successfully!\n{json.dumps(branch, indent=2)}",
                )
            ]

        elif name == "delete_branch":
            result = client.delete_branch(
                project_id=arguments["project_id"],
                branch_name=arguments["branch_name"],
            )
            return [TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "get_file_content":
            file_data = client.get_file_content(
                project_id=arguments["project_id"],
                file_path=arguments["file_path"],
                ref=arguments.get("ref", "main"),
            )
            return [TextContent(type="text", text=json.dumps(file_data, indent=2))]

        elif name == "create_file":
            result = client.create_file(
                project_id=arguments["project_id"],
                file_path=arguments["file_path"],
                content=arguments["content"],
                branch=arguments["branch"],
                commit_message=arguments["commit_message"],
                encoding=arguments.get("encoding", "text"),
            )
            return [
                TextContent(
                    type="text",
                    text=f"File created successfully!\n{json.dumps(result, indent=2)}",
                )
            ]

        elif name == "update_file":
            result = client.update_file(
                project_id=arguments["project_id"],
                file_path=arguments["file_path"],
                content=arguments["content"],
                branch=arguments["branch"],
                commit_message=arguments["commit_message"],
                encoding=arguments.get("encoding", "text"),
            )
            return [
                TextContent(
                    type="text",
                    text=f"File updated successfully!\n{json.dumps(result, indent=2)}",
                )
            ]

        elif name == "delete_file":
            result = client.delete_file(
                project_id=arguments["project_id"],
                file_path=arguments["file_path"],
                branch=arguments["branch"],
                commit_message=arguments["commit_message"],
            )
            return [TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "create_commit":
            commit = client.create_commit(
                project_id=arguments["project_id"],
                branch=arguments["branch"],
                commit_message=arguments["commit_message"],
                actions=arguments["actions"],
            )
            return [
                TextContent(
                    type="text",
                    text=f"Commit created successfully!\n{json.dumps(commit, indent=2)}",
                )
            ]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except Exception as e:
        logger.error(f"Error executing tool {name}: {e}", exc_info=True)
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def main():
    """Main entry point for the server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())
