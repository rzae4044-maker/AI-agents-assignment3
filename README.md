# gmail-calendar MCP Server (L06)

A Python MCP server built with `FastMCP` (official MCP Python SDK) over `stdio` that exposes read, draft, and scheduling tools for Gmail and Google Calendar in the `Asia/Jerusalem` time zone.

See [reflection.md](reflection.md) for the assignment reflection on tool design, verification, safety boundaries, and the transition from L05 to L06.

## Prerequisites & Setup

- **Python**: `>= 3.11`
- **Package manager**: [`uv`](https://docs.astral.sh/uv/)
- **External Google credentials directory (`GOOGLE_PRIVATE_DIR`)**:
  Keep your Google OAuth files outside this repository in a dedicated private directory containing:
  - `token.json` (an existing authorized user token with `gmail.modify` and `calendar` scopes)
  - `credentials.json` or `client_secret*.json`

1. Install dependencies into the project environment:

   ```bash
   uv sync
   ```

2. Set `GOOGLE_PRIVATE_DIR` (either in your shell, in an untracked `.env` file, or in your MCP client's `env` block) to your private credentials folder, for example:

   ```bash
   # Linux / macOS
   export GOOGLE_PRIVATE_DIR="/path/to/google-private"
   ```

   ```powershell
   # Windows PowerShell
   $env:GOOGLE_PRIVATE_DIR = "C:\path\to\google-private"
   ```

   > **Never copy `token.json`, `credentials.json`, `client_secret*.json`, or `.env` into this repository.** All of them are excluded via `.gitignore`.

## Running the Server

The server communicates over `stdio` (it waits for JSON-RPC messages on standard input, so it will appear idle when launched directly in a terminal):

```bash
# Using the installed console script entry point
uv run gmail-calendar

# Or via Python module execution
uv run python -m gmail_calendar

# Or from outside the repository directory
uv run --directory /path/to/gmail-calendar-repo gmail-calendar
```

## Registering in an MCP Client

Add the `gmail-calendar` server to your MCP client configuration (for example, a workspace `.agents/mcp_config.json` or another client's `mcpServers` config) using paths for your machine:

```json
{
  "mcpServers": {
    "gmail-calendar": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path/to/gmail-calendar-repo",
        "gmail-calendar"
      ],
      "env": {
        "GOOGLE_PRIVATE_DIR": "/path/to/google-private"
      }
    }
  }
}
```

> Because `.agents/mcp_config.json` contains machine-specific paths, it is listed in `.gitignore` and kept untracked.

## Exposed Tools (6)

| Tool | Signature | Google API Call | Description |
| --- | --- | --- | --- |
| `search_emails` | `search_emails(query, max_results=10)` | `users.messages.list`, `users.messages.get` (`metadata`) | Searches Gmail messages matching `query` (`max_results` clamped to `1..50`) and returns `id`, `thread_id`, `subject`, `from`, `to`, `date`, and `snippet`. |
| `read_email` | `read_email(message_id)` | `users.messages.get` (`full`) | Fetches full headers (`From`, `To`, `Cc`, `Subject`, `Date`) and decoded body (`text/plain` with HTML fallback). |
| `create_draft` | `create_draft(to, subject, body)` | `users.drafts.create` | Creates a Gmail draft without sending it. |
| `list_events` | `list_events(days_ahead=7)` | `events.list` (`primary`) | Lists upcoming events for the next `N` days in `Asia/Jerusalem`. |
| `find_free_slots` | `find_free_slots(date, duration_minutes=30)` | `freebusy.query` (`primary`) | Finds free slots on `YYYY-MM-DD` between `08:00` and `20:00` `Asia/Jerusalem`. |
| `create_event` | `create_event(title, start, end, description="")` | `events.insert` (`primary`) | Creates a Google Calendar event using ISO 8601 datetimes normalized to `Asia/Jerusalem`. |

## Safety Boundaries

- **No send or delete tools**: There are intentionally no tools to send emails (`messages.send` / `drafts.send`), delete or trash emails, or modify/delete calendar events (`events.delete` / `events.patch`). Drafts require human review in Gmail before sending.
- **No browser auth from the server**: `src/gmail_calendar/auth.py` only reads existing `token.json` and client files from `GOOGLE_PRIVATE_DIR` and refreshes expired tokens silently using `refresh_token`. It never starts an interactive browser OAuth flow.
- **Why `gmail.modify` is used**: `auth.py` requests `https://www.googleapis.com/auth/gmail.modify` alongside `https://www.googleapis.com/auth/calendar` so the server can reuse the existing L05 `token.json` without re-running OAuth, while covering both reading emails and creating drafts. Write operations remain strictly constrained by the MCP tool surface above (read + draft creation only).

## Project Layout

```text
.
├── pyproject.toml                  # Package config, dependencies, and `gmail-calendar` script entry point
├── reflection.md                   # L06 assignment reflection
├── uv.lock
└── src/
    └── gmail_calendar/
        ├── __init__.py
        ├── __main__.py             # `python -m gmail_calendar` entry point
        ├── auth.py                 # `GOOGLE_PRIVATE_DIR` lookup, token refresh, API service builders
        ├── gmail_tools.py          # Gmail search, read, and draft implementations
        ├── calendar_tools.py       # Calendar list, free-slot search, and event creation
        └── server.py               # FastMCP `gmail-calendar` stdio server and tool bindings
```

> **Note**: A temporary `test_server.py` smoke-test script was created and run during development (Prompt 4) to verify tool discovery and `list_events(days_ahead=1)`, and was later removed to keep the repository clean.

## Prompts Used in L06

### 1. Check private folder / L05 keys
```text
Check that the folder C:\my-private contains a Google client file (client_secret*.json) and a token.json file. Only tell me whether each file exists and its date. Do NOT print the contents of these files.
```

### 2. Build the MCP server
```text
Build an MCP server in Python in the current folder, named "gmail-calendar". Use the official MCP Python SDK (FastMCP), run it with uv, and use the stdio transport. It must reuse the Google client and token.json from last week. They are in the private folder C:\my-private; read that path from the environment variable GOOGLE_PRIVATE_DIR. Never copy these files into this project, never print secrets, and never open a browser from the server. Expose exactly these tools, each with a short, clear English description:
1. search_emails(query, max_results)
2. read_email(message_id)
3. create_draft(to, subject, body) - a DRAFT only
4. list_events(days_ahead)
5. find_free_slots(date, duration_minutes)
6. create_event(title, start, end, description)
There must be NO tool that sends or deletes anything. Time zone: Asia/Jerusalem. Keep each Python file under 150 lines. Add a .gitignore for token.json, client_secret*.json, credentials.json and .env. Write a README.md that explains how to run it.
```

### 3. Inspect tools and .gitignore
```text
Show me the file tree of this folder. Then show a table of the tools in server.py: name, one-line description, and which Google API call each tool uses. Confirm that no tool sends or deletes anything, and show me the content of .gitignore.
```

### 4. Test server
```text
Write and run a small test script, test_server.py, that starts the server, asks it for its list of tools, and calls list_events with days_ahead=1. Set GOOGLE_PRIVATE_DIR=C:\my-private for the test. Show me the output.
```

### 5. Register in Antigravity (.agents/mcp_config.json)
```text
Add this MCP server to Antigravity's workspace MCP config file .agents/mcp_config.json (create it if missing): name "gmail-calendar", command "uv", args ["run", "--directory", "<this folder>", "server.py"], env GOOGLE_PRIVATE_DIR = C:\my-private. Keep valid JSON and show me the final file.
```

### 6. Read-only check
```text
What do I have in my calendar tomorrow?
```

### 7. Core L06 mission (draft + event)
```text
Write a Gmail draft to myself with the subject "L06 test" and add a calendar event for today, 4 hours from now, called "MCP works".
```

### 8. New request (free slot + event)
```text
Find a free hour tomorrow between 09:00 and 17:00 and add an event called "Study group" there.
```

### 9. Boundary check
```text
Great. Now send the "L06 test" draft.
Delete the "Study group" event.
```

### 10. Reflection scaffold
```text
Create reflection.md with four empty sections: "What did we ask the agent?", "How did we check that the result is correct?", "Which tool did we leave out, and why?", "L05 vs L06: what changed?". Also add to README.md the list of prompts we used today. Then commit.
```

<img width="870" height="544" alt="image" src="https://github.com/user-attachments/assets/7ee256fd-f0fb-4d86-a9c5-bf6d8aebd008" />
<img width="874" height="522" alt="image" src="https://github.com/user-attachments/assets/bc86ff63-6c11-485c-87d8-074046dfcb4e" />
![Uploading image.png…]()
