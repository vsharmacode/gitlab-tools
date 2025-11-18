"""GitLab API client wrapper."""

import gitlab
from typing import Optional, Dict, Any, List
from .config import config


class GitLabClient:
    """Wrapper around python-gitlab for easier API access."""

    def __init__(self):
        """Initialize GitLab client with configuration."""
        self.gl = gitlab.Gitlab(url=config.url, private_token=config.token)
        self.gl.auth()

    def get_current_user(self) -> Dict[str, Any]:
        """Get current authenticated user information."""
        user = self.gl.user
        return {
            "id": user.id,
            "username": user.username,
            "name": user.name,
            "email": getattr(user, "email", None),
            "state": user.state,
            "web_url": user.web_url,
        }

    # Group methods
    def get_group(self, group_id: int) -> Dict[str, Any]:
        """Get a group by ID."""
        group = self.gl.groups.get(group_id)
        return {
            "id": group.id,
            "name": group.name,
            "path": group.path,
            "full_path": group.full_path,
            "description": getattr(group, "description", None),
            "visibility": group.visibility,
            "web_url": group.web_url,
        }

    def list_subgroups(self, group_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """List subgroups under a group."""
        group = self.gl.groups.get(group_id)
        subgroups = group.subgroups.list(per_page=limit)
        return [
            {
                "id": sg.id,
                "name": sg.name,
                "path": sg.path,
                "full_path": sg.full_path,
                "description": getattr(sg, "description", None),
                "visibility": getattr(sg, "visibility", None),
                "web_url": sg.web_url,
            }
            for sg in subgroups
        ]

    def list_group_projects(self, group_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """List projects under a group."""
        group = self.gl.groups.get(group_id)
        projects = group.projects.list(per_page=limit)
        return [
            {
                "id": p.id,
                "name": p.name,
                "path": p.path,
                "path_with_namespace": p.path_with_namespace,
                "description": getattr(p, "description", None),
                "web_url": p.web_url,
                "default_branch": getattr(p, "default_branch", None),
            }
            for p in projects
        ]

    # Project methods
    def get_project(self, project_id: int) -> Any:
        """Get a project by ID."""
        return self.gl.projects.get(project_id)

    def list_projects(
        self, owned: bool = False, starred: bool = False, limit: int = 20
    ) -> List[Dict[str, Any]]:
        """List projects accessible to the user."""
        params = {"per_page": limit}
        if owned:
            params["owned"] = True
        if starred:
            params["starred"] = True

        projects = self.gl.projects.list(**params)
        return [
            {
                "id": p.id,
                "name": p.name,
                "path": p.path,
                "path_with_namespace": p.path_with_namespace,
                "description": getattr(p, "description", None),
                "web_url": p.web_url,
                "default_branch": getattr(p, "default_branch", None),
            }
            for p in projects
        ]

    # Merge Request methods
    def get_merge_request(self, project_id: int, mr_iid: int) -> Dict[str, Any]:
        """Get a specific merge request."""
        project = self.get_project(project_id)
        mr = project.mergerequests.get(mr_iid)
        return self._format_merge_request(mr)

    def list_merge_requests(
        self,
        project_id: Optional[int] = None,
        state: str = "opened",
        scope: str = "all",
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """List merge requests."""
        params = {"state": state, "scope": scope, "per_page": limit}

        if project_id:
            project = self.get_project(project_id)
            mrs = project.mergerequests.list(**params)
        else:
            mrs = self.gl.mergerequests.list(**params)

        return [self._format_merge_request(mr) for mr in mrs]

    def create_merge_request(
        self,
        project_id: int,
        source_branch: str,
        target_branch: str,
        title: str,
        description: Optional[str] = None,
        assignee_ids: Optional[List[int]] = None,
        labels: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Create a new merge request."""
        project = self.get_project(project_id)
        data = {
            "source_branch": source_branch,
            "target_branch": target_branch,
            "title": title,
        }
        if description:
            data["description"] = description
        if assignee_ids:
            data["assignee_ids"] = assignee_ids
        if labels:
            data["labels"] = ",".join(labels)

        mr = project.mergerequests.create(data)
        return self._format_merge_request(mr)

    def update_merge_request(
        self,
        project_id: int,
        mr_iid: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        state_event: Optional[str] = None,
        labels: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Update a merge request."""
        project = self.get_project(project_id)
        mr = project.mergerequests.get(mr_iid)

        if title:
            mr.title = title
        if description:
            mr.description = description
        if state_event:
            mr.state_event = state_event
        if labels is not None:
            mr.labels = labels

        mr.save()
        return self._format_merge_request(mr)

    def merge_merge_request(
        self, project_id: int, mr_iid: int, merge_commit_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """Merge a merge request."""
        project = self.get_project(project_id)
        mr = project.mergerequests.get(mr_iid)

        params = {}
        if merge_commit_message:
            params["merge_commit_message"] = merge_commit_message

        mr.merge(**params)
        return self._format_merge_request(mr)

    # Repository methods
    def list_branches(self, project_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """List branches in a repository."""
        project = self.get_project(project_id)
        branches = project.branches.list(per_page=limit)
        return [
            {
                "name": b.name,
                "commit": {
                    "id": b.commit["id"],
                    "message": b.commit["message"],
                    "created_at": b.commit.get("created_at"),
                },
                "protected": b.protected,
                "web_url": b.web_url if hasattr(b, "web_url") else None,
            }
            for b in branches
        ]

    def create_branch(
        self, project_id: int, branch_name: str, ref: str
    ) -> Dict[str, Any]:
        """Create a new branch from a reference (branch, tag, or commit SHA).

        Args:
            project_id: The project ID
            branch_name: Name for the new branch
            ref: Reference to create branch from (branch name, tag, or commit SHA)
        """
        project = self.get_project(project_id)
        branch = project.branches.create({"branch": branch_name, "ref": ref})
        return {
            "name": branch.name,
            "commit": {
                "id": branch.commit["id"],
                "message": branch.commit["message"],
                "created_at": branch.commit.get("created_at"),
            },
            "protected": branch.protected,
            "web_url": branch.web_url if hasattr(branch, "web_url") else None,
        }

    def delete_branch(self, project_id: int, branch_name: str) -> Dict[str, Any]:
        """Delete a branch.

        Args:
            project_id: The project ID
            branch_name: Name of the branch to delete
        """
        project = self.get_project(project_id)
        project.branches.delete(branch_name)
        return {"message": f"Branch '{branch_name}' deleted successfully"}

    def get_file_content(
        self, project_id: int, file_path: str, ref: str = "main"
    ) -> Dict[str, Any]:
        """Get content of a file from repository."""
        project = self.get_project(project_id)
        file = project.files.get(file_path=file_path, ref=ref)
        return {
            "file_path": file.file_path,
            "file_name": file.file_name,
            "size": file.size,
            "encoding": file.encoding,
            "content": file.decode() if hasattr(file, "decode") else file.content,
            "ref": ref,
            "commit_id": file.commit_id,
        }

    def create_file(
        self,
        project_id: int,
        file_path: str,
        content: str,
        branch: str,
        commit_message: str,
        encoding: str = "text",
    ) -> Dict[str, Any]:
        """Create a new file in the repository.

        Args:
            project_id: The project ID
            file_path: Path where the file should be created
            content: File content
            branch: Branch name where the file will be created
            commit_message: Commit message
            encoding: File encoding ('text' or 'base64')
        """
        project = self.get_project(project_id)
        data = {
            "file_path": file_path,
            "branch": branch,
            "content": content,
            "commit_message": commit_message,
            "encoding": encoding,
        }
        file = project.files.create(data)
        return {
            "file_path": file.file_path,
            "branch": branch,
            "commit_id": file.commit_id if hasattr(file, "commit_id") else None,
        }

    def update_file(
        self,
        project_id: int,
        file_path: str,
        content: str,
        branch: str,
        commit_message: str,
        encoding: str = "text",
    ) -> Dict[str, Any]:
        """Update an existing file in the repository.

        Args:
            project_id: The project ID
            file_path: Path to the file to update
            content: New file content
            branch: Branch name where the file will be updated
            commit_message: Commit message
            encoding: File encoding ('text' or 'base64')
        """
        project = self.get_project(project_id)
        file = project.files.get(file_path=file_path, ref=branch)
        file.content = content
        file.encoding = encoding
        file.save(branch=branch, commit_message=commit_message)
        return {
            "file_path": file.file_path,
            "branch": branch,
            "commit_id": file.commit_id if hasattr(file, "commit_id") else None,
        }

    def delete_file(
        self,
        project_id: int,
        file_path: str,
        branch: str,
        commit_message: str,
    ) -> Dict[str, Any]:
        """Delete a file from the repository.

        Args:
            project_id: The project ID
            file_path: Path to the file to delete
            branch: Branch name where the file will be deleted
            commit_message: Commit message
        """
        project = self.get_project(project_id)
        file = project.files.get(file_path=file_path, ref=branch)
        file.delete(branch=branch, commit_message=commit_message)
        return {
            "file_path": file_path,
            "branch": branch,
            "message": "File deleted successfully",
        }

    def create_commit(
        self,
        project_id: int,
        branch: str,
        commit_message: str,
        actions: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Create a commit with multiple file operations.

        Args:
            project_id: The project ID
            branch: Branch name where the commit will be created
            commit_message: Commit message
            actions: List of actions, each containing:
                - action: 'create', 'update', 'delete', 'move'
                - file_path: Path to the file
                - content: File content (for create/update)
                - encoding: 'text' or 'base64' (optional, default 'text')
                - previous_path: Previous file path (for move action)

        Example actions:
            [
                {
                    "action": "create",
                    "file_path": "newfile.txt",
                    "content": "Hello World"
                },
                {
                    "action": "update",
                    "file_path": "existing.txt",
                    "content": "Updated content"
                },
                {
                    "action": "delete",
                    "file_path": "old.txt"
                }
            ]
        """
        project = self.get_project(project_id)
        data = {
            "branch": branch,
            "commit_message": commit_message,
            "actions": actions,
        }
        commit = project.commits.create(data)
        return {
            "id": commit.id,
            "short_id": commit.short_id,
            "title": commit.title,
            "message": commit.message,
            "author_name": commit.author_name,
            "author_email": commit.author_email,
            "created_at": commit.created_at,
            "web_url": commit.web_url,
        }

    # Comment methods
    def add_mr_note(self, project_id: int, mr_iid: int, body: str) -> Dict[str, Any]:
        """Add a comment/note to a merge request."""
        project = self.get_project(project_id)
        mr = project.mergerequests.get(mr_iid)
        note = mr.notes.create({"body": body})
        return {
            "id": note.id,
            "body": note.body,
            "author": {
                "id": note.author["id"],
                "username": note.author["username"],
                "name": note.author["name"],
            },
            "created_at": note.created_at,
        }

    def add_mr_discussion(
        self,
        project_id: int,
        mr_iid: int,
        body: str,
        file_path: Optional[str] = None,
        line_number: Optional[int] = None,
        line_type: str = "new",
    ) -> Dict[str, Any]:
        """Add a discussion/comment to a merge request, optionally on a specific file line.

        Args:
            project_id: The project ID
            mr_iid: The merge request IID
            body: Comment body
            file_path: Optional file path to comment on
            line_number: Optional line number to comment on (requires file_path)
            line_type: Type of line - 'new' or 'old' (default: 'new')
        """
        project = self.get_project(project_id)
        mr = project.mergerequests.get(mr_iid)

        data = {"body": body}

        # If file_path and line_number are provided, create a position-based comment
        if file_path and line_number is not None:
            # Get the latest diff to get base and head SHAs
            diffs = mr.diffs.list()
            if not diffs:
                raise ValueError("No diffs found for this merge request")

            latest_diff = diffs[0]

            data["position"] = {
                "base_sha": latest_diff.base_commit_sha,
                "start_sha": latest_diff.start_commit_sha,
                "head_sha": latest_diff.head_commit_sha,
                "position_type": "text",
                "new_path": file_path,
                "old_path": file_path,
                "new_line": line_number if line_type == "new" else None,
                "old_line": line_number if line_type == "old" else None,
            }

        discussion = mr.discussions.create(data)
        return {
            "id": discussion.id,
            "notes": [
                {
                    "id": note["id"],
                    "body": note["body"],
                    "author": {
                        "id": note["author"]["id"],
                        "username": note["author"]["username"],
                        "name": note["author"]["name"],
                    },
                    "created_at": note.get("created_at"),
                    "position": note.get("position"),
                }
                for note in discussion.attributes.get("notes", [])
            ],
        }

    # Formatting helpers
    def _format_merge_request(self, mr) -> Dict[str, Any]:
        """Format merge request data for response."""
        return {
            "id": mr.id,
            "iid": mr.iid,
            "title": mr.title,
            "description": getattr(mr, "description", None),
            "state": mr.state,
            "source_branch": mr.source_branch,
            "target_branch": mr.target_branch,
            "labels": getattr(mr, "labels", []),
            "author": {
                "id": mr.author["id"],
                "username": mr.author["username"],
                "name": mr.author["name"],
            },
            "assignees": [
                {
                    "id": a["id"],
                    "username": a["username"],
                    "name": a["name"],
                }
                for a in getattr(mr, "assignees", [])
            ],
            "merge_status": getattr(mr, "merge_status", None),
            "draft": getattr(mr, "draft", False),
            "created_at": mr.created_at,
            "updated_at": mr.updated_at,
            "web_url": mr.web_url,
        }


# Global client instance
_client: Optional[GitLabClient] = None


def get_client() -> GitLabClient:
    """Get or create GitLab client instance."""
    global _client
    if _client is None:
        _client = GitLabClient()
    return _client
