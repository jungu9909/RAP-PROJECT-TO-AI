# MCP Server Implementation

## Overview

The SAP RAP Pattern Analyzer MCP Server is implemented in `src/server.py` and provides a Model Context Protocol (MCP) interface for analyzing SAP RAP patterns from GitHub repositories.

## Architecture

### Server Components

1. **Server Initialization** (`initialize_server`)

   - Loads configuration from environment variables and `.env` file
   - Configures structured logging with configurable log levels
   - Creates MCP Server instance with name "sap-rap-pattern-analyzer"
   - Ensures cache directory exists if caching is enabled

2. **Tool Registration** (`register_tools`)

   - Registers 4 MCP tools with the server
   - Defines tool schemas with input parameters and descriptions
   - Sets up tool call handlers for routing requests

3. **Server Runtime** (`run_server`)
   - Runs the server with stdio transport
   - Handles graceful shutdown on KeyboardInterrupt
   - Logs all server lifecycle events

## Registered Tools

### 1. analyze_official_guide

Analyzes official SAP RAP guide repositories to extract standard patterns.

**Input Schema:**

```json
{
  "repository_url": "string (required)",
  "branch": "string (default: 'main')"
}
```

**Implementation:**

- Validates input parameters
- Fetches RAP files from GitHub repository
- Analyzes CDS views, behavior definitions, and UI annotations
- Returns structured patterns with summary statistics
- Caches results for use by generate_standards_guide

### 2. analyze_custom_project

Analyzes custom SAP RAP projects and compares with official patterns.

**Input Schema:**

```json
{
  "repository_url": "string (required)",
  "branch": "string (default: 'main')",
  "compare_with_official": "boolean (default: true)"
}
```

**Implementation:**

- Fetches and analyzes custom project files
- Detects naming conventions and patterns
- Compares with official patterns if requested
- Provides recommendations for improvements
- Caches results for standards guide generation

### 3. analyze_fiori_patterns

Analyzes SAP Fiori Elements feature showcase for UI annotation patterns.

**Input Schema:**

```json
{
  "repository_url": "string (required)",
  "branch": "string (default: 'main')",
  "feature_docs": "array of strings (default: [])"
}
```

**Implementation:**

- Fetches Fiori showcase documentation and examples
- Extracts UI annotation patterns
- Categorizes by feature type (list report, object page, etc.)
- Generates UI annotation reference guide
- Caches results for standards guide

### 4. generate_standards_guide

Generates comprehensive standards guide from analyzed patterns.

**Input Schema:**

```json
{
  "include_official": "boolean (default: true)",
  "include_custom": "boolean (default: true)",
  "include_fiori": "boolean (default: true)",
  "output_format": "string (enum: ['markdown', 'json'], default: 'markdown')"
}
```

**Implementation:**

- Retrieves cached analysis results
- Compiles patterns from multiple sources
- Generates comprehensive guide with:
  - Naming conventions
  - CDS view patterns
  - Behavior definition patterns
  - UI annotation patterns
  - Best practices and anti-patterns
- Outputs in markdown or JSON format

## Error Handling

The server implements comprehensive error handling:

### Validation Errors

- Input parameter validation using Pydantic models
- Returns structured error response with helpful messages
- Logs validation failures with details

### GitHub API Errors

- Handles rate limiting with retry logic
- Provides clear error messages for authentication failures
- Suggests solutions (e.g., configure GitHub token)

### Analysis Errors

- Catches and logs parsing errors for individual files
- Continues analysis even if some files fail
- Includes warnings in analysis results

### Server Errors

- Graceful shutdown on KeyboardInterrupt
- Logs all errors with context
- Returns structured error responses to clients

## Logging

The server uses structured logging (structlog) with the following features:

### Log Levels

- DEBUG: Detailed diagnostic information
- INFO: General informational messages (default)
- WARNING: Warning messages (e.g., missing GitHub token)
- ERROR: Error messages with context
- CRITICAL: Critical errors requiring immediate attention

### Log Events

- `server_initializing`: Server startup with configuration
- `server_initialized`: Server ready
- `registering_tools`: Tool registration started
- `tools_registered`: All tools registered successfully
- `tool_called`: Tool invocation with arguments
- `tool_completed`: Tool execution finished
- `tool_execution_failed`: Tool execution error
- `server_starting`: Server runtime starting
- `server_ready`: Server listening for requests
- `server_shutdown_requested`: Graceful shutdown initiated
- `server_stopped`: Server stopped

### Log Format

- Console format: Human-readable with colors (for development)
- JSON format: Machine-readable (for production)

## Configuration

The server loads configuration from:

1. Environment variables
2. `.env` file in project root
3. Default values

See `src/config.py` for all configuration options.

## Running the Server

### Development Mode

```bash
# Test initialization
python test_server.py

# Run server
python -m src.server

# Or
python -m src
```

### Production Mode

```bash
# Set production environment variables
export LOG_LEVEL=WARNING
export CACHE_ENABLED=true
export GITHUB_TOKEN=your_token_here

# Run server
python -m src.server
```

### With Kiro

Configure in `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/absolute/path/to/sap-rap-pattern-analyzer",
      "env": {
        "PYTHONPATH": "/absolute/path/to/sap-rap-pattern-analyzer",
        "GITHUB_TOKEN": "your_token_here",
        "LOG_LEVEL": "INFO"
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

## Testing

### Unit Tests

Test individual components:

```bash
pytest tests/test_server.py
```

### Integration Tests

Test server initialization:

```bash
python test_server.py
```

### Manual Testing

1. Start the server in one terminal:

   ```bash
   python -m src.server
   ```

2. Use an MCP client (like Kiro) to call tools

3. Check logs for proper execution

## Troubleshooting

### Server Won't Start

**Problem:** Server fails to initialize

**Solutions:**

- Check `.env` file exists and is valid
- Verify Python version (3.10+ required)
- Install all dependencies: `pip install -r requirements.txt`
- Check logs for specific error messages

### GitHub API Rate Limiting

**Problem:** "Rate limit exceeded" errors

**Solutions:**

- Configure `GITHUB_TOKEN` in `.env` file
- Authenticated requests have higher rate limits (5000/hour vs 60/hour)
- Enable caching to reduce API calls

### Tool Execution Fails

**Problem:** Tool returns error status

**Solutions:**

- Check repository URL is valid and accessible
- Verify branch name exists
- Check GitHub token has required permissions
- Review logs for detailed error messages

### Cache Issues

**Problem:** Stale or corrupted cache data

**Solutions:**

- Clear cache directory: `rm -rf .cache`
- Disable caching temporarily: `CACHE_ENABLED=false`
- Reduce cache TTL: `CACHE_TTL=300` (5 minutes)

## Performance Considerations

### Caching Strategy

- GitHub API responses cached for 1 hour (default)
- Analysis results cached for standards guide generation
- Cache keys based on repository URL and file path

### Async Processing

- All GitHub API calls are asynchronous
- Multiple files fetched concurrently
- Parallel pattern analysis

### Memory Management

- File size limits enforced (default: 1MB)
- Large files skipped with warning
- Streaming for large repositories

## Security

### GitHub Token

- Stored in `.env` file (not committed to git)
- Can be provided via environment variable
- Used for authentication with GitHub API

### Input Validation

- All tool inputs validated with Pydantic
- Repository URLs sanitized
- File paths validated to prevent directory traversal

### API Rate Limiting

- Respects GitHub API rate limits
- Implements retry logic with backoff
- Provides clear error messages

## Future Enhancements

Potential improvements for the server:

1. **WebSocket Transport**: Support for WebSocket in addition to stdio
2. **Batch Processing**: Analyze multiple repositories in one call
3. **Incremental Analysis**: Only analyze changed files
4. **Pattern Comparison**: Compare patterns across multiple projects
5. **Custom Analyzers**: Plugin system for custom pattern analyzers
6. **Real-time Updates**: Watch repositories for changes
7. **Metrics**: Expose server metrics (requests, errors, latency)
8. **Health Checks**: HTTP endpoint for health monitoring
