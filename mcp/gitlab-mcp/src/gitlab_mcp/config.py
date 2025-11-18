"""Configuration management for GitLab MCP server."""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class GitLabConfig:
    """GitLab configuration settings."""

    def __init__(self):
        self.url = os.getenv("GITLAB_URL", "https://gitlab.com")
        self.token = os.getenv("GITLAB_TOKEN")
        self.default_project_id = os.getenv("GITLAB_DEFAULT_PROJECT_ID")
        self.default_group_id = os.getenv("GITLAB_DEFAULT_GROUP_ID")

        if not self.token:
            raise ValueError(
                "GITLAB_TOKEN environment variable is required. "
                "Please set it in your .env file or environment."
            )

    @property
    def default_project_id_int(self) -> Optional[int]:
        """Get default project ID as integer."""
        if self.default_project_id:
            return int(self.default_project_id)
        return None

    @property
    def default_group_id_int(self) -> Optional[int]:
        """Get default group ID as integer."""
        if self.default_group_id:
            return int(self.default_group_id)
        return None


# Global config instance
config = GitLabConfig()
