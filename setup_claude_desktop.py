"""
Setup script for configuring Claude Desktop to use SAP RAP Analyzer MCP server.

This script creates or updates the Claude Desktop configuration file to include
the SAP RAP Analyzer MCP server.
"""

import json
import os
from pathlib import Path


def get_claude_config_path():
    """Get the path to Claude Desktop config file."""
    if os.name == 'nt':  # Windows
        appdata = os.environ.get('APPDATA')
        if appdata:
            return Path(appdata) / 'Claude' / 'claude_desktop_config.json'
    elif os.name == 'posix':  # macOS/Linux
        home = Path.home()
        if os.uname().sysname == 'Darwin':  # macOS
            return home / 'Library' / 'Application Support' / 'Claude' / 'claude_desktop_config.json'
        else:  # Linux
            return home / '.config' / 'Claude' / 'claude_desktop_config.json'

    return None


def create_mcp_config():
    """Create MCP server configuration."""
    current_dir = Path(__file__).parent.absolute()

    config = {
        "sap-rap-analyzer": {
            "command": "py" if os.name == 'nt' else "python3",
            "args": [
                "-3" if os.name == 'nt' else "",
                "-m",
                "src.server"
            ],
            "cwd": str(current_dir),
            "env": {
                "PYTHONPATH": str(current_dir)
            }
        }
    }

    # Remove empty args
    config["sap-rap-analyzer"]["args"] = [arg for arg in config["sap-rap-analyzer"]["args"] if arg]

    return config


def setup_claude_desktop():
    """Setup Claude Desktop configuration."""
    config_path = get_claude_config_path()

    if not config_path:
        print("[ERROR] Could not determine Claude Desktop config path for this OS")
        return False

    print(f"[INFO] Claude Desktop config path: {config_path}")

    # Create directory if it doesn't exist
    config_path.parent.mkdir(parents=True, exist_ok=True)

    # Load existing config or create new one
    if config_path.exists():
        print(f"[INFO] Loading existing config from {config_path}")
        with open(config_path, 'r', encoding='utf-8') as f:
            existing_config = json.load(f)
    else:
        print(f"[INFO] Creating new config file at {config_path}")
        existing_config = {}

    # Ensure mcpServers key exists
    if 'mcpServers' not in existing_config:
        existing_config['mcpServers'] = {}

    # Add or update SAP RAP Analyzer configuration
    mcp_config = create_mcp_config()
    existing_config['mcpServers']['sap-rap-analyzer'] = mcp_config['sap-rap-analyzer']

    # Write updated config
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(existing_config, f, indent=2, ensure_ascii=False)

    print(f"[SUCCESS] Claude Desktop configured successfully!")
    print(f"\n[CONFIG] Configuration added:")
    print(json.dumps(mcp_config, indent=2, ensure_ascii=False))
    print(f"\n[ACTION] Please restart Claude Desktop to apply changes")

    return True


def print_manual_instructions():
    """Print manual setup instructions."""
    config_path = get_claude_config_path()
    current_dir = Path(__file__).parent.absolute()

    print("\n" + "="*70)
    print("MANUAL SETUP INSTRUCTIONS")
    print("="*70)

    if config_path:
        print(f"\n1. Open the following file in a text editor:")
        print(f"   {config_path}")

    print(f"\n2. Add this configuration:")

    config = create_mcp_config()
    full_config = {"mcpServers": config}
    print(json.dumps(full_config, indent=2, ensure_ascii=False))

    print(f"\n3. Save the file and restart Claude Desktop")
    print("="*70)


if __name__ == "__main__":
    import sys
    import io

    # Fix Windows console encoding
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    print("SAP RAP Analyzer - Claude Desktop Setup")
    print("="*70)

    try:
        success = setup_claude_desktop()
        if not success:
            print_manual_instructions()
    except Exception as e:
        print(f"Error during setup: {e}")
        print("\nFalling back to manual instructions:")
        print_manual_instructions()
