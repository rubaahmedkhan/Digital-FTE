# Email MCP Server

MCP server for sending emails via Gmail API for the AI Employee system.

## Features

- **send_email**: Send emails directly via Gmail
- **draft_email**: Create email drafts for review before sending

## Setup

### 1. Install Dependencies

```bash
cd mcp-servers/email-server
npm install
```

### 2. Configure Credentials

This server uses the same Gmail credentials from the watchers setup:
- `client_secret_*.json` - Gmail OAuth credentials
- `token.json` - OAuth token from authentication

### 3. Configure Claude Code

Add to your Claude Code MCP configuration file:

**Windows:** `%APPDATA%\Claude Code\mcp.json`
**Mac/Linux:** `~/.config/claude-code/mcp.json`

```json
{
  "mcpServers": {
    "email": {
      "command": "node",
      "args": ["D:\\DigitalEmploy\\mcp-servers\\email-server\\index.js"],
      "env": {
        "GMAIL_TOKEN_PATH": "D:\\DigitalEmploy\\watchers\\token.json",
        "GMAIL_CREDENTIALS_PATH": "D:\\DigitalEmploy\\client_secret_483756140400-8ivo73bj3veeft4qije6n6ti4r1ft86b.apps.googleusercontent.com.json"
      }
    }
  }
}
```

**Important:** Update the paths to match your actual installation directory!

### 4. Test the Server

```bash
npm start
```

The server runs on stdio and communicates with Claude Code via the MCP protocol.

## Usage with Claude Code

Once configured, Claude Code can use these tools:

### Send an Email

```
Can you send an email to john@example.com with subject "Meeting Tomorrow" and body "Hi John, just confirming our 2pm meeting tomorrow."
```

### Create a Draft

```
Can you draft an email to sarah@example.com about the Q1 results? Don't send it yet.
```

## Human-in-the-Loop

For sensitive emails, the AI Employee should:
1. Create a draft first using `draft_email`
2. Create an approval request in `Pending_Approval/`
3. Only send after human approval

## Security Notes

- Uses OAuth 2.0 for Gmail authentication
- Token is stored locally and encrypted by Google
- All emails sent from your Gmail account
- Review all emails before enabling auto-send

## Troubleshooting

### Error: "Token not found"
Run the Gmail watcher once to authenticate and generate token.json

### Error: "Credentials not found"
Ensure client_secret_*.json is in the project root directory

### Claude Code can't find the server
Check that paths in mcp.json match your installation directory
