"""
Entry point for running the SAP RAP Pattern Analyzer as a module.

Supports two modes:
- stdio mode (default): MCP protocol for IDE integration (VS Code, Kiro)
- http mode: REST API for external tools (ADT, Postman, curl)

Usage:
    # stdio mode (MCP protocol)
    python -m src
    python -m src.server
    
    # HTTP mode (REST API)
    python -m src --http
    python -m src.http_server
    
    # HTTP mode with custom options
    python -m src --http --port 8080 --reload
"""

import sys


def main():
    """
    Main entry point with mode selection.
    
    Checks command line arguments to determine which server mode to run.
    """
    if "--http" in sys.argv:
        # HTTP mode - REST API server
        from .http_server import main as http_main
        # Remove --http flag before passing to argparse
        sys.argv.remove("--http")
        http_main()
    else:
        # stdio mode (default) - MCP protocol server
        from .server import main as stdio_main
        stdio_main()


if __name__ == "__main__":
    main()
