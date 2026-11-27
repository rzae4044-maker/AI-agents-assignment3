## What did we ask the agent?

Built the gmail-calendar FastMCP server, registered it in agy, created a draft and calendar events, found a free slot, and tested send/delete boundaries.

## How did we check that the result is correct?

— Checked tool outputs, verified /mcp connection and 6 tools, inspected Gmail Drafts and Google Calendar in the UI, and confirmed no secret files or .venv were staged in Git.



## Which tool did we leave out, and why?

Left out sending emails and deleting emails/events so the agent cannot take irreversible or external actions without human review.

## L05 vs L06: what changed?

L05 used a fixed main.py script for one workflow, whereas L06 exposes reusable MCP tools so the agent can pick and combine tools dynamically for new requests.



