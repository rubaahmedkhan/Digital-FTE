# Silver Tier Testing Guide 🧪

**Date:** 2026-01-12
**Purpose:** Systematic testing of all Silver Tier components

---

## 🎯 Pre-Testing Checklist

Before we begin testing, ensure:

- [ ] Python virtual environment exists in `watchers/.venv`
- [ ] `.env` file configured in `watchers/` directory
- [ ] Gmail authentication token exists (`watchers/token.json`)
- [ ] Node.js installed (version 16+)
- [ ] All dependencies installed

---

## 📝 Testing Plan

### Phase 1: Environment & Dependencies ✅
- Verify Python environment
- Check installed packages
- Verify Node.js installation
- Test API keys

### Phase 2: Basic Watchers ✅
- Test Gmail watcher
- Test Filesystem watcher

### Phase 3: New Watchers 🆕
- Test WhatsApp watcher (first-time auth)
- Test LinkedIn watcher (first-time auth)

### Phase 4: Orchestrators 🆕
- Test Reasoning orchestrator
- Test Approval orchestrator
- Test LinkedIn post generator

### Phase 5: MCP Server 🆕
- Install MCP dependencies
- Test MCP server standalone
- Configure Claude Code integration

### Phase 6: Integration Testing 🔄
- Test end-to-end email workflow
- Test end-to-end LinkedIn workflow
- Test approval workflow

### Phase 7: Automation 🤖
- Test scheduled tasks
- Verify all watchers running together

---

## 🧪 Detailed Test Procedures

### Test 1: Environment Verification

**Check Python Environment:**
```bash
cd watchers
.venv\Scripts\python --version
.venv\Scripts\pip list
```

**Expected Output:**
- Python 3.9+
- Packages: google-generativeai, playwright, watchdog, etc.

**Check Node.js:**
```bash
node --version
npm --version
```

**Expected:** Node v16+ and npm v8+

**Check Environment Variables:**
```bash
cd watchers
type .env
```

**Should contain:**
- VAULT_PATH
- GEMINI_API_KEY
- Gmail paths

---

### Test 2: Gmail Watcher (Quick Test)

**Run for 1 cycle:**
```bash
cd watchers
.venv\Scripts\python gmail_watcher.py
```

**Press Ctrl+C after first check**

**Expected:**
- ✅ "Starting GmailWatcher"
- ✅ "Checking for new emails..."
- ✅ No errors
- ✅ Creates EMAIL_*.md files if unread emails exist

**Verify:**
- Check `AI_Employee_Vault/Needs_Action/` for new files

---

### Test 3: Filesystem Watcher (Quick Test)

**Terminal 1 - Start watcher:**
```bash
cd watchers
.venv\Scripts\python filesystem_watcher.py
```

**Terminal 2 - Drop test file:**
```bash
echo "Test file" > AI_Employee_Vault/Inbox/test_file.txt
```

**Expected:**
- ✅ Watcher detects file
- ✅ Creates metadata in Needs_Action/
- ✅ Logs activity

**Press Ctrl+C to stop**

---

### Test 4: LinkedIn Post Generator

**Generate a test post:**
```bash
cd watchers
.venv\Scripts\python linkedin_post_generator.py --topic "AI automation" --approve
```

**Expected:**
- ✅ Connects to Gemini API
- ✅ Generates LinkedIn post
- ✅ Creates file in `LinkedIn_Pending_Posts/`
- ✅ Post includes hashtags
- ✅ Status: approved

**Verify:**
- Check `AI_Employee_Vault/LinkedIn_Pending_Posts/` for POST_*.md file
- Review post content for quality

---

### Test 5: Reasoning Orchestrator

**Create sample action items first:**
```bash
# Create test email file
echo "---
type: email
from: test@example.com
priority: high
---

Test email for planning system" > AI_Employee_Vault/Needs_Action/TEST_EMAIL.md
```

**Run orchestrator:**
```bash
cd watchers
.venv\Scripts\python reasoning_orchestrator.py
```

**Expected:**
- ✅ Scans Needs_Action folder
- ✅ Analyzes items
- ✅ Generates PLAN_*.md in Plans/ folder
- ✅ Plan includes priorities and action items

**Verify:**
- Check `AI_Employee_Vault/Plans/` for new plan
- Review plan content for quality

---

### Test 6: Approval Orchestrator

**Create test approval:**
```bash
cd watchers
.venv\Scripts\python approval_orchestrator.py --create
```

**Expected:**
- ✅ Creates approval request in Pending_Approval/
- ✅ Includes expiration time
- ✅ Clear instructions

**Test approval flow:**
1. Move file to `Approved/` folder
2. Run orchestrator: `.venv\Scripts\python approval_orchestrator.py`
3. Check that file moves to `Done/` with COMPLETED_ prefix

**Test rejection flow:**
1. Create another approval
2. Move to `Rejected/` folder
3. Run orchestrator
4. Verify audit trail

---

### Test 7: WhatsApp Watcher (First-Time Setup)

**⚠️ Important: This requires QR code scan**

```bash
cd watchers
.venv\Scripts\python whatsapp_watcher.py
```

**Steps:**
1. Browser opens automatically
2. Navigate to WhatsApp Web
3. Scan QR code with phone
4. Wait for WhatsApp to load
5. Watcher starts monitoring

**Expected:**
- ✅ Browser opens (non-headless first time)
- ✅ QR code appears
- ✅ After scan, WhatsApp interface loads
- ✅ Session saved to `whatsapp_session/` folder
- ✅ Watcher scans for keywords

**To test message detection:**
- Send yourself a WhatsApp message with "urgent" keyword
- Watcher should create WHATSAPP_*.md in Needs_Action

**Press Ctrl+C to stop**

---

### Test 8: LinkedIn Watcher (First-Time Setup)

**⚠️ Important: This requires LinkedIn login**

```bash
cd watchers
.venv\Scripts\python linkedin_watcher.py
```

**Steps:**
1. Browser opens automatically
2. Log into LinkedIn if needed
3. Session saved automatically
4. Watcher starts monitoring

**Expected:**
- ✅ Browser opens to LinkedIn
- ✅ After login, session saved to `linkedin_session/`
- ✅ Watcher monitors notifications
- ✅ Checks for pending posts to publish

**To test posting:**
1. Ensure you have a POST_*.md file with `status: approved` in LinkedIn_Pending_Posts/
2. Watcher should detect and post it
3. Post moves to LinkedIn_Posted/ folder

**Press Ctrl+C to stop**

---

### Test 9: MCP Email Server

**Install dependencies:**
```bash
cd mcp-servers/email-server
npm install
```

**Test server standalone:**
```bash
npm start
```

**Expected:**
- ✅ "Email MCP Server running on stdio"
- ✅ No errors
- Server waits for MCP commands

**Press Ctrl+C to stop**

**Configure in Claude Code:**
1. Find your Claude Code config directory:
   - Windows: `%APPDATA%\Claude Code\`
   - Create `mcp.json` if doesn't exist

2. Add configuration (update paths):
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

3. Restart Claude Code

4. Test in Claude Code:
   - Open terminal in AI_Employee_Vault
   - Ask Claude: "Can you draft an email to test@example.com with subject 'Test' and body 'This is a test email'?"
   - Claude should use the email MCP server

---

### Test 10: All Watchers Together

**Start all services:**
```bash
start_all_watchers.bat
```

**Expected:**
- ✅ 5 separate windows open
- ✅ Each watcher initializes without errors
- ✅ Gmail Watcher running
- ✅ WhatsApp Watcher running
- ✅ LinkedIn Watcher running
- ✅ Filesystem Watcher running
- ✅ Approval Orchestrator running

**Monitor for 5 minutes:**
- Check each window for activity
- Look for any error messages
- Verify normal operation

**To stop:**
- Close each window or press Ctrl+C in each

---

### Test 11: Task Scheduler Setup

**Create scheduled tasks:**
```bash
setup_task_scheduler.bat
```

**Expected:**
- ✅ Creates 4 tasks in "AI_Employee" folder
- ✅ No permission errors

**Verify tasks created:**
```bash
schtasks /query /tn "AI_Employee\*" /fo LIST
```

**Should show:**
- Morning_Briefing
- LinkedIn_Daily_Post
- Approval_Checker
- Reasoning_Loop

**Manual test a task:**
```bash
schtasks /run /tn "AI_Employee\Reasoning_Loop"
```

**Check task history:**
- Open Task Scheduler GUI: `taskschd.msc`
- Navigate to Task Scheduler Library > AI_Employee
- Check "Last Run Result" for each task

---

### Test 12: Agent Skills with Claude Code

**Test in AI_Employee_Vault:**

1. **Process Emails:**
   - Ensure some EMAIL_*.md files exist in Needs_Action
   - Run: `/process-emails`
   - Verify Claude reads and processes emails

2. **Create Action Plan:**
   - Ensure items in Needs_Action
   - Run: `/create-action-plan`
   - Verify Plan.md is created in Plans/

3. **Manage LinkedIn:**
   - Run: `/manage-linkedin`
   - Claude should check LinkedIn activity and generate content ideas

4. **Process Approvals:**
   - Create approval request
   - Run: `/process-approvals`
   - Verify status report

5. **Update Dashboard:**
   - Run: `/update-dashboard`
   - Check Dashboard.md is updated with current stats

---

## 🐛 Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'playwright'"
**Solution:**
```bash
cd watchers
.venv\Scripts\pip install playwright google-generativeai
.venv\Scripts\python -m playwright install chromium
```

### Issue: "GEMINI_API_KEY not found"
**Solution:**
Add to `watchers/.env`:
```
GEMINI_API_KEY=your_key_here
```

### Issue: WhatsApp/LinkedIn session not saving
**Solution:**
- Check folder permissions
- Ensure session_path directories exist
- Try running with administrator privileges

### Issue: MCP server not found in Claude Code
**Solution:**
- Verify paths in mcp.json are absolute and correct
- Use double backslashes in Windows paths
- Restart Claude Code after configuration changes

### Issue: Task Scheduler tasks fail
**Solution:**
- Verify Python path is correct in batch scripts
- Test scripts manually first
- Check task history for specific error codes
- Ensure .venv exists

### Issue: Gmail token expired
**Solution:**
```bash
cd watchers
.venv\Scripts\python test_gmail_auth.py
```

---

## ✅ Test Results Checklist

Mark each test as you complete it:

**Phase 1: Environment**
- [ ] Python environment verified
- [ ] Node.js installed
- [ ] API keys configured

**Phase 2: Basic Watchers**
- [ ] Gmail watcher works
- [ ] Filesystem watcher works

**Phase 3: New Watchers**
- [ ] WhatsApp authenticated and working
- [ ] LinkedIn authenticated and working

**Phase 4: Orchestrators**
- [ ] LinkedIn posts generated
- [ ] Action plans created
- [ ] Approval workflow tested

**Phase 5: MCP Server**
- [ ] Dependencies installed
- [ ] Server runs without errors
- [ ] Claude Code configured

**Phase 6: Integration**
- [ ] End-to-end email workflow
- [ ] End-to-end LinkedIn workflow
- [ ] End-to-end approval workflow

**Phase 7: Automation**
- [ ] All watchers run together
- [ ] Task Scheduler configured
- [ ] Agent skills tested

---

## 📊 Success Criteria

**Silver Tier is fully operational when:**

✅ All 5 watchers run without errors
✅ WhatsApp and LinkedIn sessions authenticated
✅ LinkedIn posts generate and can be published
✅ Action plans create successfully
✅ Approval workflow functions end-to-end
✅ MCP email server responds to commands
✅ Scheduled tasks execute on schedule
✅ Agent skills work in Claude Code
✅ Dashboard updates with current status
✅ No critical errors in logs

---

## 🎉 Post-Testing

Once all tests pass:

1. **Review Dashboard:** Check `AI_Employee_Vault/Dashboard.md`
2. **Clean up test files:** Remove TEST_*.md files
3. **Set realistic schedules:** Adjust task scheduler times if needed
4. **Configure preferences:** Update Company_Handbook.md with your business info
5. **Start using it:** Let it run for 24 hours and observe

---

## 📞 Need Help?

If tests fail:
1. Check error messages carefully
2. Review logs in watcher windows
3. Verify all dependencies installed
4. Check file permissions
5. Try running components individually
6. Refer to SILVER_TIER_IMPLEMENTATION.md for detailed setup

---

**Testing started:** ___________
**Testing completed:** ___________
**Issues found:** ___________
**Status:** ___________

