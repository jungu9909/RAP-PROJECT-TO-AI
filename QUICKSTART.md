# SAP RAP Pattern Analyzer - Quick Start Guide

## Prerequisites

- Python 3.10 or higher
- pip package manager
- Git (for cloning repositories)
- GitHub personal access token (optional, but recommended)

## Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd sap-rap-pattern-analyzer
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your GitHub token:

   ```env
   GITHUB_TOKEN=your_github_token_here
   ```

## Quick Test

Verify the server initializes correctly:

```bash
python test_server.py
```

Expected output:

```
============================================================
SAP RAP Pattern Analyzer MCP Server - Initialization Test
============================================================
Testing server initialization...
✓ Server initialized successfully
...
All tests passed! ✓
============================================================
```

## Running the Server

### Standalone Mode

```bash
python -m src.server
```

The server will start and listen for MCP protocol messages via stdio.

### With Kiro IDE

1. **Configure MCP Server**

   Edit `.kiro/settings/mcp.json`:

   ```json
   {
     "mcpServers": {
       "sap-rap-analyzer": {
         "command": "python",
         "args": ["-m", "src.server"],
         "cwd": "/absolute/path/to/sap-rap-pattern-analyzer",
         "env": {
           "PYTHONPATH": "/absolute/path/to/sap-rap-pattern-analyzer",
           "GITHUB_TOKEN": "your_token_here"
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

2. **Restart Kiro** or reload MCP servers from the MCP Server view

3. **Use the tools** in Kiro chat or via MCP protocol

## Using the Tools

### 1. Analyze Official SAP RAP Guide

```json
{
  "tool": "analyze_official_guide",
  "arguments": {
    "repository_url": "SAP-samples/abap-platform-rap-workshops",
    "branch": "main"
  }
}
```

### 2. Analyze Custom Project

```json
{
  "tool": "analyze_custom_project",
  "arguments": {
    "repository_url": "your-org/your-rap-project",
    "branch": "main",
    "compare_with_official": true
  }
}
```

### 3. Analyze Fiori Patterns

```json
{
  "tool": "analyze_fiori_patterns",
  "arguments": {
    "repository_url": "SAP-samples/fiori-elements-feature-showcase",
    "branch": "main"
  }
}
```

### 4. Generate Standards Guide

```json
{
  "tool": "generate_standards_guide",
  "arguments": {
    "include_official": true,
    "include_custom": true,
    "include_fiori": true,
    "output_format": "markdown"
  }
}
```

## Example Workflow

1. **Analyze official patterns**

   ```bash
   # Use analyze_official_guide tool
   # Results are cached automatically
   ```

2. **Analyze your custom project**

   ```bash
   # Use analyze_custom_project tool
   # Compares with official patterns
   ```

3. **Analyze Fiori UI patterns**

   ```bash
   # Use analyze_fiori_patterns tool
   # Extracts UI annotation patterns
   ```

4. **Generate comprehensive guide**
   ```bash
   # Use generate_standards_guide tool
   # Combines all analyzed patterns
   ```

## Configuration Options

### Essential Settings

| Setting         | Description       | Default |
| --------------- | ----------------- | ------- |
| `GITHUB_TOKEN`  | GitHub API token  | None    |
| `LOG_LEVEL`     | Logging verbosity | INFO    |
| `CACHE_ENABLED` | Enable caching    | true    |

### Advanced Settings

| Setting          | Description              | Default  |
| ---------------- | ------------------------ | -------- |
| `CACHE_TTL`      | Cache lifetime (seconds) | 3600     |
| `MAX_FILE_SIZE`  | Max file size (bytes)    | 1048576  |
| `ANALYSIS_DEPTH` | Analysis depth           | full     |
| `OUTPUT_FORMAT`  | Default output format    | markdown |

See `.env.example` for all available options.

## Troubleshooting

### Server won't start

**Check Python version:**

```bash
python --version  # Should be 3.10+
```

**Check dependencies:**

```bash
pip install -r requirements.txt
```

**Check configuration:**

```bash
python test_server.py
```

### GitHub API rate limiting

**Problem:** "Rate limit exceeded" errors

**Solution:** Add GitHub token to `.env`:

```env
GITHUB_TOKEN=your_token_here
```

Authenticated requests: 5000/hour  
Unauthenticated requests: 60/hour

### Tool execution fails

**Check logs:** The server logs all operations with details

**Common issues:**

- Invalid repository URL
- Branch doesn't exist
- Repository is private (requires token)
- Network connectivity issues

**Solution:** Check the error message in the tool response

### Cache issues

**Clear cache:**

```bash
rm -rf .cache
```

**Disable cache temporarily:**

```env
CACHE_ENABLED=false
```

## Getting Help

- **Documentation**: See `docs/` directory
- **Server docs**: `docs/mcp_server.md`
- **Configuration**: `docs/configuration.md`
- **Examples**: `examples/` directory

## Next Steps

1. **Explore the tools**: Try analyzing different repositories
2. **Customize configuration**: Adjust settings for your needs
3. **Generate guides**: Create standards for your team
4. **Integrate with workflow**: Use in your development process

## Example Repositories to Analyze

### Official SAP RAP Examples

- `SAP-samples/abap-platform-rap-workshops`
- `SAP-samples/abap-platform-rap100`
- `SAP-samples/abap-platform-rap-opensap`

### Fiori Showcases

- `SAP-samples/fiori-elements-feature-showcase`
- `SAP-samples/fiori-elements-v4-cap-advanced`

## Tips

1. **Use caching**: Speeds up repeated analyses
2. **Configure GitHub token**: Avoid rate limits
3. **Start with official patterns**: Build baseline understanding
4. **Compare custom projects**: Find improvement opportunities
5. **Generate guides regularly**: Keep standards up-to-date

## Support

For issues or questions:

1. Check the documentation in `docs/`
2. Review the troubleshooting section above
3. Check server logs for detailed error messages
4. Verify configuration with `test_server.py`

---

**Ready to start?** Run `python test_server.py` to verify your setup!
