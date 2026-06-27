#!/bin/bash
# ============================================================
# SETUP SCRIPT — Run this once to set up everything
# Usage:  chmod +x setup.sh && ./setup.sh
# ============================================================

set -e

echo "========================================"
echo "  Demo MCP Server — Setup"
echo "========================================"
echo ""

# 1. Create virtual environment
echo "[1/4] Creating Python virtual environment..."
python -m venv .venv
echo "      ✅ Created .venv/"

# 2. Activate and install packages
echo "[2/4] Installing packages..."
source .venv/Scripts/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "      ✅ All packages installed"

# 3. Create demo database
echo "[3/4] Creating demo SQLite database..."
python setup_demo_db.py
echo "      ✅ demo.db ready"

# 4. Verify server loads
echo "[4/4] Verifying server..."
python -c "from server import mcp; tools = list(mcp._tool_manager._tools.keys()); print(f'      ✅ Server OK — {len(tools)} tools loaded')"

echo ""
echo "========================================"
echo "  Setup complete! Next steps:"
echo "========================================"
echo ""
echo "  1. Open this folder in VS Code"
echo "  2. VS Code should detect .venv automatically"
echo "  3. To run the server:"
echo "     source .venv/bin/activate"
echo "     python server.py"
echo ""
echo "  4. Or use the VS Code MCP config (already in .vscode/mcp.json)"
echo ""
