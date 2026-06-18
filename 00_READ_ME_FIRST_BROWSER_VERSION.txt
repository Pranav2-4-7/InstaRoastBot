╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║             PROJECT ROASTER - BROWSER AUTOMATION VERSION ✅               ║
║                                                                            ║
║         AI-Powered Instagram Roast Bot with Selenium Automation            ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  WHAT IS THIS?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Project Roaster is an intelligent Instagram bot that:

  ✅ Opens a real Chrome browser
  ✅ Logs into your Instagram account
  ✅ Monitors your DM inbox for new messages
  ✅ Generates witty AI-powered roasts (Google Gemini)
  ✅ Sends replies automatically
  ✅ Remembers conversation context
  ✅ Looks like a real human user (no bot detection)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  KEY DIFFERENCE FROM API VERSION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OLD WAY (instagrapi):
  ❌ Used Instagram private API
  ❌ Instagram detected it as bot
  ❌ Verification challenges required
  ❌ Account flagged/restricted
  ❌ Eventually stopped working

NEW WAY (Selenium + Chrome):
  ✅ Uses real browser (looks human)
  ✅ No bot detection
  ✅ No verification challenges
  ✅ Safe account operation
  ✅ Works reliably

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  3-STEP SETUP (LITERALLY 3 COMMANDS)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 1: Install Dependencies (1 minute)
────────────────────────────────────────────────────────────────────────────
  cd c:\AntiGravity\InstaRoastBot
  pip install -r requirements.txt


STEP 2: Configure Credentials (1 minute)
────────────────────────────────────────────────────────────────────────────
  copy .env.example .env
  
  Then EDIT .env file with:
    INSTAGRAM_USERNAME=your_username
    INSTAGRAM_PASSWORD=your_password
    GEMINI_API_KEY=your_gemini_api_key
  
  Where to get Gemini API Key:
    → Visit: https://ai.google.dev
    → Click: "Get API Key"
    → Create: New API key (FREE)
    → Copy: Into .env


STEP 3: Run the Bot (1 minute)
────────────────────────────────────────────────────────────────────────────
  python main.py
  
  What happens:
    1. Chrome browser opens
    2. Logs into Instagram automatically
    3. Navigates to DM inbox
    4. Starts monitoring for messages
    5. Generates roasts and sends replies
    6. Continues until you press Ctrl+C

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  HOW IT WORKS (VISUAL FLOW)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  1. Bot Starts
     ↓
  2. Chrome Opens (real browser you can see)
     ↓
  3. Logs Into Instagram (your credentials)
     ↓
  4. Checks DM Inbox Every 60-120 Seconds (random delay)
     ↓
  5. Finds New Message? YES → Continue / NO → Wait for next check
     ↓
  6. Reads Message & Sender
     ↓
  7. Checks If Already Processed (prevent duplicates)
     ↓
  8. Stores Message in Database
     ↓
  9. Retrieves Previous Messages (for context)
     ↓
  10. Generates Roast Using Google Gemini AI
      ↓
  11. Simulates Typing (2-5 seconds, looks human)
      ↓
  12. Sends Reply Via Browser
      ↓
  13. Stores Response in Database
      ↓
  14. Repeat from Step 4

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  PREREQUISITES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ✅ Python 3.8 or higher
     → Check: python --version

  ✅ Google Chrome installed (not Edge/Firefox)
     → Get: https://google.com/chrome

  ✅ Instagram Account (any account, no restrictions)
     → Use: personal, test, or secondary account

  ✅ Google Gemini API Key (FREE, no credit card needed)
     → Get: https://ai.google.dev

  ✅ Internet Connection
     → For: Instagram login & Gemini API calls

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  WHAT HAPPENS WHEN YOU RUN python main.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Terminal Output                          Browser Activity
  ─────────────────────────────────────────────────────────────
  Bot starting...                          [Window opens]
  Initializing Selenium WebDriver...       [Chrome launches]
  Opening Instagram login page...          [instagram.com loads]
  Attempting login...                      [Enters username & password]
  Successfully logged in!                  [Redirects to DM inbox]
  Navigated to DM inbox                    [Inbox page displays]
  Bot started, entering polling loop       [Browser stays open]
  Poll cycle: fetched 0 new DMs            [Checks inbox]
  Poll cycle: fetched 1 new DMs            [Found new message!]
  Processed DM from @someone               [Sent roast reply]
  Poll cycle: fetched 0 new DMs            [Continues checking]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  MONITORING THE BOT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  View Logs (PowerShell) - RECOMMENDED
  ────────────────────────────────────────────────────────────────────────────
    Get-Content roaster.log -Wait
    
    Shows real-time updates as bot runs


  View Logs (Command Prompt)
  ────────────────────────────────────────────────────────────────────────────
    type roaster.log
    
    Shows current logs (one-time view)


  Logs Show:
    ✅ Bot startup and initialization
    ✅ Login success/failure
    ✅ DM polling (how many found)
    ✅ Messages processed (who sent them)
    ✅ Errors (if any occur)
    ❌ NO credentials logged (secure)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  STOPPING THE BOT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  In Terminal: Press Ctrl + C

  What Happens:
    1. Bot stops polling
    2. Browser closes gracefully
    3. Database saved
    4. Session saved (for faster next startup)
    5. Program exits

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  IMPORTANT: BROWSER STAYS OPEN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ⚠️  NORMAL BEHAVIOR (not a problem):
      - Chrome window opens automatically
      - Browser stays visible (shows what bot is doing)
      - You can see DM inbox and messages being read
      - Window can be minimized but not closed
      - Bot keeps running in background

  WHY?
      Browser automation requires real Chrome browser to:
      - Appear as human user (not API call)
      - Avoid Instagram bot detection
      - Bypass security verification

  CAN YOU CLOSE IT?
      ❌ NO - don't close browser manually
      ✅ YES - minimize it or move to background
      ✅ YES - stop bot with Ctrl+C (closes automatically)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  QUICK REFERENCE: COMMON COMMANDS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Install dependencies:
    pip install -r requirements.txt

  Configure (copy template):
    copy .env.example .env

  Run bot:
    python main.py

  Stop bot:
    Ctrl + C

  View logs (live):
    Get-Content roaster.log -Wait

  View logs (one-time):
    type roaster.log

  Run tests:
    python -m pytest tests/ -v

  Check Python version:
    python --version

  Check Chrome version:
    (Open Chrome → Menu → About)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  DOCUMENTATION FILES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  START WITH THESE (in order):
  ───────────────────────────
  1. START_HERE.md
     → 5-minute quick start
     → Essential info only
     → Recommended first read

  2. BROWSER_DEPLOYMENT_GUIDE.md
     → Detailed step-by-step
     → Troubleshooting section
     → Advanced customization

  REFERENCE DOCUMENTS:
  ───────────────────
  • QUICK_REFERENCE.md
    → Copy-paste commands
    → Common tasks
    → Quick lookup

  • README.md
    → Full documentation
    → Architecture details
    → All features explained

  • DEPLOYMENT_READY.txt
    → Summary of changes
    → Setup checklist
    → Next steps

  FOR UNDERSTANDING WHAT CHANGED:
  ──────────────────────────────
  • MIGRATION_API_TO_BROWSER.md
    → What changed from API version
    → Why the change
    → How to upgrade

  • BROWSER_AUTOMATION_IMPLEMENTATION.md
    → Technical details
    → Implementation summary
    → How browser automation works

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  TROUBLESHOOTING (QUICK FIXES)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Problem: "Chrome executable not found"
  Fix:     Install Google Chrome from google.com/chrome

  Problem: "Authentication failed"
  Fix:     Check .env has correct username/password
           Verify credentials match your Instagram account exactly

  Problem: "Failed to send DM"
  Fix:     Restart bot: python main.py
           Check roaster.log for details
           Ensure browser is still logged in

  Problem: "Gemini API error"
  Fix:     Get new API key from ai.google.dev
           Update GEMINI_API_KEY in .env
           Restart bot

  Problem: "Bot crashes randomly"
  Fix:     Check roaster.log for error message
           Reinstall dependencies: pip install -r requirements.txt --force-reinstall
           Try again: python main.py

  For more troubleshooting:
  → See BROWSER_DEPLOYMENT_GUIDE.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  PROJECT STRUCTURE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  InstaRoastBot/
  ├── main.py                          ← ENTRY POINT (run this)
  ├── requirements.txt                 ← Python dependencies
  ├── .env                             ← Your credentials (keep secret!)
  ├── .env.example                     ← Configuration template
  ├── roaster.db                       ← Chat history database
  ├── roaster.log                      ← Operation logs
  │
  ├── app/
  │   ├── instagram_client.py          ← Browser automation (REWRITTEN)
  │   ├── ai_brain.py                  ← Gemini AI integration
  │   ├── database.py                  ← SQLite chat storage
  │   └── orchestrator.py              ← Main loop (UPDATED)
  │
  ├── tests/
  │   └── (test files)                 ← Automated tests
  │
  └── docs/ (this directory)
      ├── START_HERE.md                ← Quick start
      ├── README.md                    ← Full docs
      ├── BROWSER_DEPLOYMENT_GUIDE.md  ← Detailed setup
      ├── QUICK_REFERENCE.md           ← Copy-paste commands
      ├── MIGRATION_API_TO_BROWSER.md  ← What changed
      └── (other guides)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  WHAT'S DIFFERENT (API vs BROWSER AUTOMATION)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  FEATURE              │ API (Old)  │ Browser (New)
  ─────────────────────┼────────────┼─────────────────
  Bot Detection        │ ❌ High    │ ✅ Low
  Verification Needed  │ ❌ Yes     │ ✅ No
  Account Safe         │ ❌ Risky   │ ✅ Safe
  Browser Required     │ ❌ No      │ ✅ Yes
  Memory Usage         │ ✅ ~100MB  │ ⚠️ ~400MB
  Speed                │ ✅ Fast    │ ⚠️ Slower
  Human-Like           │ ❌ API     │ ✅ Real UI
  Future-Proof         │ ❌ API can │ ✅ Web UI
                       │   break    │    stable
  Difficulty           │ ✅ Easy    │ ⚠️ Medium

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  SUMMARY: WHY BROWSER AUTOMATION IS BETTER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ✅ IT ACTUALLY WORKS (no bot detection, no verification)
  ✅ Safe for your account (normal user behavior)
  ✅ Reliable (uses official Instagram website)
  ✅ Future-proof (doesn't depend on private API)
  ✅ Simple setup (just username/password)

  Trade-off:
  ⚠️  Browser must stay open (but can be minimized)
  ⚠️  Uses more memory (~400MB vs ~100MB)
  ⚠️  Slightly slower (~3-10s vs ~1-3s)

  → Worth it because THE OLD WAY DOESN'T WORK ANYMORE!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  READY TO START?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Option A: QUICK START (recommended)
  ──────────────────────────────────
  1. Read: START_HERE.md (5 minutes)
  2. Run:  python main.py
  3. Done!

  Option B: DETAILED SETUP (more thorough)
  ─────────────────────────────────────────
  1. Read: BROWSER_DEPLOYMENT_GUIDE.md (15 minutes)
  2. Follow: All steps carefully
  3. Run:  python main.py

  Option C: UNDERSTAND CHANGES FIRST
  ──────────────────────────────────
  1. Read: MIGRATION_API_TO_BROWSER.md (10 minutes)
  2. Then: START_HERE.md (5 minutes)
  3. Run:  python main.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  THE 3-STEP PROCESS AGAIN (TL;DR)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Step 1:  pip install -r requirements.txt
  Step 2:  copy .env.example .env (then edit with your credentials)
  Step 3:  python main.py

  That's it! Browser opens, bot starts working.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  QUESTIONS?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Check:
  → roaster.log (error messages)
  → START_HERE.md (quick start)
  → BROWSER_DEPLOYMENT_GUIDE.md (detailed troubleshooting)
  → QUICK_REFERENCE.md (command reference)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ready? Next step: Read START_HERE.md for a 5-minute quick start!

Or just run: python main.py

🚀 Happy roasting!

═══════════════════════════════════════════════════════════════════════════════
