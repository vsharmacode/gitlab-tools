# GitLab Tools for Claude Code

A comprehensive GitLab integration toolkit for Claude Code that provides seamless interaction with GitLab repositories through MCP (Model Context Protocol), custom commands, and skills.

## Overview

This project provides three integrated components to enhance your GitLab workflow with Claude Code:

1. **GitLab MCP Server** - Model Context Protocol server for direct GitLab API integration
2. **Custom Commands** - Slash commands for common GitLab operations
3. **GitLab Skill** - Intelligent GitLab assistant that combines MCP and git operations

## Requirements

- **Python 3.11 or higher** (for MCP server)
- **Claude Code CLI** (latest version)
- **Git** (for local repository operations)
- **GitLab Account** (gitlab.com or self-hosted)
- **GitLab Personal Access Token** with appropriate scopes:
  - `api` - Full API access
  - `read_api` - Read API access
  - `read_repository` - Read repository content
  - `write_repository` - Write to repository (for file operations)

## Components

### 1. GitLab MCP Server

A Model Context Protocol server that enables Claude Code to interact directly with GitLab's API.

**Location**: `mcp/gitlab-mcp/`

**Key Features**:
- Project and group management
- Merge request operations (create, list, update, merge, comment)
- Branch management (list, create, delete)
- File operations (read, create, update, delete)
- Multi-file commits

**Setup**: See [MCP Setup Guide](mcp/gitlab-mcp/SETUP_GUIDE.md) for detailed installation instructions.

**Requirements**:
- Python 3.11 or higher
- GitLab Personal Access Token
- GitLab account (gitlab.com or self-hosted)

### 2. Custom Commands

Pre-built slash commands for common GitLab workflows.

**Location**: `commands/`

**Available Commands**:

| Command | Description |
|---------|-------------|
| `/gitlab-list-mrs` | List merge requests with filtering options |
| `/gitlab-create-mr` | Create a new merge request with AI-generated description |
| `/gitlab-get-mr-commits` | Get all commits from a specific merge request |
| `/gitlab-post-mr-comment` | Post a comment to a merge request |
| `/gitlab-checkout-mr` | Checkout a merge request branch locally |
| `/gitlab-list-branches` | List all branches in the project |
| `/gitlab-create-branch` | Create a new branch from a reference |

**Installation**: Copy the `commands/` directory to `~/.claude/commands/` or your project's `.claude/commands/` directory.

### 3. GitLab Skill

An intelligent skill that provides comprehensive GitLab integration by combining MCP tools with local git operations.

**Location**: `skills/gitlab/`

**Capabilities**:
- Merge request creation with AI-generated descriptions
- Intelligent merge request management
- Branch operations with context awareness
- File operations through GitLab API
- Seamless integration between local git and remote GitLab

**Installation**: Copy the `skills/gitlab/` directory to `~/.claude/skills/` or your project's `.claude/skills/` directory.

## Quick Start

### 1. Install the MCP Server

```bash
# Navigate to the MCP directory
cd mcp/gitlab-mcp

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure your GitLab token
cp .env.example .env
# Edit .env and add your GITLAB_URL and GITLAB_TOKEN
```

### 2. Configure Claude Code

Add the MCP server to your Claude Code settings (`~/.claude/settings.json`):

**Recommended Method** (with environment variables):
```json
{
  "mcpServers": {
    "gitlab": {
      "command": "python",
      "args": ["/full/path/to/mcp/gitlab-mcp/run_server.py"],
      "env": {
        "GITLAB_URL": "https://gitlab.com",
        "GITLAB_TOKEN": "your_personal_access_token"
      }
    }
  }
}
```

**Alternative Method** (using .env file):
```json
{
  "mcpServers": {
    "gitlab": {
      "command": "python",
      "args": ["/full/path/to/mcp/gitlab-mcp/run_server.py"]
    }
  }
}
```
Note: With this method, ensure you have a `.env` file in the MCP directory with `GITLAB_URL` and `GITLAB_TOKEN` configured.

### 3. Install Commands Globally (Optional)

```bash
# Copy commands to your Claude Code commands directory
cp -r commands/* ~/.claude/commands/
```

### 4. Install Skill Globally (Optional)

```bash
# Copy skill to your Claude Code skills directory
cp -r skills/gitlab ~/.claude/skills/
```

## Usage Examples

### Using MCP Tools Directly

```
"Show me my GitLab projects"
"List open merge requests in project 12345"
"Create a new branch called feature/auth from main in project 12345"
"Get the content of README.md from project 12345"
```

### Using Custom Commands

```
/gitlab-list-mrs state=opened
/gitlab-create-mr
/gitlab-checkout-mr mr_iid=123
/gitlab-create-branch branch_name=feature/new-feature ref=main
```

### Using the GitLab Skill

```
"Create a GitLab MR for my current changes"
"Show me open merge requests"
"Checkout the branch from MR !123"
"List all branches in this project"
```

## Architecture

```
gitlab-tools/
├── mcp/
│   └── gitlab-mcp/          # MCP server for GitLab API
│       ├── src/
│       ├── SETUP_GUIDE.md
│       ├── README.md
│       └── requirements.txt
├── commands/                 # Slash commands
│   ├── gitlab-list-mrs.md
│   ├── gitlab-create-mr.md
│   ├── gitlab-checkout-mr.md
│   └── ...
└── skills/
    └── gitlab/              # GitLab skill
        ├── skill.md
        └── capabilities.json
```

## Features

### Merge Request Management
- Create MRs with AI-generated descriptions
- List and filter merge requests
- Get detailed MR information
- Add comments to merge requests
- Checkout MR branches locally
- Merge merge requests

### Branch Operations
- List all branches
- Create new branches from any reference
- Delete branches
- Checkout branches locally

### File Operations
- Read file contents from repository
- Create new files with commits
- Update existing files
- Delete files
- Create multi-file commits

### Project Management
- List accessible projects
- Get project details
- List group projects
- Get group information
