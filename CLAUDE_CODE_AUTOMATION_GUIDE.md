# Claude Code Automation Guide

## Complete Workflow Overview

Your AI Employee system now has **automatic Claude Code integration**. Here's how the complete workflow works:

```
┌─────────────────┐
│  WhatsApp/Email │
│   New Message   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ WhatsApp Watcher│
│  Detects urgent │
│    keywords     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Needs_Action   │
│     Folder      │◄──── New file created here
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Claude Code     │
│  Auto-Trigger   │◄──── Detects new file
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Opens Terminal │
│  Runs: ccr      │
│       restart   │
│  Runs: ccr code │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Claude Code    │
│  Activates      │
│  Thinks/Plans   │
│  Generates      │
│  Response       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Pending_Approval│
│     Folder      │◄──── Response draft saved
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  You Approve    │
│  (Move to       │
│   Approved)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Approval        │
│ Orchestrator    │
│ Sends Reply     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Done Folder   │
│  Task Complete  │
└─────────────────┘
```

## System Components

### 1. WhatsApp Watcher
- **File:** `watchers/whatsapp_watcher.py`
- **Purpose:** Monitors WhatsApp Web for urgent messages
- **Keywords:** urgent, asap, invoice, payment, help, important, emergency
- **Output:** Creates `WHATSAPP_*.md` files in Needs_Action

### 2. Claude Code Auto-Trigger
- **File:** `watchers/claude_code_trigger.py`
- **Purpose:** Automatically launches Claude Code when new items arrive
- **How it works:**
  - Monitors `Needs_Action` folder using watchdog
  - Detects new WhatsApp messages, emails, or files
  - Opens a new terminal window
  - Runs `ccr restart` and `ccr code` automatically
  - 10-second cooldown between triggers to prevent spam

### 3. Approval Orchestrator
- **File:** `watchers/approval_orchestrator.py`
- **Purpose:** Manages human approval workflow
- **Workflow:**
  - Monitors `Pending_Approval` folder
  - When you move file to `Approved` → Executes action
  - When you move file to `Rejected` → Logs rejection
  - Completed items move to `Done`

## How to Use

### Option 1: Start Everything (Recommended)

```batch
start_all_watchers_with_claude.bat
```

This starts:
- Gmail Watcher
- WhatsApp Watcher
- LinkedIn Watcher
- Filesystem Watcher
- Approval Orchestrator
- **Claude Code Auto-Trigger**

### Option 2: Start Just Claude Code Trigger

```batch
start_claude_code_trigger.bat
```

Use this if you only want automatic Claude Code activation without other watchers.

### Option 3: Manual Testing

To test the system:

1. Create a test file in Needs_Action:
   ```
   AI_Employee_Vault/Needs_Action/TEST_MESSAGE.md
   ```

2. Claude Code Auto-Trigger will detect it and launch automatically

3. Claude Code will open and you can process the file

## Folder Structure

```
AI_Employee_Vault/
├── Needs_Action/           ← New items arrive here
├── Pending_Approval/       ← Claude Code saves drafts here
├── Approved/               ← Move files here to approve
├── Rejected/               ← Move files here to reject
├── Done/                   ← Completed items archived here
├── Plans/                  ← Claude Code planning files
└── Dashboard.md            ← Status overview
```

## First-Time Setup

### 1. Start the Watchers

```batch
start_all_watchers_with_claude.bat
```

### 2. WhatsApp QR Code Scan
- Browser window will open to WhatsApp Web
- Scan QR code with your phone
- Session will be saved for next time

### 3. Watch for Triggers
- Send yourself a test WhatsApp with word "urgent"
- File will appear in Needs_Action
- Claude Code will auto-launch in ~10 seconds

## How Claude Code Processes Messages

When Claude Code launches, it will:

1. **Scan Needs_Action folder**
   - Read all WhatsApp messages
   - Read all emails
   - Understand context from Company_Handbook.md

2. **Think and Plan**
   - Analyze each message
   - Determine priority (urgent/high/medium/low)
   - Create action plan in Plans folder

3. **Generate Responses**
   - Draft appropriate replies
   - Follow your communication style from handbook
   - Save drafts to Pending_Approval

4. **Wait for Your Approval**
   - Review drafts in Pending_Approval
   - Move to Approved folder to send
   - Move to Rejected folder to cancel

5. **Execute and Archive**
   - Approval Orchestrator sends approved responses
   - Moves completed items to Done
   - Cleans up Needs_Action folder

## Customization

### Modify Auto-Trigger Cooldown

Edit `watchers/claude_code_trigger.py`:

```python
self.cooldown_seconds = 10  # Change this value
```

### Change Keywords for WhatsApp

Edit `watchers/whatsapp_watcher.py`:

```python
self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'important', 'emergency']
# Add your own keywords here
```

### Customize Claude Code Behavior

Create a file in `.claude/` folder with instructions:

```
.claude/process-whatsapp.md
.claude/process-email.md
```

Claude Code will read these and follow the instructions.

## Troubleshooting

### Claude Code doesn't launch automatically
1. Check if auto-trigger is running: Look for "Claude Code Auto-Trigger" window
2. Check cooldown: Wait 10 seconds between test files
3. Check file location: Files must be in `Needs_Action` root (not subdirectories)

### WhatsApp watcher not working
1. Ensure you scanned QR code on first run
2. Browser window must stay open (headless=False in code)
3. Check for Python errors in WhatsApp Watcher window

### Claude Code opens but doesn't process
1. Ensure `ccr` command is in your PATH
2. Check if Claude Code REST server is running
3. Review terminal output for errors

## Stopping the System

### Stop All Watchers
Close each watcher window individually, or press `Ctrl+C` in each terminal.

### Stop Just Auto-Trigger
Close the "Claude Code Auto-Trigger" window.

## Advanced: Task Scheduler Integration

To run watchers automatically on Windows startup:

1. Open Task Scheduler
2. Create new task
3. Trigger: "At startup"
4. Action: Run `start_all_watchers_with_claude.bat`
5. Settings: "Allow task to run on demand"

## Current Status

✅ WhatsApp Watcher - Started
✅ Claude Code Auto-Trigger - Created and ready
✅ Approval Orchestrator - Running
✅ Complete workflow - Configured

## Next Steps

1. **Test the system:** Send yourself a test WhatsApp with "urgent"
2. **Process existing items:** 118+ emails in Needs_Action waiting
3. **Customize responses:** Edit Company_Handbook.md with your style
4. **Monitor and refine:** Watch the workflow and adjust as needed

## Need Help?

- Check `watchers/` folder for all automation scripts
- Review `.claude/` folder for Claude Code instructions
- Read `SILVER_TIER_IMPLEMENTATION.md` for architecture details
- Check logs in each watcher terminal window

---

**Last Updated:** 2026-01-12
**System Status:** Active and Monitoring
**Next Review:** After first successful auto-trigger test
