# AI-agents-assignment3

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
