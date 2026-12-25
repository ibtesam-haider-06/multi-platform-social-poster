# Social Poster — setup

One command posts the same caption + image to Facebook, Instagram, Threads, X and LinkedIn.

```
pip install -r requirements.txt
copy .env.example .env
```

Set up each platform once (any you skip are just skipped when posting).

## 1. Facebook + Instagram (Meta)
Requirements: a **Facebook Page**, and your Instagram switched to a **Business or Creator** account and **linked to that Page** (Instagram app → Settings → Account type / Linked accounts).

1. Go to developers.facebook.com → **Create App** → type "Business". Copy App ID + App Secret into `.env` (`META_APP_ID`, `META_APP_SECRET`).
2. Add the **Instagram** product (Instagram API with Facebook Login).
3. Open **Tools → Graph API Explorer**, pick your app, add permissions:
   `pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic, instagram_content_publish, business_management` → **Generate Access Token**. Paste it as `META_USER_TOKEN`.
4. Run `python meta_ids.py` — it saves a non-expiring Page token, Page ID and Instagram ID.

## 2. Threads
1. In the same (or a new) Meta app, add the **Threads API** use case. Permissions: `threads_basic, threads_content_publish`.
2. Under Threads → Roles, add your Threads account as a tester and accept the invite (Threads app → Settings → Account → Website permissions).
3. Generate a user token from the Threads use case "Access token" tool (or Graph API Explorer with `graph.threads.net`), then exchange for a 60‑day long-lived token.
4. Get your ID: open `https://graph.threads.net/v1.0/me?access_token=YOUR_TOKEN` → put `id` in `THREADS_USER_ID`, token in `THREADS_TOKEN`.

## 3. X (Twitter)
1. developer.x.com → create a Project + App. Posting needs API access on your plan (check current pricing on the developer portal).
2. App settings → **User authentication** → permissions **Read and write**.
3. Keys and tokens → copy API Key/Secret and **generate Access Token/Secret** (generate *after* setting Read+Write) into `.env`.

## 4. LinkedIn
1. linkedin.com/developers → **Create app** (needs a LinkedIn Company Page to associate; any page you own works).
2. Products tab → add **Share on LinkedIn** and **Sign In with LinkedIn using OpenID Connect**.
3. Auth tab → add redirect URL `http://localhost:8765/callback`. Copy Client ID/Secret to `.env`.
4. Run `python linkedin_auth.py` and sign in. Token lasts ~60 days — rerun when it expires.

## Posting
```
python post.py "Your caption" --image D:\path\photo.jpg --dry-run   # check
python post.py "Your caption" --image D:\path\photo.jpg             # post
python post.py --caption-file caption.txt --image photo.jpg --only linkedin,facebook
```
- X only allows 280 characters; longer captions skip X (use `--skip x` or shorten).
- Instagram needs an image; text-only posts go to the others.
- Every run is logged to `post_log.jsonl`.
- Images only for now (JPG/PNG). Videos/carousels not supported yet.


