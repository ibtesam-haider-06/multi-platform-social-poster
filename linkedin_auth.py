"""One-time helper: gets a LinkedIn access token + your person ID.
Set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET in .env first, and add
http://localhost:8765/callback as an Authorized redirect URL in your LinkedIn app."""
import http.server
import urllib.parse
import webbrowser
from pathlib import Path

import requests
from dotenv import dotenv_values, set_key

ENV = Path(__file__).parent / ".env"
cfg = dotenv_values(ENV)
REDIRECT = "http://localhost:8765/callback"
code = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        code.update(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query))
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Done - you can close this tab.")

    def log_message(self, *a):
        pass


url = "https://www.linkedin.com/oauth/v2/authorization?" + urllib.parse.urlencode({
    "response_type": "code", "client_id": cfg["LINKEDIN_CLIENT_ID"], "redirect_uri": REDIRECT,
    "scope": "openid profile w_member_social"})
print("Opening browser to sign in to LinkedIn...")
webbrowser.open(url)
http.server.HTTPServer(("localhost", 8765), H).handle_request()

tok = requests.post("https://www.linkedin.com/oauth/v2/accessToken", data={
    "grant_type": "authorization_code", "code": code["code"][0], "redirect_uri": REDIRECT,
    "client_id": cfg["LINKEDIN_CLIENT_ID"], "client_secret": cfg["LINKEDIN_CLIENT_SECRET"]}).json()
token = tok["access_token"]
sub = requests.get("https://api.linkedin.com/v2/userinfo", headers={"Authorization": f"Bearer {token}"}).json()["sub"]
set_key(str(ENV), "LINKEDIN_TOKEN", token)
set_key(str(ENV), "LINKEDIN_PERSON_ID", sub)
print(f"Saved LinkedIn token (valid ~{tok.get('expires_in', 0)//86400} days) and person ID to .env")
