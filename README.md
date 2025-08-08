# Web Search Agent - MCP Server

A powerful MCP (Model Context Protocol) server that provides web search and query answering capabilities using DuckDuckGo search.

## Features

- **Web Search**: Search the web for any topic using DuckDuckGo
- **Page Content Extraction**: Fetch and extract text content from web pages
- **Query Answering**: Comprehensive answers to questions using multiple web sources
- **No API Keys Required**: Uses DuckDuckGo which doesn't require API authentication

## Tools Available

1. **web_search**: Search the web for information on any topic
2. **fetch_page**: Fetch and extract content from a specific webpage  
3. **answer_query**: Search the web and provide comprehensive answers to questions

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Or install as a package:
```bash
pip install -e .
```

## Usage

### As a Standalone MCP Server

Run the agent directly:
```bash
python run_agent.py
```

### With MCP Client

1. Add to your MCP client configuration (`mcp_config.json`):
```json
{
  "mcpServers": {
    "web-search-agent": {
      "command": "python",
      "args": ["run_agent.py"],
      "cwd": "/path/to/web-search-agent",
      "env": {}
    }
  }
}
```

2. The agent will be available with these tools:

#### web_search
```json
{
  "query": "latest AI developments 2024",
  "max_results": 5
}
```

#### fetch_page  
```json
{
  "url": "https://example.com/article",
  "max_chars": 5000
}
```

#### answer_query
```json
{
  "question": "What are the benefits of renewable energy?",
  "num_sources": 3
}
```

#### create_pharmacy_sheet
```json
{
  "sheet_name": "Pharmacy Prospects 2024"
}
```

#### scrape_pharmacy_to_sheet
```json
{
  "website_url": "https://savewaypharmacy.com/",
  "spreadsheet_id": "your-google-sheet-id"
}
```

#### bulk_scrape_pharmacies
```json
{
  "website_urls": [
    "https://savewaypharmacy.com/",
    "https://highcreekpharmacy.com/",
    "https://bremorx.com/"
  ],
  "sheet_name": "Bulk Pharmacy Analysis"
}
```

## Example Interactions

### Search for Information
```
Tool: web_search
Input: {"query": "climate change effects 2024"}
Output: Returns formatted search results with titles, URLs, and snippets
```

### Get Comprehensive Answer
```
Tool: answer_query  
Input: {"question": "How does machine learning work?"}
Output: Synthesized answer with sources from multiple web pages
```

### Extract Page Content
```
Tool: fetch_page
Input: {"url": "https://example.com"}
Output: Clean text content extracted from the webpage
```

## Architecture

- `src/agent_server.py`: Main MCP server implementation
- `src/web_search.py`: Web search functionality using DuckDuckGo
- `run_agent.py`: Simple runner script
- `mcp_config.json`: Example MCP client configuration

## Requirements

- Python 3.10+
- Internet connection for web searches
- MCP SDK and dependencies (see requirements.txt)
- Google Cloud Project with Sheets API enabled (for pharmacy tools)
- Google Service Account credentials (credentials.json)

## Error Handling

The agent includes robust error handling for:
- Network connectivity issues
- Invalid URLs
- Search API failures  
- Content extraction errors

All errors are logged and return user-friendly error messages.

## Development

To extend the agent:

1. Add new tools in `agent_server.py`
2. Implement search backends in `web_search.py`  
3. Update tool schemas and handlers as needed

## License

MIT License - feel free to use and modify as needed. 