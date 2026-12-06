#!/usr/bin/env python3
"""Download a film's public source material from its manifest, with license records.

The manifest is <film>/assets.json, a list of entries:

  {"id": "P01", "commons": "Pocatello_Banner.jpg", "dest": "archive/P01-pocatello-banner.jpg"}
  {"id": "D01", "url": "https://.../34639.pdf", "dest": "research/D01-state-v-adamcik-2012.pdf"}
  {"id": "G1",  "url": "https://.../ne_50m_admin_1.zip", "dest": "research/maps/ne_50m_admin_1.zip", "unzip": true}

For a Wikimedia Commons file it asks the Commons API for the original's URL and metadata, and writes
<dest>.license.json beside the file (creator, license, license URL, date, description page), which
RIGHTS.md and the credits are built from. Media files are git-ignored, so run this in every fresh
container: files already present at the right size are skipped.

Usage: tools/fetch_assets.py films/<slug> [--only P01 V01 ...] [--force]
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile

UA = "Videos2-documentary-tools/1.0 (asset fetcher)"
API = "https://commons.wikimedia.org/w/api.php"


def retrying(fn, retries=5):
    """Run fn, backing off on errors. Wikimedia answers bursts with HTTP 429: wait a minute or more."""
    for attempt in range(retries):
        try:
            return fn()
        except Exception as e:
            if attempt == retries - 1:
                raise
            wait = 60 * 2 ** attempt if "429" in str(e) else 2 ** (attempt + 1)
            print(f"   {str(e)[:60]}; retrying in {wait} s")
            time.sleep(wait)


def get(url):
    def once():
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read(), r.headers.get("Content-Type", "")
    return retrying(once)


def download(url, path, retries=5):
    def once():
        tmp = path + ".part"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        os.replace(tmp, path)
    retrying(once, retries)


def strip_html(s):
    if s is None:
        return None
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(s))).strip()


def commons_info(name, width=None):
    params = {
        "action": "query", "format": "json", "titles": f"File:{name}", "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
    }
    if width:
        params["iiurlwidth"] = width
    q = urllib.parse.urlencode(params)
    data = json.loads(get(f"{API}?{q}")[0])
    page = next(iter(data["query"]["pages"].values()))
    if "imageinfo" not in page:
        sys.exit(f"Commons has no file named {name!r}")
    ii = page["imageinfo"][0]
    meta = {k: strip_html(v.get("value")) for k, v in ii.get("extmetadata", {}).items()}
    return ii, {
        "file": name,
        "description_page": ii.get("descriptionurl"),
        "original_url": ii.get("url"),
        "size_bytes": ii.get("size"),
        "width": ii.get("width"),
        "height": ii.get("height"),
        "mime": ii.get("mime"),
        "creator": meta.get("Artist"),
        "credit": meta.get("Credit"),
        "license": meta.get("LicenseShortName"),
        "license_url": meta.get("LicenseUrl"),
        "attribution_required": meta.get("AttributionRequired"),
        "date": meta.get("DateTimeOriginal") or meta.get("DateTime"),
        "description": meta.get("ImageDescription"),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("--only", nargs="+", help="asset IDs to fetch")
    p.add_argument("--force", action="store_true", help="download again even if present")
    args = p.parse_args()

    film = args.film.rstrip("/")
    entries = json.load(open(os.path.join(film, "assets.json")))
    failed = []
    for e in entries:
        if args.only and e["id"] not in args.only:
            continue
        if "generated" in e:  # made locally, nothing to download; the command is in the entry
            print(f"{e['id']}: generated locally ({e['generated']})")
            continue
        if "supplied" in e:  # handed over by the filmmaker, nothing to download
            print(f"{e['id']}: supplied ({e['supplied']})" + ("" if os.path.exists(os.path.join(film, e["dest"])) else ": MISSING"))
            continue
        dest = os.path.join(film, e["dest"])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        try:
            if "commons" in e:
                time.sleep(1.5)  # the Commons API rate-limits bursts (HTTP 429)
                ii, lic = commons_info(e["commons"], e.get("width"))
                # Take the original. Wikimedia answers resized copies at non-standard widths with HTTP 429,
                # so a scaled copy ("width") or a server transcode ("transcode", e.g. "480p.vp9.webm") is only
                # the fallback when the original itself is refused.
                urls = [ii["url"]]
                if e.get("width") and ii.get("thumburl"):
                    urls.append(ii["thumburl"])
                elif e.get("transcode"):
                    urls.append(ii["url"].replace("/wikipedia/commons/", "/wikipedia/commons/transcoded/", 1)
                                + "/" + ii["url"].rsplit("/", 1)[1] + "." + e["transcode"])
                if args.force or not os.path.exists(dest) or os.path.getsize(dest) != ii["size"]:
                    print(f"{e['id']}: {e['commons']}")
                    for i, url in enumerate(urls):
                        try:
                            download(url, dest, retries=2 if i + 1 < len(urls) else 5)
                            break
                        except Exception as err:
                            if i + 1 == len(urls):
                                raise
                            print(f"   original refused ({err}); trying the scaled copy")
                    lic["downloaded_url"] = url
                    time.sleep(5)
                else:
                    lic["downloaded_url"] = urls[0]
                    print(f"{e['id']}: present")
                with open(dest + ".license.json", "w", encoding="utf-8") as f:
                    json.dump(lic, f, indent=2, ensure_ascii=False)
            else:
                if args.force or not os.path.exists(dest):
                    print(f"{e['id']}: {e['url']}")
                    download(e["url"], dest)
                else:
                    print(f"{e['id']}: present")
                if e.get("unzip"):
                    with zipfile.ZipFile(dest) as z:
                        z.extractall(os.path.splitext(dest)[0])
        except Exception as ex:
            print(f"!! {e['id']} failed: {ex}")
            failed.append(e["id"])
    if failed:
        sys.exit(f"Failed: {' '.join(failed)}")


if __name__ == "__main__":
    main()
