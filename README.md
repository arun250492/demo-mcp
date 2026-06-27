# Demo MCP Server

15 tools: Terminal/System info, SQLite database, Gmail integration.

---

## Setup (do this once)

### macOS / Linux
```bash
cd demo-mcp-server
chmod +x setup.sh
./setup.sh
```

### Windows
```cmd
cd demo-mcp-server
setup.bat
```

### Manual setup (if scripts don't work)
```bash
cd demo-mcp-server
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python setup_demo_db.py
```

---

## Run

```bash
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python server.py                   # starts in stdio mode
python server.py --http            # starts in HTTP mode
```

---

## Use in VS Code

1. Open this folder in VS Code (`code .`)
2. Install **Cline** or **Continue** extension
3. The `.vscode/mcp.json` is already configured
4. Restart VS Code — the MCP server auto-connects
5. Chat with the AI and use the tools!

> **Windows users:** Edit `.vscode/mcp.json` and change the command to:
> `"${workspaceFolder}/.venv/Scripts/python.exe"`

---

## Use in Claude Desktop

Edit `claude_desktop_config.json` and add:

```json
{
  "mcpServers": {
    "demo": {
      "command": "/FULL/PATH/TO/demo-mcp-server/.venv/bin/python",
      "args": ["/FULL/PATH/TO/demo-mcp-server/server.py"]
    }
  }
}
```

Config file location:
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

---

## Use in Claude Code (CLI)

```bash
claude mcp add demo -- /FULL/PATH/TO/demo-mcp-server/.venv/bin/python /FULL/PATH/TO/demo-mcp-server/server.py
```

---

## Gmail Setup (Optional)

Skip this if you only need terminal + SQLite tools.

1. Go to https://console.cloud.google.com
2. Create project → Enable **Gmail API**
3. Credentials → Create → OAuth client ID → Desktop app
4. Download JSON → rename to `gmail_credentials.json` → put in this folder
5. First Gmail tool call opens browser for OAuth consent

---

## Available Tools

**Terminal/System:**
- `get_system_info` — OS, hostname, CPU, Python version
- `get_ip_addresses` — local + public IP
- `get_network_info` — DNS, connectivity, open ports
- `get_disk_usage` — disk space
- `run_shell_command` — safe read-only commands (ls, ps, df, etc.)

**SQLite:**
- `list_tables` / `describe_table`
- `query_database` — SELECT queries
- `insert_record` / `update_record` / `delete_record`

**Gmail:**
- `gmail_list_messages` / `gmail_read_message`
- `gmail_send_message` / `gmail_search`

---

## Example Prompts

- "What's my IP address?"
- "Show all tables and describe the employees table"
- "Find employees with salary above 100k"
- "Add a new employee named Zara in Sales with salary 72000"
- "What ports are open on localhost?"
- "Show my 5 latest unread emails"
