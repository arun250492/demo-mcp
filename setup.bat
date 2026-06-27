@echo off
REM ============================================================
REM SETUP SCRIPT for Windows — Run this once
REM Usage:  setup.bat
REM ============================================================

echo ========================================
echo   Demo MCP Server — Setup (Windows)
echo ========================================
echo.

echo [1/4] Creating Python virtual environment...
python -m venv .venv
echo       Done.

echo [2/4] Installing packages...
call .venv\Scripts\activate.bat
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo       Done.

echo [3/4] Creating demo SQLite database...
python setup_demo_db.py

echo [4/4] Verifying server...
python -c "from server import mcp; tools = list(mcp._tool_manager._tools.keys()); print(f'      Server OK - {len(tools)} tools loaded')"

echo.
echo ========================================
echo   Setup complete! Next steps:
echo ========================================
echo.
echo   1. Open this folder in VS Code
echo   2. To run:  .venv\Scripts\activate  then  python server.py
echo   3. Or use the VS Code MCP config in .vscode\mcp.json
echo.
