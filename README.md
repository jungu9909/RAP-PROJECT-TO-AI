# SAP RAP Pattern Analyzer

MCP server for analyzing SAP RAP (RESTful ABAP Programming) patterns and generating development standards.

## Features

- Analyze official SAP RAP guide repositories
- Analyze custom RAP projects
- Extract Fiori UI annotation patterns
- Generate comprehensive standards guides

## Installation

1. Clone the repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment variables:

```bash
cp .env.example .env
# Edit .env with your GitHub token and preferences
```

## Configuration

The server uses environment variables for configuration. Create a `.env` file based on `.env.example`:

```env
# GitHub Configuration
GITHUB_TOKEN=your_github_token_here
GITHUB_API_BASE_URL=https://api.github.com
GITHUB_API_TIMEOUT=30
GITHUB_MAX_RETRIES=3

# Cache Configuration
CACHE_ENABLED=true
CACHE_TTL=3600
CACHE_DIR=.cache

# Analysis Configuration
ANALYSIS_DEPTH=full
MAX_FILE_SIZE=1048576

# Output Configuration
OUTPUT_FORMAT=markdown

# Logging Configuration
LOG_LEVEL=INFO
```

### Configuration Options

| Variable              | Type   | Default                | Description                                          |
| --------------------- | ------ | ---------------------- | ---------------------------------------------------- |
| `GITHUB_TOKEN`        | string | None                   | GitHub personal access token for API authentication  |
| `GITHUB_API_BASE_URL` | string | https://api.github.com | GitHub API base URL                                  |
| `GITHUB_API_TIMEOUT`  | int    | 30                     | API request timeout in seconds                       |
| `GITHUB_MAX_RETRIES`  | int    | 3                      | Maximum number of API request retries                |
| `CACHE_ENABLED`       | bool   | true                   | Enable/disable caching                               |
| `CACHE_TTL`           | int    | 3600                   | Cache time-to-live in seconds                        |
| `CACHE_DIR`           | string | .cache                 | Directory for cached content                         |
| `ANALYSIS_DEPTH`      | string | full                   | Analysis depth: "full" or "basic"                    |
| `MAX_FILE_SIZE`       | int    | 1048576                | Maximum file size to process (bytes)                 |
| `OUTPUT_FORMAT`       | string | markdown               | Default output format: "markdown" or "json"          |
| `LOG_LEVEL`           | string | INFO                   | Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL |

### Configuration Validation

The configuration system includes automatic validation:

- Invalid values are rejected with helpful error messages
- Missing GitHub token generates a warning (API rate limits will be restricted)
- Cache directory is automatically created if it doesn't exist
- All configuration can be reloaded without server restart

## Usage

### Testing Server Initialization

Before running the server, you can test that everything is configured correctly:

```bash
python test_server.py
```

This will verify:

- Configuration loading
- Logging setup
- Tool registration
- Server initialization

### Running the MCP Server

Start the MCP server with stdio transport:

```bash
python -m src.server
```

Or use the main entry point:

```bash
python -m src
```

The server will:

1. Load configuration from `.env` file or environment variables
2. Initialize logging with the configured log level
3. Register all MCP tools
4. Start listening for MCP protocol messages via stdio

### Configuring in Kiro

Add to `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/sap-rap-pattern-analyzer",
      "env": {
        "PYTHONPATH": "/path/to/sap-rap-pattern-analyzer"
      },
      "disabled": false,
      "autoApprove": [
        "analyze_official_guide",
        "analyze_custom_project",
        "analyze_fiori_patterns",
        "generate_standards_guide"
      ]
    }
  }
}
```

## MCP Tools

### analyze_official_guide

Analyze official SAP RAP guide repositories to extract standard patterns.

**Parameters:**

- `repository_url` (string): GitHub repository URL
- `branch` (string, optional): Branch to analyze (default: "main")

### analyze_custom_project

Analyze custom RAP projects and compare with official patterns.

**Parameters:**

- `repository_url` (string): GitHub repository URL
- `branch` (string, optional): Branch to analyze (default: "main")
- `compare_with_official` (boolean, optional): Compare with official patterns (default: true)

### analyze_fiori_patterns

Analyze Fiori Element feature showcase for UI annotation patterns.

**Parameters:**

- `repository_url` (string): GitHub repository URL
- `feature_docs` (array, optional): Specific document URLs to analyze

### generate_standards_guide

Generate comprehensive standards guide from analyzed patterns.

**Parameters:**

- `include_official` (boolean, optional): Include official patterns (default: true)
- `include_custom` (boolean, optional): Include custom patterns (default: true)
- `include_fiori` (boolean, optional): Include Fiori patterns (default: true)
- `output_format` (string, optional): Output format - "markdown" or "json" (default: "markdown")

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black src/ tests/
ruff check src/ tests/
```

## License

MIT

# sap_rap_mcp
