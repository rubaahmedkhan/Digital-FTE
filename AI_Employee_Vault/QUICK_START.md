# Quick Start Guide - AI Employee (Bronze Tier)

Welcome to your Personal AI Employee! This guide will help you get started with the Bronze Tier implementation.

## What You Have

✅ **Obsidian Vault Structure**
- `/Inbox` - Drop files here for processing
- `/Needs_Action` - AI creates action items here
- `/Done` - Completed items go here
- `/Pending_Approval` - Items requiring your approval

✅ **Core Documents**
- `Dashboard.md` - Your real-time status overview
- `Company_Handbook.md` - Rules and guidelines for the AI
- This guide (QUICK_START.md)

✅ **Watchers (in `../watchers/` folder)**
- `gmail_watcher.py` - Monitors Gmail for important emails
- `filesystem_watcher.py` - Monitors Inbox folder for new files

✅ **Agent Skills (in `.claude/` folder)**
- `process-emails.md` - Process email action items
- `update-dashboard.md` - Update the dashboard
- `daily-briefing.md` - Generate daily briefings

## Getting Started (First Time Setup)

### Step 1: Open Vault in Obsidian

1. Open Obsidian
2. Open this vault: `D:\DigitalEmploy\AI_Employee_Vault`
3. Open `Dashboard.md` in a tab
4. Pin it so it's always visible

### Step 2: Start a Watcher

Open a terminal in `D:\DigitalEmploy\watchers` and run:

**Option A: Gmail Watcher**
```bash
uv run gmail_watcher.py
```
- First time will open browser for Google OAuth
- Grant permissions (read-only Gmail access)
- Leave terminal window open (watcher runs continuously)

**Option B: File System Watcher**
```bash
uv run filesystem_watcher.py
```
- Monitors the Inbox folder for new files
- Leave terminal window open

### Step 3: Test the System

**Test Gmail Watcher:**
1. Send yourself an important email
2. Mark it as "important" in Gmail
3. Wait up to 2 minutes
4. Check `/Needs_Action` folder - you should see a new `EMAIL_*.md` file

**Test File Watcher:**
1. Drop any file into the `/Inbox` folder
2. Watch the watcher terminal - should show activity
3. Check `/Needs_Action` - you should see your file and a metadata `.md` file
4. Original file removed from Inbox

### Step 4: Process Items with Claude Code

Open Claude Code and navigate to this vault:
```bash
cd D:\DigitalEmploy\AI_Employee_Vault
```

Then ask Claude to process items:
```
Read the Needs_Action folder and process any emails
```

Or use a specific skill:
```
Use the process-emails skill to handle all pending emails
```

## Daily Workflow

### Morning
1. Open Obsidian vault
2. View `Dashboard.md` for overnight activity
3. Ask Claude: "Generate a daily briefing"
4. Review items in `/Pending_Approval`

### Throughout the Day
- Watchers continuously monitor Gmail and Inbox
- New action items appear in `/Needs_Action`
- Check Dashboard periodically

### Processing Items
- Use Claude Code to process action items
- Review drafts in `/Pending_Approval`
- Move approved items or delete rejected ones
- Claude will execute approved actions

### End of Day
- Review completed items in `/Done`
- Check Dashboard for tomorrow's priorities
- Ensure watchers are still running (or restart them)

## Common Commands for Claude Code

**Update Dashboard:**
```
Update the dashboard with current statistics
```

**Process Emails:**
```
Process all emails in Needs_Action folder
```

**Daily Briefing:**
```
Generate a daily briefing for today
```

**Check Status:**
```
Read the Dashboard and tell me what needs attention
```

**Process Everything:**
```
1. Update the dashboard
2. Process all items in Needs_Action
3. Tell me what requires my approval
```

## Understanding the Workflow

```
[Gmail/Files] → [Watchers] → [Needs_Action] → [Claude Processes] → [Pending_Approval] → [You Approve] → [Claude Acts] → [Done]
```

1. **Watchers** detect new emails or files
2. Create action items in `/Needs_Action`
3. **Claude Code** reads action items
4. Creates drafts/plans in `/Pending_Approval`
5. **You** review and approve/reject
6. **Claude Code** executes approved actions
7. Moves completed items to `/Done`

## Agent Skills

Your AI Employee has these capabilities:

**process-emails**: Reads emails from Needs_Action, drafts responses
**update-dashboard**: Refreshes Dashboard with current stats
**daily-briefing**: Generates comprehensive daily summary

To use a skill:
```
Use the [skill-name] skill
```

## Tips

- **Keep Watchers Running**: Use Task Scheduler (Windows) or cron (Mac/Linux) to auto-start watchers
- **Check Dashboard Daily**: It's your mission control
- **Review Company Handbook**: Customize rules to match your preferences
- **Approve Before Action**: AI never sends emails or makes payments without your approval
- **Pin Dashboard in Obsidian**: Always keep it visible

## Troubleshooting

**Watcher not detecting emails:**
- Ensure email is marked "important" in Gmail
- Check watcher terminal for errors
- Verify OAuth token is valid

**Files not appearing in Needs_Action:**
- Ensure watcher is running
- Check file permissions
- Look at watcher logs for errors

**Claude Code not finding files:**
- Ensure you're in the vault directory
- Check folder structure is intact
- Verify file paths are correct

## Next Steps (Beyond Bronze Tier)

Want to expand your AI Employee?

**Silver Tier:**
- Add WhatsApp watcher
- Implement MCP servers for actions
- Add scheduled reporting

**Gold Tier:**
- Bank transaction monitoring
- Automated invoicing
- Multi-platform integration

## Need Help?

- Check `Company_Handbook.md` for AI behavior rules
- Read watcher `README.md` in watchers folder
- Review the main `guide.md` for full documentation

---

**Remember:** Your AI Employee works 24/7, but always asks permission for important actions. You're in control!

🚀 Ready to put your business on autopilot!
