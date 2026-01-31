# Automated Email Response System Setup

This guide will help you set up the fully automated email response system where Claude Code automatically drafts responses to your emails.

## Quick Start

### 1. Get Your Anthropic API Key

1. Go to [Anthropic Console](https://console.anthropic.com/settings/keys)
2. Sign in or create an account
3. Create a new API key
4. Copy the API key

### 2. Set Up API Key

**Option A: Using Environment Variable (Recommended)**

1. Press `Win + R`, type `sysdm.cpl`, press Enter
2. Go to "Advanced" tab → "Environment Variables"
3. Under "User variables", click "New"
4. Variable name: `ANTHROPIC_API_KEY`
5. Variable value: Paste your API key
6. Click OK on all windows
7. **IMPORTANT:** Restart any open command prompts for changes to take effect

**Option B: Using .env file**

1. Create a file named `.env` in the `watchers` folder
2. Add this line:
   ```
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```
3. Save the file

### 3. Start the System

Simply run:
```batch
start_watchers.bat
```

This will open 4 windows:
1. **Gmail Watcher** - Monitors your important Gmail emails
2. **File System Watcher** - Monitors the Inbox folder for new files
3. **Claude Code Notifier** - Sends desktop notifications for new items
4. **Claude Code Auto Responder** - Automatically drafts email responses using AI

## How It Works

### Automatic Email Processing

1. Gmail Watcher finds important emails → saves to `Needs_Action` folder
2. Auto Responder detects new email → processes automatically
3. Claude AI reads the email and drafts a response
4. Draft response saved to `Pending_Approval` folder
5. You get a desktop notification
6. You review and approve/edit the draft
7. Send the email manually after review

### What Gets Processed

- **Automatically processed:** First 2 unprocessed emails in `Needs_Action` folder
- **When:** On startup + whenever new emails arrive
- **Where drafts go:** `AI_Employee_Vault/Pending_Approval/`

## Folder Structure

```
AI_Employee_Vault/
├── Inbox/                  # Drop files here
├── Needs_Action/           # Emails & files needing attention
├── Pending_Approval/       # AI-drafted responses (NEW!)
└── Done/                   # Completed items
```

## Example Workflow

1. You receive an important email
2. Gmail Watcher creates `EMAIL_20260111_123456_abc123.md` in `Needs_Action`
3. Desktop notification: "📧 New Email - Action Required"
4. Auto Responder automatically:
   - Reads the email
   - Analyzes the content
   - Drafts a professional response
   - Saves `DRAFT_RESPONSE_20260111_123500_abc123.md` in `Pending_Approval`
5. You open the draft, review it, make any edits
6. Copy the response and send the email
7. Mark as completed

## Testing the System

### Test Email Processing

1. Make sure `start_watchers.bat` is running
2. Check that you have emails in `Needs_Action` folder
3. Watch the "Claude Code - Auto Responder" window
4. You should see:
   - "Processing existing emails on startup..."
   - "Generating response with Claude..."
   - "Draft saved: DRAFT_RESPONSE_..."
5. Check `Pending_Approval` folder for the drafts

### Manual Test

You can manually process emails anytime:

```batch
cd watchers
uv run email_processor.py
```

This will process the 2 most recent emails immediately.

## Troubleshooting

### "ANTHROPIC_API_KEY environment variable not set"

- Make sure you set the API key (see Step 2 above)
- If using environment variable, restart your command prompt
- If using .env file, make sure it's in the `watchers` folder

### No emails being processed

- Check that emails exist in `Needs_Action` folder
- Check that email files start with `EMAIL_`
- Look at the Auto Responder window for error messages

### Drafts not being created

- Check `Pending_Approval` folder exists
- Check the Auto Responder logs for errors
- Verify your API key is valid

## Customization

### Change number of emails processed

Edit `auto_email_responder.py` line where it says:
```python
processor.process_emails(limit=2)
```

Change `limit=2` to process more or fewer emails.

### Modify response style

Edit `email_processor.py` and customize the prompt in the `generate_response` method.

## Cost Information

- Using Claude Sonnet 4 model
- Approximately $0.003 per email (3 tokens per email response)
- Processing 100 emails per month ≈ $0.30
- Very affordable for automated assistance

## Security Notes

- API key grants access to your Anthropic account
- Keep your API key secret
- Never commit `.env` file to version control
- Monitor your API usage at [Anthropic Console](https://console.anthropic.com/)

## Support

If you encounter issues:
1. Check the watcher window logs
2. Verify API key is set correctly
3. Ensure all dependencies are installed (`uv sync`)
4. Check that folders have proper permissions

## What's Next

Consider expanding the system:
- Process different types of emails differently
- Add email categorization
- Implement automatic sending (with approval)
- Add email threading/conversation tracking
- Integrate with other services (WhatsApp, SMS, etc.)
