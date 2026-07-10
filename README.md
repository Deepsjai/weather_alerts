# Metro Atlanta Weather Alerts → Telegram

Checks NWS active alerts for Georgia once a day, filters to metro Atlanta
counties, and sends a Telegram message only if something is active.

## Setup

1. **Create a repo** (or add this to an existing one) with this structure:
   ```
   your-repo/
     check_alerts.py
     .github/
       workflows/
         weather-alerts.yml
   ```
   Note: `weather-alerts.yml` must live at `.github/workflows/weather-alerts.yml`
   for GitHub Actions to pick it up.

2. **Create a Telegram bot**
   - Message `@BotFather` on Telegram
   - Send `/newbot` and follow the prompts
   - Save the bot token it gives you

3. **Get your chat ID**
   - Send any message to your new bot
   - Visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` in a browser
   - Find `"chat":{"id": ...}` in the response — that's your chat ID

4. **Add GitHub Secrets**
   - In your repo: Settings → Secrets and variables → Actions → New repository secret
   - Add `TELEGRAM_BOT_TOKEN`
   - Add `TELEGRAM_CHAT_ID`

5. **Push the code** — the workflow runs automatically at 7:00 AM ET daily,
   and you can also trigger it manually from the Actions tab
   ("Run workflow" button) to test it immediately.

## Customizing

- **Counties covered**: edit the `METRO_ATLANTA_COUNTIES` set in
  `check_alerts.py`.
- **Schedule**: edit the `cron` line in `weather-alerts.yml`. Cron times are
  in UTC — subtract 4 hours for EDT (summer) or 5 for EST (winter).
- **Statewide instead of metro-only**: skip the `is_metro_atlanta` filter
  and send all alerts from the `alerts` list directly.

## Testing locally

```bash
export TELEGRAM_BOT_TOKEN="your-token"
export TELEGRAM_CHAT_ID="your-chat-id"
pip install requests
python check_alerts.py
```
