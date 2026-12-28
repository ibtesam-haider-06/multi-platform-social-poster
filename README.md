# Multi-Platform Social Poster

| Name | Enrollment |
|---|---|
| Ibtesam Haider Cheema | 02-136232-020 |

BS Artificial Intelligence, Bahria University Karachi Campus · **[Project report (PDF)](<Multi-Platform Social Poster - Ibtesam Haider Cheema - 02-136232-020.pdf>)**

One command posts the same caption and image to Facebook, Instagram, Threads, X
and LinkedIn through their official APIs.

```
pip install -r requirements.txt
copy .env.example .env
python post.py "Your caption" --image photo.jpg --dry-run
python post.py "Your caption" --image photo.jpg
```

You need your own API access for each platform. [SETUP.md](SETUP.md) explains each
one. Any platform you have not set up is skipped.

## What it does

- Checks the caption length for each platform before posting
- Asks for confirmation, and has a `--dry-run` that posts nothing
- `--only` and `--skip` choose the platforms
- Keeps a local log of every run in `post_log.jsonl`

Images only for now: no videos or carousels.

## Files

| File | What it does |
|---|---|
| `post.py` | The command you run |
| `platforms.py` | One function per platform |
| `meta_ids.py` | One-time helper: gets the Facebook Page token and Instagram ID |
| `linkedin_auth.py` | One-time helper: signs in to LinkedIn and saves the token |

## Status

Live posting has not been tested yet; it needs API keys for each platform.

## Author

[Ibtesam Haider Cheema](https://github.com/ibtesam-haider-06)
