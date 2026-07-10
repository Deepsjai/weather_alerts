"""
Metro Atlanta Weather Alerts -> Telegram

Checks the National Weather Service active alerts feed for Georgia,
filters down to metro Atlanta counties, and sends a Telegram message
if any alerts are active. Sends nothing if there's nothing to report,
so you don't get spammed daily.

Env vars required (set as GitHub Actions secrets):
  TELEGRAM_BOT_TOKEN
  TELEGRAM_CHAT_ID
"""

import os
import sys
import requests

# Counties considered "metro Atlanta" for this script.
# Edit this list to add/remove counties as you like.
METRO_ATLANTA_COUNTIES = {
    "Fulton",
    "DeKalb",
    "Cobb",
    "Gwinnett",
    "Clayton",
    "Cherokee",
    "Forsyth",
    "Henry",
    "Douglas",
    "Fayette",
    "Rockdale",
    "Coweta",
    "Paulding",
    "Newton",
    "Barrow",
    "Walton",
    "Spalding",
}

NWS_URL = "https://api.weather.gov/alerts/active?area=GA"
NWS_HEADERS = {
    # NWS API asks for a descriptive User-Agent with contact info
    "User-Agent": "metro-atlanta-weather-alerts (personal script)",
    "Accept": "application/geo+json",
}


def fetch_georgia_alerts():
    resp = requests.get(NWS_URL, headers=NWS_HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.json().get("features", [])


def is_metro_atlanta(alert_props):
    area_desc = alert_props.get("areaDesc", "")
    # areaDesc is a semicolon-separated list of county/zone names
    areas = [a.strip() for a in area_desc.split(";")]
    for area in areas:
        # area names sometimes come as "Fulton" or "Fulton, GA" etc.
        county_name = area.split(",")[0].strip()
        if county_name in METRO_ATLANTA_COUNTIES:
            return True
    return False


def format_alert(alert_props):
    event = alert_props.get("event", "Alert")
    severity = alert_props.get("severity", "Unknown")
    headline = alert_props.get("headline", "")
    areas = alert_props.get("areaDesc", "")
    expires = alert_props.get("expires", "")

    lines = [f"⚠️ {event} ({severity})"]
    if headline:
        lines.append(headline)
    lines.append(f"Areas: {areas}")
    if expires:
        lines.append(f"Expires: {expires}")
    return "\n".join(lines)


def send_telegram_message(text):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    resp = requests.post(
        url,
        json={
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": True,
        },
        timeout=30,
    )
    resp.raise_for_status()


def main():
    try:
        alerts = fetch_georgia_alerts()
    except requests.RequestException as e:
        print(f"Failed to fetch NWS alerts: {e}", file=sys.stderr)
        sys.exit(1)

    metro_alerts = [a for a in alerts if is_metro_atlanta(a.get("properties", {}))]

    if not metro_alerts:
        print("No active alerts for metro Atlanta counties. Nothing sent.")
        return

    messages = [format_alert(a["properties"]) for a in metro_alerts]
    full_message = "🌩️ Metro Atlanta Weather Alerts\n\n" + "\n\n".join(messages)

    # Telegram messages have a 4096 char limit; truncate defensively
    if len(full_message) > 4000:
        full_message = full_message[:3990] + "\n…(truncated)"

    try:
        send_telegram_message(full_message)
        print(f"Sent {len(metro_alerts)} alert(s) to Telegram.")
    except requests.RequestException as e:
        print(f"Failed to send Telegram message: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
