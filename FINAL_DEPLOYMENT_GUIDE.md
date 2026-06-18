# InstaRoastBot Final Deployment Guide

This guide describes how to deploy, run, and monitor the autonomous Instagram AI Roasting Bot.

---

## Prerequisites

Before deploying the bot, make sure the following requirements are met on the host system:

1. **Python 3.8+**: Ensure Python is installed. Check with `python --version`.
2. **Google Chrome**: Google Chrome must be installed on the system (as Selenium uses it for browser automation).
3. **Instagram Credentials**: A secondary/test Instagram account is highly recommended (avoid using your main account to prevent rate-limiting or potential bans).
4. **Google Gemini API Key**: Obtain a free API key from the [Google AI Studio](https://aistudio.google.com/).

---

## Step-by-Step Deployment

### 1. Clone/Setup Workspace
Navigate to the project directory:
```powershell
cd c:\AntiGravity\InstaRoastBot
```

### 2. Configure Environment Variables
Copy the template configuration file to create `.env`:
```powershell
copy .env.example .env
```
Edit `.env` and fill in the required credentials:
```env
INSTAGRAM_USERNAME=your_username
INSTAGRAM_PASSWORD=your_password
GEMINI_API_KEY=your_gemini_api_key
DB_PATH=roaster.db
```

### 3. Install Dependencies
Install the required packages using pip:
```powershell
pip install -r requirements.txt
```

### 4. Run Pre-Deployment Check
Validate the project structure and components before running:
```powershell
python validate_structure.py
```
Ensure all structure validations pass.

### 5. Start the Bot
Execute the main entry script to start the polling loop:
```powershell
python main.py
```
On the first execution:
* Chrome will open to log in to Instagram.
* Once logged in, the session is saved to `session.json` to bypass credentials entry on subsequent runs.
* The SQLite database (`roaster.db`) is initialized automatically.

---

## Monitoring and Logs

The bot logs all actions to `roaster.log`. You can tail the logs in real-time to monitor incoming DMs and bot responses.

* **PowerShell (Windows)**:
  ```powershell
  Get-Content roaster.log -Wait
  ```
* **Command Prompt (Windows)**:
  ```cmd
  type roaster.log
  ```

---

## Troubleshooting

### Chrome or ChromeDriver Errors
If the bot fails to open Chrome or throws a WebDriver exception:
1. Ensure Google Chrome is fully updated to the latest version.
2. If `undetected_chromedriver` fails, the bot falls back to standard Chrome via `webdriver-manager` which downloads the matching driver version automatically.

### Session Expired or Challenge Verification
If Instagram detects suspicious activity or requires multi-factor authentication:
1. Delete `session.json` to force a clean login session.
2. Keep the Chrome browser visible during the first login to solve any security challenges (captchas/verification codes) manually.
