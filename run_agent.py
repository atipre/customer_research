#!/usr/bin/env python3
"""
Web Search Agent MCP Server Runner

This script starts the MCP server for the web search agent.
Run this directly or use it as an MCP server in your MCP client configuration.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.agent_server import main
import asyncio

if __name__ == "__main__":
    asyncio.run(main()) 