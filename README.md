# SAP RAP Pattern Analyzer & RAG Knowledge Base

This project provides an MCP (Model Context Protocol) server and a RAG (Retrieval-Augmented Generation) system for analyzing SAP RAP (RESTful ABAP Programming) patterns, managing development standards, and providing intelligent assistance based on a local knowledge base.

## 🚀 Features

- **MCP Server**: Analyzing official SAP RAP guides, custom projects, and Fiori UI patterns.
- **RAG System**: Local vector database (ChromaDB) containing SAP documentation, cheat sheets, and project-specific knowledge for high-accuracy AI assistance.
- **Project Indexing**: Automatically crawls and indexes ABAP sources, CDS views, and Markdown documentation.
- **Development Standards**: Generates comprehensive standards guides based on extracted patterns.

## 📁 Directory Structure

The repository is organized for efficient resource management and analysis:

- **`learning_resources/`**: Official SAP samples and guides (e.g., RAP100, RAP110, Fiori Elements).
- **`projects/`**: Custom development projects (e.g., GS RAP, web_kiro, ZEACCOUNTING, zsport).
- **`references/`**: Internal standards, cheat sheets, and various reference documents.
- **`src/`**: Source code for the MCP server and RAG system.
  - `src/rag/`: Ingestion and query logic for the RAG system.
  - `src/server.py`: MCP server implementation.

## 🛠️ Setup & Installation

1. **Clone the repository**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## 🧠 RAG (Retrieval-Augmented Generation)

The RAG system uses **ChromaDB** as a vector store and **Sentence-Transformers** (`all-MiniLM-L6-v2`) for embeddings.

### Updating Knowledge Base
To index new or updated files in the specified directories, run:
```bash
python -m src.rag.ingest
```
This script processes `.md`, `.abap`, `.cds`, and `.txt` files from the paths defined in `src/rag/ingest.py`.

## 🤖 MCP Server Usage

### Running Locally
To test the server configuration:
```bash
python test_server.py
```

To start the MCP server via stdio:
```bash
python -m src.server
```

### Kiro/IDE Integration
Add the following to your MCP settings (e.g., `.kiro/settings/mcp.json`):
```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "D:/workspace/saprap/sap_rap_mcp",
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      },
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

## 🧰 MCP Tools

- `analyze_official_guide`: Extract patterns from official SAP guides.
- `analyze_custom_project`: Compare custom projects with official standards.
- `analyze_fiori_patterns`: UI annotation pattern extraction.
- `generate_standards_guide`: Generate consolidated standards reports.

## 🧪 Development

- **Run Tests**: `pytest`
- **Purity**: `black src/`, `ruff check src/`

## 📄 License
MIT
