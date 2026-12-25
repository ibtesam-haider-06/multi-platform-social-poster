"""One-time helper: turn a short-lived Meta user token into a never-expiring
Page token and find your Page ID + Instagram business account ID.
Put META_APP_ID, META_APP_SECRET and META_USER_TOKEN (from Graph API Explorer) in .env first."""
from pathlib import Path

import requests
from dotenv import dotenv_values, set_key

ENV = Path(__file__).parent / ".env"
c = dotenv_values(ENV)
G = "https://graph.facebook.com/v21.0"

long_user = requests.get(f"{G}/oauth/access_token", params={
    "grant_type": "fb_exchange_token", "client_id": c["META_APP_ID"],
    "client_secret": c["META_APP_SECRET"], "fb_exchange_token": c["META_USER_TOKEN"]}).json()["access_token"]
pages = requests.get(f"{G}/me/accounts", params={"access_token": long_user,
                                                  "fields": "id,name,access_token,instagram_business_account"}).json()["data"]
for i, p in enumerate(pages):
    print(i, p["name"], "| IG linked" if p.get("instagram_business_account") else "| no IG linked")
p = pages[int(input("Which page number? ")) if len(pages) > 1 else 0]
set_key(str(ENV), "FB_PAGE_ID", p["id"])
set_key(str(ENV), "FB_PAGE_TOKEN", p["access_token"])
if p.get("instagram_business_account"):
    set_key(str(ENV), "IG_USER_ID", p["instagram_business_account"]["id"])
print("Saved FB_PAGE_ID, FB_PAGE_TOKEN" + (", IG_USER_ID" if p.get("instagram_business_account") else "") + " to .env")
