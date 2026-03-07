#!/usr/bin/env python3
"""
PagerDuty MCP Server - Entry Point

This server provides Model Context Protocol (MCP) tools for PagerDuty incident management.
"""

import os
import sys
import logging
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def validate_environment():
    """Validate required environment variables are set."""
    required_vars = {
        "PAGERDUTY_API_TOKEN": "PagerDuty API token (from User Settings > API Access)"
    }

    missing = []
    for var, description in required_vars.items():
        if not os.getenv(var):
            missing.append(f"  - {var}: {description}")

    if missing:
        logger.error("Missing required environment variables:")
        for msg in missing:
            logger.error(msg)
        logger.error("\nSet them in your shell:")
        logger.error('  export PAGERDUTY_API_TOKEN="your-token-here"')
        sys.exit(1)


def main():
    """Main entry point."""
    try:
        # Validate environment
        validate_environment()

        logger.info("Starting PagerDuty MCP Server...")
        logger.info(f"API Token: {os.getenv('PAGERDUTY_API_TOKEN')[:10]}...")

        # Import and run MCP server
        from server_mcp import run_server
        run_server()

    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Server failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
