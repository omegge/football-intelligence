#!/usr/bin/env python3
"""
One-time sign-in. Run this ON YOUR OWN COMPUTER (not in the cloud session).
 
  pip install google-auth-oauthlib google-api-python-client
  python3 get_token.py client_secret.json
 
A browser window opens. Sign in with the Sinemastika Google account and,
when Google asks which account or channel to use, pick "Computed Science".
The script then prints which channel it got and writes token.json.
Keep token.json and client_secret.json private: never commit them to git.
"""
import json
import sys
 
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
 
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
EXPECTED_CHANNEL_ID = "UCn35zbzr_Bne-UIOHeDVbeQ"  # Computed Science
 
 
def main():
    secret = sys.argv[1] if len(sys.argv) > 1 else "client_secret.json"
    flow = InstalledAppFlow.from_client_secrets_file(secret, SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
 
    yt = build("youtube", "v3", credentials=creds)
    items = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not items:
        sys.exit("No channel found for this sign-in. Run again and pick the Computed Science channel.")
    ch = items[0]
    print(f"Signed in as channel: {ch['snippet']['title']} ({ch['id']})")
    if ch["id"] != EXPECTED_CHANNEL_ID:
        sys.exit("This is NOT Computed Science. Token not saved. Run again and choose the Computed Science channel.")
 
    with open("token.json", "w") as f:
        json.dump(
            {
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "refresh_token": creds.refresh_token,
                "token_uri": creds.token_uri,
                "channel_id": ch["id"],
            },
            f,
            indent=2,
        )
    print("Saved token.json. Add its three values as secrets in the cloud session:")
    print("  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN")
 
 
if __name__ == "__main__":
    main()
