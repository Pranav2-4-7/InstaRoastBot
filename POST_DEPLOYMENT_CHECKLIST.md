# InstaRoastBot Post-Deployment Checklist

After running `python main.py` in the production environment, complete the following validation steps to ensure active operations:

---

## 1. Startup Checks
- [ ] **Process Starts**: Ensure the process is active and did not terminate immediately.
- [ ] **Chrome Launches**: Verify Chrome opens successfully (unless configured headless) and loads the Instagram login page.
- [ ] **Log File Creation**: Check that `roaster.log` is created in the project root.

---

## 2. Authentication Verification
- [ ] **Successful Authentication**: Open `roaster.log` and look for the log entry:
  `✓ Successfully logged in to Instagram`
- [ ] **Session Persistence**: Verify that `session.json` is created in the project root folder.
- [ ] **Navigation**: Look for the log entry:
  `Navigated to DMs inbox`

---

## 3. Active Loop Monitoring
- [ ] **Polling Delays**: Monitor logs and ensure the polling loop executes at randomized intervals between 60 and 120 seconds.
- [ ] **Database Initialization**: Ensure the SQLite database `roaster.db` has been created and initialized.

---

## 4. Live Message Processing (Dry Run)
- [ ] **DM Fetching**: Send a DM to the bot account from a separate test account. Check if it fetches the DM:
  `Poll cycle: fetched 1 new DMs`
- [ ] **AI Generation**: Verify Gemini responds with a roast message:
  `Roast generated successfully`
- [ ] **Response Sent**: Confirm the roast reply is successfully sent:
  `Processed DM from <username>`
- [ ] **Inbox Inspection**: Open the test account's inbox and verify the roast was received.
