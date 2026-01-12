# SAP RAP Pattern Analyzer & RAG - Quick Start Guide

This guide helps you set up and start using the SAP RAP Pattern Analyzer MCP server and the RAG (Retrieval-Augmented Generation) knowledge base.

## 📋 Prerequisites

- **Python 3.10+**
- **pip** package manager
- **Git**
- **GitHub Token** (recommended for cross-repository analysis)

## ⚙️ Installation & Setup

1. **Clone and Install**:
   ```bash
   git clone <repository-url>
   cd sap-rap-pattern-analyzer
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your GITHUB_TOKEN and core settings
   ```

3. **Verify Setup**:
   ```bash
   python test_server.py
   ```

## 🧠 Managing the Knowledge Base (RAG)

The system includes a local vector database to provide high-accuracy AI assistance by reading local documents and code.

### 📁 Directory Structure
Organize your resources into these key folders for best results:
- **`learning_resources/`**: Store official SAP samples (RAP100, RAP110, etc.) here.
- **`projects/`**: Place your custom RAP development projects here.
- **`references/`**: Keep standards, cheat sheets, and internal documents here.

### 🔄 Updating the Index
Whenever you add or change files in these folders, run the ingestion script to update the AI's memory:
```bash
python -m src.rag.ingest
```

## 🤖 Using the MCP Server

### Running the Server
Start the server via stdio:
```bash
python -m src.server
```

### Integration with IDE (Kiro)
Use the following configuration in your `mcp.json` settings:
```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "D:/workspace/saprap/sap_rap_mcp",
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      }
    }
  }
}
```

## 🛠️ Key Tools

- **`analyze_official_guide`**: Learn patterns from SAP's best practices.
- **`analyze_custom_project`**: Scan your own projects for pattern compliance.
- **`generate_standards_guide`**: Create a unified development standard document.

## 🚀 Next Steps

1. **Populate `learning_resources/`**: Clone official SAP repositories into this folder.
2. **Populate `projects/`**: Move or symlink your active RAP projects here.
3. **Run Ingest**: Execute `python -m src.rag.ingest` to build your local knowledge base.
4. **Start Chatting**: Ask AI about your specific RAP implementation or general best practices!

---
**Need help?** Check `docs/` or run `python test_server.py`.
