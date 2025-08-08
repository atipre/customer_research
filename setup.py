from setuptools import setup, find_packages

setup(
    name="web-search-agent",
    version="1.0.0",
    description="MCP Server with web search and query answering capabilities",
    author="Agent Builder",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "mcp>=1.0.0",
        "httpx>=0.25.0",
        "beautifulsoup4>=4.12.0",
        "duckduckgo-search>=3.9.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "web-search-agent=src.agent_server:main",
        ],
    },
) 