# Silver Tier Testing - Quick Start Guide 🚀

**Status:** Ready to test
**Date:** 2026-01-12

---

## 🎯 Quick Testing Steps

### Step 1: Install Dependencies (5 minutes)

Run this command:
```bash
install_silver_tier_deps.bat
```

This installs:
- ✅ Watchdog (file monitoring)
- ✅ Playwright (browser automation)
- ✅ Chromium browser
- ✅ MCP email server dependencies

---

### Step 2: Test Individual Components (15 minutes)

Run this command:
```bash
test_single_watcher.bat
```

**Recommended Testing Order:**

1. **Option 9: Create Test Data** (1 minute)
   - Creates sample files in Needs_Action folder
   - No setup required

2. **Option 5: LinkedIn Post Generator** (2 minutes)
   - Tests AI post generation
   - No browser needed
   - Check: `LinkedIn_Pending_Posts/` for generated post

3. **Option 6: Reasoning Orchestrator** (2 minutes)
   - Tests action plan creation
   - Uses test data from step 1
   - Check: `Plans/` folder for PLAN_*.md

4. **Option 7: Create Test Approval** (1 minute)
   - Tests approval request creation
   - Check: `Pending_Approval/` folder

5. **Option 1: Gmail Watcher** (2 minutes)
   - Tests email monitoring
   - Uses existing Gmail auth from Bronze tier
   - Press Ctrl+C after first check

6. **Option 2: Filesystem Watcher** (2 minutes)
   - Tests file drop monitoring
   - Drop file in `Inbox/` while running
   - Press Ctrl+C to stop

---

### Step 3: Browser-Based Watchers (10 minutes)

**⚠️ These require first-time authentication:**

#### Option 3: WhatsApp Watcher
```bash
# Run from test menu or directly:
cd watchers
python whatsapp_watcher.py
```

**First time:**
1. Browser opens to WhatsApp Web
2. Scan QR code with your phone
3. Wait for WhatsApp to load
4. Session saved automatically
5. Press Ctrl+C to stop

**Subsequent runs:** No QR code needed!

#### Option 4: LinkedIn Watcher
```bash
# Run from test menu or directly:
cd watchers
python linkedin_watcher.py
```

**First time:**
1. Browser opens to LinkedIn
2. Log in with your credentials
3. Session saved automatically
4. Press Ctrl+C to stop

**Subsequent runs:** No login needed!

---

### Step 4: Test MCP Email Server (5 minutes)

#### Install Dependencies:
```bash
cd mcp-servers/email-server
npm install
```

#### Test Server:
```bash
# Option 8 in test menu or:
cd mcp-servers/email-server
node index.js
```

**Expected output:**
```
Email MCP Server running on stdio
```

Press Ctrl+C to stop.

#### Configure in Claude Code:

1. **Find config location:**
   - Windows: `%APPDATA%\Claude Code\mcp.json`
   - Create file if doesn't exist

2. **Add this configuration:**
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

3. **Update paths** to match your installation
4. **Restart Claude Code**

---

### Step 5: Test All Together (5 minutes)

```bash
start_all_watchers.bat
```

**Expected:** 5 windows open, each running a watcher:
- 📧 Gmail Watcher
- 💬 WhatsApp Watcher
- 📊 LinkedIn Watcher
- 📁 Filesystem Watcher
- ✅ Approval Orchestrator

**Let run for 2-3 minutes, then close all windows.**

---

### Step 6: Setup Automation (2 minutes)

```bash
setup_task_scheduler.bat
```

Creates scheduled tasks:
- ☀️ Morning Briefing (8:00 AM daily)
- 📊 LinkedIn Post (10:00 AM weekdays)
- ✅ Approval Check (every 30 min)
- 🧠 Reasoning Loop (every 2 hours)

**Verify:**
```bash
schtasks /query /tn "AI_Employee\*"
```

---

## 📋 Quick Test Checklist

Use this checklist while testing:

**Phase 1: Setup**
- [ ] Run `install_silver_tier_deps.bat`
- [ ] Dependencies installed without errors
- [ ] Chromium browser downloaded

**Phase 2: Basic Tests**
- [ ] Test data created successfully
- [ ] LinkedIn post generated
- [ ] Action plan created
- [ ] Approval request created
- [ ] Gmail watcher runs without errors
- [ ] Filesystem watcher detects files

**Phase 3: Browser Auth**
- [ ] WhatsApp QR scanned and session saved
- [ ] LinkedIn logged in and session saved
- [ ] WhatsApp runs on second attempt (no QR)
- [ ] LinkedIn runs on second attempt (no login)

**Phase 4: MCP Server**
- [ ] npm dependencies installed
- [ ] Server starts without errors
- [ ] Claude Code configured
- [ ] Can draft email via Claude

**Phase 5: Integration**
- [ ] All 5 watchers start together
- [ ] No errors in any window
- [ ] Watchers detect activity
- [ ] Clean shutdown with Ctrl+C

**Phase 6: Automation**
- [ ] Task Scheduler tasks created
- [ ] Tasks visible in Task Scheduler GUI
- [ ] Manual task run works

---

## 🐛 Common Issues

### "playwright not found"
```bash
cd watchers
python -m pip install playwright
python -m playwright install chromium
```

### "watchdog not found"
```bash
cd watchers
python -m pip install watchdog
```

### "GEMINI_API_KEY not found"
Check `watchers/.env` file - should have your API key

### WhatsApp/LinkedIn won't load
- Check internet connection
- Try with headless=False in the code (default for first run)
- Clear session folder and retry
- Verify you can access the sites in regular browser

### MCP server "cannot find module"
```bash
cd mcp-servers/email-server
npm install
```

### Task Scheduler fails
- Verify Python path in batch files
- Test script manually first
- Check Task Scheduler event logs

---

## ✅ Success Criteria

**You're ready to go when:**

1. ✅ All individual watchers run without errors
2. ✅ WhatsApp and LinkedIn authenticated and sessions saved
3. ✅ LinkedIn posts generate with AI
4. ✅ Action plans created from test data
5. ✅ Approval workflow tested (create → approve → done)
6. ✅ MCP email server starts and runs
7. ✅ All watchers run together successfully
8. ✅ Scheduled tasks created in Task Scheduler

---

## 🎉 Next Steps After Testing

Once all tests pass:

1. **Clean up test data:**
   - Delete TEST_*.md files from Needs_Action
   - Delete test plans and approvals

2. **Start using it:**
   ```bash
   start_all_watchers.bat
   ```

3. **Let it run for 24 hours** and observe behavior

4. **Customize settings:**
   - Update Company_Handbook.md with your business info
   - Adjust watcher intervals if needed
   - Customize Task Scheduler times

5. **Try agent skills in Claude Code:**
   - `/process-emails`
   - `/create-action-plan`
   - `/manage-linkedin`

---

## 📊 Testing Timeline

**Estimated total time: 40-50 minutes**

- Step 1 (Install): 5 minutes
- Step 2 (Individual tests): 15 minutes
- Step 3 (Browser auth): 10 minutes
- Step 4 (MCP): 5 minutes
- Step 5 (All together): 5 minutes
- Step 6 (Automation): 2 minutes
- Buffer for issues: 10 minutes

---

## 📞 Help Resources

- **Full testing guide:** `TEST_SILVER_TIER.md`
- **Implementation guide:** `SILVER_TIER_IMPLEMENTATION.md`
- **Dashboard:** `AI_Employee_Vault/Dashboard.md`
- **Hackathon guide:** `guide.md`

---

**Happy Testing! 🚀**

*Remember: The first run of WhatsApp and LinkedIn watchers requires browser authentication. After that, it's fully automated!*
