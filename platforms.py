"""One function per platform. Each takes (cfg, caption, image_path, image_url) and returns a post id/URL."""
import mimetypes
import time

import requests
from requests_oauthlib import OAuth1

GRAPH = "https://graph.facebook.com/v21.0"
THREADS = "https://graph.threads.net/v1.0"


def _check(r):
    if r.status_code >= 400:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:400]}")
    return r.json() if r.content else {}


# ---------------- Facebook Page ----------------
def facebook(cfg, caption, image_path, image_url=None):
    page, token = cfg["FB_PAGE_ID"], cfg["FB_PAGE_TOKEN"]
    if image_path:
        with open(image_path, "rb") as f:
            r = requests.post(f"{GRAPH}/{page}/photos",
                              data={"caption": caption, "access_token": token},
                              files={"source": f})
        data = _check(r)
        return data.get("post_id") or data["id"]
    return _check(requests.post(f"{GRAPH}/{page}/feed",
                                data={"message": caption, "access_token": token}))["id"]


def public_image_url(cfg, image_path):
    """Instagram & Threads need a public image URL. Upload the photo to the
    Facebook Page *unpublished* (not visible on the page) and use Meta's CDN link."""
    page, token = cfg["FB_PAGE_ID"], cfg["FB_PAGE_TOKEN"]
    with open(image_path, "rb") as f:
        r = requests.post(f"{GRAPH}/{page}/photos",
                          data={"published": "false", "access_token": token},
                          files={"source": f})
    pid = _check(r)["id"]
    info = _check(requests.get(f"{GRAPH}/{pid}", params={"fields": "images", "access_token": token}))
    return info["images"][0]["source"]


# ---------------- Instagram (Business/Creator) ----------------
def instagram(cfg, caption, image_path, image_url=None):
    if not image_url:
        raise RuntimeError("Instagram requires an image (text-only posts aren't allowed).")
    ig, token = cfg["IG_USER_ID"], cfg["FB_PAGE_TOKEN"]
    c = _check(requests.post(f"{GRAPH}/{ig}/media",
                             data={"image_url": image_url, "caption": caption, "access_token": token}))["id"]
    for _ in range(30):
        st = _check(requests.get(f"{GRAPH}/{c}", params={"fields": "status_code", "access_token": token}))
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram processing failed: {st}")
        time.sleep(2)
    return _check(requests.post(f"{GRAPH}/{ig}/media_publish",
                                data={"creation_id": c, "access_token": token}))["id"]


# ---------------- Threads ----------------
def threads(cfg, caption, image_path, image_url=None):
    uid, token = cfg["THREADS_USER_ID"], cfg["THREADS_TOKEN"]
    data = {"text": caption, "access_token": token}
    if image_url:
        data.update(media_type="IMAGE", image_url=image_url)
    else:
        data["media_type"] = "TEXT"
    c = _check(requests.post(f"{THREADS}/{uid}/threads", data=data))["id"]
    time.sleep(5)  # Meta recommends a short wait before publishing
    return _check(requests.post(f"{THREADS}/{uid}/threads_publish",
                                data={"creation_id": c, "access_token": token}))["id"]


# ---------------- X (Twitter) ----------------
def x(cfg, caption, image_path, image_url=None):
    auth = OAuth1(cfg["X_API_KEY"], cfg["X_API_SECRET"], cfg["X_ACCESS_TOKEN"], cfg["X_ACCESS_SECRET"])
    body = {"text": caption}
    if image_path:
        with open(image_path, "rb") as f:
            r = requests.post("https://api.x.com/2/media/upload", auth=auth,
                              files={"media": f}, data={"media_category": "tweet_image"})
        d = _check(r)
        media_id = (d.get("data") or {}).get("id") or d.get("media_id_string")
        body["media"] = {"media_ids": [media_id]}
    tid = _check(requests.post("https://api.x.com/2/tweets", auth=auth, json=body))["data"]["id"]
    return f"https://x.com/i/status/{tid}"


# ---------------- LinkedIn (personal profile) ----------------
_LI_ESCAPE = set("\\|{}@[]()<>#*_~")


def _li_text(s):  # LinkedIn "little text" format needs these escaped
    return "".join("\\" + ch if ch in _LI_ESCAPE else ch for ch in s)


def linkedin(cfg, caption, image_path, image_url=None):
    token = cfg["LINKEDIN_TOKEN"]
    author = f"urn:li:person:{cfg['LINKEDIN_PERSON_ID']}"
    h = {"Authorization": f"Bearer {token}", "LinkedIn-Version": cfg.get("LINKEDIN_VERSION", "202511"),
         "X-Restli-Protocol-Version": "2.0.0", "Content-Type": "application/json"}
    post = {"author": author, "commentary": _li_text(caption), "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                             "thirdPartyDistributionChannels": []},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    if image_path:
        init = _check(requests.post("https://api.linkedin.com/rest/images?action=initializeUpload",
                                    headers=h, json={"initializeUploadRequest": {"owner": author}}))["value"]
        with open(image_path, "rb") as f:
            up = requests.put(init["uploadUrl"], data=f,
                              headers={"Authorization": f"Bearer {token}",
                                       "Content-Type": mimetypes.guess_type(image_path)[0] or "image/jpeg"})
        if up.status_code >= 400:
            raise RuntimeError(f"LinkedIn image upload failed: {up.status_code} {up.text[:300]}")
        post["content"] = {"media": {"id": init["image"]}}
    r = requests.post("https://api.linkedin.com/rest/posts", headers=h, json=post)
    _check(r)
    return r.headers.get("x-restli-id", "posted")


ALL = {"facebook": facebook, "instagram": instagram, "threads": threads, "x": x, "linkedin": linkedin}
REQUIRED = {
    "facebook": ["FB_PAGE_ID", "FB_PAGE_TOKEN"],
    "instagram": ["IG_USER_ID", "FB_PAGE_TOKEN", "FB_PAGE_ID"],
    "threads": ["THREADS_USER_ID", "THREADS_TOKEN"],
    "x": ["X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET"],
    "linkedin": ["LINKEDIN_TOKEN", "LINKEDIN_PERSON_ID"],
}
