"""Script to run the GitLab MCP server."""

import asyncio
import sys
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from gitlab_mcp.server import main

if __name__ == "__main__":
    asyncio.run(main())
