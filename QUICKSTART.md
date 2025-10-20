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

### Analysis Tools

#### 1. Analyze Official SAP RAP Guide

```json
{
  "tool": "analyze_official_guide",
  "arguments": {
    "repository_url": "SAP-samples/abap-platform-rap-workshops",
    "branch": "main"
  }
}
```

#### 2. Analyze Custom Project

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

#### 3. Analyze Fiori Patterns

```json
{
  "tool": "analyze_fiori_patterns",
  "arguments": {
    "repository_url": "SAP-samples/fiori-elements-feature-showcase",
    "branch": "main"
  }
}
```

#### 4. Generate Standards Guide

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

### Code Generation Tools

#### 5. Generate Complete RAP Application

```json
{
  "tool": "generate_full_rap_program",
  "arguments": {
    "requirements": "Create a travel booking application with flights, customers, and bookings. Include approval workflow and draft support.",
    "naming_prefix": "Z_TRAVEL_",
    "scenario": "managed",
    "include_validations": true,
    "app_type": "list_report"
  }
}
```

**Output**: Complete RAP application with:

- Table definitions
- CDS views (Interface, Root, Consumption)
- Behavior definitions
- Behavior implementation
- Service definition and binding
- Deployment guide

#### 6. Generate from Requirements

**Step 1: Gather Requirements**

Use the [Requirements Gathering Guide](templates/docs/requirements_gathering_guide.md) to systematically collect:

- Business entities and relationships
- UI requirements (List Report, Object Page)
- Business logic (validations, determinations, actions)
- Data model (fields, types, associations)
- Authorization requirements

**Step 2: Generate Code**

```json
{
  "tool": "generate_table_design",
  "arguments": {
    "requirements": "Travel booking entity with TravelID, CustomerID, BeginDate, EndDate, TotalPrice, Status",
    "naming_prefix": "Z_TRAVEL_"
  }
}
```

```json
{
  "tool": "generate_cds_views",
  "arguments": {
    "table_design": {
      /* from previous step */
    },
    "view_type": "both",
    "include_ui_annotations": true
  }
}
```

```json
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      /* from previous step */
    },
    "scenario": "managed",
    "include_validations": true,
    "include_actions": true
  }
}
```

See [Fiori Feature Showcase Example](examples/fiori_feature_showcase_example.md) for complete workflow.

## Example Workflows

### Workflow 1: Pattern Analysis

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

### Workflow 2: Code Generation (Recommended)

1. **Gather Requirements**

   Follow the [Requirements Gathering Guide](templates/docs/requirements_gathering_guide.md):

   - Identify business entities
   - Define UI requirements
   - Specify business logic
   - Define data model
   - Specify authorization

2. **Generate Complete Application**

   ```json
   {
     "tool": "generate_full_rap_program",
     "arguments": {
       "requirements": "Your detailed requirements here...",
       "naming_prefix": "Z_YOUR_APP_",
       "scenario": "managed"
     }
   }
   ```

3. **Review Generated Code**

   Check generated artifacts:

   - Table definitions (with ABP fields)
   - CDS views (Interface, Root, Consumption)
   - Behavior definitions (with all patterns)
   - Behavior implementation (with method templates)
   - Service definition and binding

4. **Deploy and Test**

   Follow the deployment guide included in the output

### Workflow 3: Incremental Development

1. **Start with Table Design**

   ```json
   {
     "tool": "generate_table_design",
     "arguments": {
       "requirements": "Entity with key fields and business fields..."
     }
   }
   ```

2. **Generate CDS Views**

   ```json
   {
     "tool": "generate_cds_views",
     "arguments": {
       "table_design": {
         /* from step 1 */
       },
       "view_type": "both"
     }
   }
   ```

3. **Add Behavior**

   ```json
   {
     "tool": "generate_behavior_definition",
     "arguments": {
       "cds_view": {
         /* from step 2 */
       },
       "scenario": "managed"
     }
   }
   ```

4. **Implement Methods**

   ```json
   {
     "tool": "generate_behavior_implementation",
     "arguments": {
       "behavior_definition": {
         /* from step 3 */
       }
     }
   }
   ```

5. **Create Service**

   ```json
   {
     "tool": "generate_service_definition",
     "arguments": {
       "cds_views": [
         /* from step 2 */
       ]
     }
   }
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

## Template Features

### Supported Patterns (100% Fiori Feature Showcase Coverage)

Our templates support all patterns from the SAP Fiori Feature Showcase:

#### Value Help Patterns ✓

- Basic value help
- Dependent filter (`usage: #FILTER`)
- Collective value help (`usage: #RESULT`)
- Validation value help (`useForValidation: true`)

#### Side Effects (8 types) ✓

- Field affects field
- Field affects entity
- Action affects field
- Action affects permissions
- Action affects $self
- Determine action affects messages
- $self affects permissions
- Cross-entity side effects

#### Actions (7 types) ✓

- Internal actions
- Instance actions
- Factory actions
- Actions with deep parameters
- Actions with result `[1] $self`
- Actions with default functions
- Determine actions

#### Advanced Features ✓

- Strict mode (2)
- Draft with optimized activation
- Cross-entity validations
- Timezone semantics
- Large object (attachment) support
- Search with fuzzy matching
- Cast with `preserving type`

See [templates/README.md](templates/README.md) for complete feature list.

## Pattern Selection

Choose the right pattern for your project:

### zsport Patterns

- **Use for**: SAP Private Cloud (7.56+)
- **Best for**: Simple RAP applications, learning fundamentals
- **Characteristics**: Basic patterns, PascalCase draft tables

### eAccounting Patterns

- **Use for**: SAP BTP enterprise applications
- **Best for**: Module-based apps, workflow processes
- **Characteristics**: Module prefixes, workflow actions, authorization

### Fiori Feature Showcase Patterns

- **Use for**: Advanced UI features, comprehensive applications
- **Best for**: Feature-rich UIs, learning all RAP capabilities
- **Characteristics**: All 46 patterns, advanced side effects, factory actions

See [Pattern Comparison](templates/docs/pattern_comparison.md) for detailed comparison.

## Next Steps

1. **Review Requirements Guide**: [templates/docs/requirements_gathering_guide.md](templates/docs/requirements_gathering_guide.md)
2. **Explore Examples**: [examples/fiori_feature_showcase_example.md](examples/fiori_feature_showcase_example.md)
3. **Compare Patterns**: [templates/docs/pattern_comparison.md](templates/docs/pattern_comparison.md)
4. **Generate Your First App**: Use `generate_full_rap_program` tool
5. **Customize Templates**: Extend templates for your organization

## Example Repositories to Analyze

### Official SAP RAP Examples

- `SAP-samples/abap-platform-rap-workshops`
- `SAP-samples/abap-platform-rap100`
- `SAP-samples/abap-platform-rap-opensap`

### Fiori Showcases

- `SAP-samples/fiori-elements-feature-showcase`
- `SAP-samples/fiori-elements-v4-cap-advanced`

## Tips

### Analysis Tips

1. **Use caching**: Speeds up repeated analyses
2. **Configure GitHub token**: Avoid rate limits
3. **Start with official patterns**: Build baseline understanding
4. **Compare custom projects**: Find improvement opportunities
5. **Generate guides regularly**: Keep standards up-to-date

### Code Generation Tips

1. **Gather requirements first**: Use the requirements gathering guide
2. **Start simple**: Begin with basic entities, add complexity later
3. **Use complete generation**: `generate_full_rap_program` for full apps
4. **Review generated code**: Understand patterns before customizing
5. **Validate patterns**: Check against Fiori Feature Showcase
6. **Choose right pattern**: zsport vs eAccounting vs Fiori Showcase
7. **Test incrementally**: Deploy and test each artifact
8. **Document customizations**: Track changes from generated code

### Best Practices

1. **Follow SAP naming conventions**: ZI*\*, ZR*_, ZC\__ prefixes
2. **Use ABP fields**: Include standard audit fields
3. **Implement validations**: Add business rule checks
4. **Add side effects**: Keep UI synchronized
5. **Use draft**: Enable draft for transactional apps
6. **Add value helps**: Improve user experience
7. **Document behavior**: Comment complex logic
8. **Test thoroughly**: Validate all operations

## Support

For issues or questions:

1. Check the documentation in `docs/`
2. Review the troubleshooting section above
3. Check server logs for detailed error messages
4. Verify configuration with `test_server.py`

---

**Ready to start?** Run `python test_server.py` to verify your setup!
