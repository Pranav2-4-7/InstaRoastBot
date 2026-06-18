# 🚀 Project Roaster - Quick Start (5 Minutes)

## What Is This?

Project Roaster is an **AI-powered Instagram bot** that:
- Monitors your DM inbox
- Generates witty, sarcastic roasts using Google Gemini AI
- Sends replies automatically
- Remembers conversation history

**Key Feature:** Uses browser automation (Selenium) - bypasses all bot detection. Looks like a real person!

---

## 3-Step Setup

### Step 1: Install Dependencies (2 min)

```bash
cd c:\AntiGravity\InstaRoastBot
pip install -r requirements.txt
```

### Step 2: Configure Your Account (1 min)

Copy and edit `.env`:

```bash
copy .env.example .env
```

Open `.env` and fill in:

```
INSTAGRAM_USERNAME=your_insta_username
INSTAGRAM_PASSWORD=your_insta_password
GEMINI_API_KEY=your_gemini_api_key
DB_PATH=roaster.db
```

**Where to get Gemini API Key:**
1. Go to [ai.google.dev](https://ai.google.dev)
2. Click "Get API Key"
3. Create new API key (free tier available)
4. Copy and paste into `.env`

### Step 3: Run the Bot (2 min)

```bash
python main.py
```

**What happens:**
- Chrome browser opens automatically
- Bot logs into Instagram
- Navigates to DM inbox
- Starts monitoring for new messages
- Generates roasts and sends replies automatically

**To stop:** Press `Ctrl+C` in terminal

---

## That's It! ✅

The bot is now:
- ✅ Reading your DMs every 60-120 seconds
- ✅ Generating AI roasts for new messages
- ✅ Sending witty replies automatically
- ✅ Remembering conversation context
- ✅ Storing chat history for personalized responses

---

## How It Works (30 seconds)

```
Bot checks inbox → Finds new DM → Reads message
↓
Generates roast using Gemini AI → Simulates typing (2-5 sec)
↓
Sends reply → Records in database → Waits 60-120 sec
↓
Repeats...
```

---

## Monitor What's Happening

**Check logs in real-time:**

```bash
# PowerShell - live updates
Get-Content roaster.log -Wait

# Or just read current status
cat roaster.log
```

**You should see:**
```
INFO - Successfully logged in to Instagram
INFO - Poll cycle: fetched X new DMs
INFO - Processed DM from username
```

---

## Key Features

| Feature | Details |
|---------|---------|
| **Bot Detection Evasion** | Uses real browser, not API → Instagram sees real user |
| **Conversation Context** | Reads last 10 messages → generates contextual roasts |
| **Human-Like Behavior** | 60-120s polling intervals + 2-5s typing delays |
| **Persistent Storage** | SQLite database → remembers conversations |
| **Error Recovery** | Automatic retry + exponential backoff |
| **No Verification** | Browser automation bypasses security challenges |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Chrome not found | Install [Google Chrome](https://google.com/chrome) |
| Login failed | Verify username/password in `.env` |
| Message not sending | Restart bot: `python main.py` |
| Gemini API error | Get new key from [ai.google.dev](https://ai.google.dev) |
| Bot crashes | Check `roaster.log` for error details |

---

## File Structure

```
InstaRoastBot/
├── main.py                    ← Run this to start bot
├── .env                       ← Your credentials (keep secret!)
├── roaster.log               ← Check here for status
├── roaster.db               ← Chat history database
├── requirements.txt         ← Python dependencies
└── app/
    ├── instagram_client.py   ← Browser automation
    ├── ai_brain.py          ← Gemini AI integration
    ├── database.py          ← Chat history storage
    └── orchestrator.py      ← Main bot logic
```

---

## Next Steps

1. ✅ **Run the bot** - `python main.py`
2. 📱 **Send test DM** - Use another Instagram account to send a message
3. 📊 **Check logs** - Verify bot detected and processed your message
4. 🎉 **Enjoy roasts** - Bot generates witty replies automatically

---

## More Info

- 📖 **Full documentation:** Read `README.md`
- 🔧 **Advanced setup:** See `BROWSER_DEPLOYMENT_GUIDE.md`
- 🧪 **Run tests:** `python -m pytest tests/`
- 📋 **Implementation details:** Check `requirements.md` and `design.md`

---

**Questions?** Check `roaster.log` for error details or review documentation files.

**Ready to roast?** Run `python main.py` now! 🔥
