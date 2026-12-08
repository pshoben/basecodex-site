#!/usr/bin/env python3
"""Build the ads section of basecodex.com from ads/catalogue.json.

    python3 ads/build.py

Writes ads/index.html (the library and the target apps), and for each target
app ads/<target>/manifest-2.json (schema 2: every ad it shows, with the regions
an ad is limited to; what apps since 29 Nov 2026 fetch), ads/<target>/manifest.json
(schema 1: what apps released before then fetch; it has no regions, so it leaves
out every region-limited ad) and ads/<target>/index.html. An ad marked `hidden`
is in schema 2 with "hidden": true (the app never downloads nor shows it; the
Advert Viewer shows it, tagged) and left out of a game's schema 1 (apps released
before 29 Nov 2026 know nothing of `hidden`).
Also the PERMALINKS (8 Dec 2026): each of the catalogue's `permalinks.links`
gets every cut of its advert copied to
ads/permalinks/<product>-<campaign>-<variant>-<a|b>-<width>x<height>.mp4, a
stable address for outside campaigns, all listed in ads/permalinks.json and
ads/permalinks/index.html. The apps never read them. A permalink's address
never changes; its video does, following its advert: re-make the advert and
the next build copies the new cut over it.
Fails, writing nothing, if a video is missing, an app names an unknown ad or a
region isn't two capital letters (ISO 3166-1 alpha-2, "GB").
Running it twice gives the same files.
"""
import re
import hashlib
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://basecodex.com/ads"

cat = json.load(open(os.path.join(HERE, "catalogue.json")))
products = cat["products"]
library = {a["id"]: a for a in cat["library"]}


def video_path(file):
    """Where a catalogue `file` lives: a bare name in ads/library/; a path
    (8 Dec 2026: "permalinks/podyglot-main-gift-a-1080x2348.mp4") under ads/,
    so an advert can be stored once, under its permalink."""
    return os.path.join(HERE, file) if "/" in file else os.path.join(HERE, "library", file)


def file_url(file):
    return f"{SITE}/{file}" if "/" in file else f"{SITE}/library/{file}"

faults = []
for a in cat["library"]:
    path = video_path(a["file"])
    if not os.path.exists(path):
        faults.append(f"library: {a['file']} is missing")
    else:
        a["bytes"] = os.path.getsize(path)
    # its other orientation's cut (4 Dec 2026), checked the same way
    alt = a.get("alternate")
    if alt is not None:
        apath = video_path(alt.get("file", ""))
        if not os.path.exists(apath):
            faults.append(f"library: {a['id']}'s alternate {alt.get('file')} is missing")
        else:
            alt["bytes"] = os.path.getsize(apath)
        if (alt.get("width", 0) > alt.get("height", 0)) == (a["width"] > a["height"]):
            faults.append(f"library: {a['id']}'s alternate is the same way round as its video")
    if a["product"] not in products:
        faults.append(f"library: {a['id']} names unknown product {a['product']}")
    for key in ("regions", "notRegions"):
        codes = a.get(key)
        if codes is not None and (not codes or any(not re.fullmatch(r"[A-Z]{2}", c) for c in codes)):
            faults.append(f"library: {a['id']}'s {key} must be ISO 3166-1 alpha-2 codes such as GB, got {codes}")
    if a.get("length", "long") not in ("short", "long"):
        faults.append(f"library: {a['id']}'s length must be short or long, got {a['length']}")
    if "hidden" in a and not isinstance(a["hidden"], bool):
        faults.append(f"library: {a['id']}'s hidden must be true or false, got {a['hidden']}")
    if "tap" in a and not str(a["tap"]).startswith("https://apps.apple.com/"):
        faults.append(f"library: {a['id']}'s tap must be an App Store link (https://apps.apple.com/...), got {a['tap']}")
    if "lingers" in a and (isinstance(a["lingers"], bool) or not isinstance(a["lingers"], (int, float)) or a["lingers"] < 0):
        faults.append(f"library: {a['id']}'s lingers must be seconds (0 or more), got {a['lingers']}")
for t in cat["targets"]:
    if "longEvery" in t and (not isinstance(t["longEvery"], int) or t["longEvery"] < 1):
        faults.append(f"{t['id']}: longEvery must be a whole number of shows, got {t['longEvery']}")
    for entry in t["ads"]:
        if entry["ad"] not in library:
            faults.append(f"{t['id']}: unknown ad {entry['ad']}")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# PERMALINKS (owner, 8 Dec 2026: "Permalink should be:
# product-campaign-variant-aorb-dimensions"): (name, source path, advert, link, width, height)
permalinks = []
seen = set()
for link in cat.get("permalinks", {}).get("links", []):
    a = library.get(link.get("ad"))
    if a is None:
        faults.append(f"permalinks: unknown ad {link.get('ad')}")
        continue
    parts = [link.get(k, "") for k in ("product", "campaign", "variant", "ab")]
    if not all(re.fullmatch(r"[a-z0-9]+", p) for p in parts) or link["ab"] not in ("a", "b"):
        faults.append(f"permalinks: {link} needs product, campaign and variant in lower-case letters and digits, and ab a or b")
        continue
    if link["product"] not in products:
        faults.append(f"permalinks: {link} names unknown product {link['product']}")
    cuts = [(a["file"], a["width"], a["height"])]
    if a.get("alternate"):
        cuts.append((a["alternate"]["file"], a["alternate"]["width"], a["alternate"]["height"]))
    for file, w, h in cuts:
        name = "-".join(parts) + f"-{w}x{h}.mp4"
        if name in seen:
            faults.append(f"permalinks: {name} is named twice")
        seen.add(name)
        src = video_path(file)
        permalinks.append((name, src, a, link, w, h))
if faults:
    print("\n".join(faults))
    sys.exit(1)


def video_url(a):
    return file_url(a["file"])


def limited(a):
    """Whether an ad is shown in some regions only (`regions`, `notRegions`)."""
    return "regions" in a or "notRegions" in a


def every_region(t):
    """A target that shows every ad wherever it is (the owner's Advert Viewer)."""
    return t.get("everyRegion", False)


def hidden(a):
    """Marked hidden in the catalogue (29 Nov 2026): no game shows it, the Advert Viewer does, tagged."""
    return a.get("hidden", False)


def shown(t):
    """The entries of target `t` an app shows: a game's without the hidden ads."""
    return [e for e in t["ads"] if every_region(t) or not hidden(library[e["ad"]])]


def region_note(a):
    if "regions" in a and "notRegions" in a:
        return f"only in {', '.join(a['regions'])}, not in {', '.join(a['notRegions'])}"
    if "regions" in a:
        return f"only in {', '.join(a['regions'])}"
    if "notRegions" in a:
        return f"everywhere but {', '.join(a['notRegions'])}"
    return "everywhere"


def manifest(t, schema):
    """Schema 2: every ad, each region-limited one naming its regions. Schema 1
    (apps released before 29 Nov 2026, which know nothing of regions and would
    show such an ad everywhere): without the region-limited ads."""
    ads = []
    for entry in t["ads"]:
        a = library[entry["ad"]]
        p = products[a["product"]]
        if schema == 1 and limited(a) and not every_region(t):
            continue
        # Hidden (29 Nov 2026): in schema 2 with the flag (the app drops it: un-hidden by the manifest alone, no
        # app update); out of a game's schema 1, whose apps can't read the flag.
        if schema == 1 and hidden(a) and not every_region(t):
            continue
        ad = {
            "id": a["id"],
            "product": p["name"],
            "title": a["title"],
            "video": {
                "url": video_url(a),
                "device": a["device"],
                "width": a["width"],
                "height": a["height"],
                "seconds": a["seconds"],
                "bytes": a["bytes"],
            },
            # The campaign token says which app and which ad sent an install
            # (App Store Connect, App Analytics, Campaigns). An ad's own `tap`
            # (30 Nov 2026), an App Store link of its own, wins: the December
            # offer's adverts open Apple's redeem page with PODYGLOT90 filled in.
            "tapUrl": a.get("tap") or f"{p['store']}?ct={t['id']}-{a['id']}",
            "weight": entry.get("weight", 1),
        }
        if hidden(a):
            ad["hidden"] = True
        # Each orientation's cut (4 Dec 2026; the owner: "Make the alternative
        # orientations part of the manifest and make the game clients choose
        # the correct orientation when displaying the ad"): schema 2 only, the
        # `video` above staying one of them, so an app that knows nothing of
        # this still shows it
        if schema == 2 and "alternate" in a:
            alt = a["alternate"]
            other = {"url": file_url(alt["file"]), "device": a["device"], "width": alt["width"],
                     "height": alt["height"], "seconds": alt.get("seconds", a["seconds"]), "bytes": alt["bytes"]}
            way = lambda w, h: "landscape" if w > h else "portrait"
            ad["orientations"] = {way(a["width"], a["height"]): ad["video"], way(alt["width"], alt["height"]): other}
        # A collection (30 Nov 2026): what the Advert Viewer files it under
        # ("App Store: Podyglot" for the App Store previews); absent, a house
        # advert. Never given to a game: those videos are listed for the
        # viewer only.
        if "collection" in a:
            ad["collection"] = a["collection"]
        if schema == 2 and not every_region(t):
            for key in ("regions", "notRegions"):
                if key in a:
                    ad[key] = a[key]
        if schema == 2:
            # 10 s or the full length (29 Nov 2026): see longEvery
            ad["length"] = a.get("length", "long")
            # Seconds it stays after its voice (or video) ends; 0: it goes as
            # its video ends (29 Nov 2026, PINAD2). Absent: the app's own (5 s).
            if "lingers" in a:
                ad["lingers"] = a["lingers"]
        ads.append(ad)
    body = {"schema": schema, "app": {"id": t["id"], "name": t["name"], "bundleId": t["bundleId"]}, "ads": ads}
    if schema == 2 and "longEvery" in t:
        body["longEvery"] = t["longEvery"]
    # The version changes exactly when what the app should show changes, so an
    # app can keep its cached videos until it does.
    body["version"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:12]
    return body


STYLE = """
  :root { --edge:#04070f; --stage:#0a1630; --ink:#f2f4f8; --muted:#a7b0c2;
          --rule:rgba(255,255,255,.10); --accent:#4fc7bc; --blue:#8fb8ff; color-scheme:dark; }
  * { box-sizing:border-box; }
  html, body { background:var(--edge); }
  body { margin:0; color:var(--ink);
         font:16px/1.5 -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
         -webkit-font-smoothing:antialiased; }
  .stage { width:min(100%, 760px); min-height:100vh; margin:0 auto; background:var(--stage);
           padding:28px 16px 40px; box-shadow:0 0 0 1px var(--rule), 0 0 80px rgba(0,0,0,.6); }
  h1 { font-size:32px; line-height:1.1; letter-spacing:-0.02em; margin:0 0 6px; }
  .lede { color:var(--muted); margin:0 0 8px; }
  section { padding-top:22px; margin-top:22px; border-top:1px solid var(--rule); }
  h2 { font-size:13px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); margin:0 0 14px; }
  a { color:var(--blue); text-decoration:none; } a:hover { text-decoration:underline; }
  code { font:13px ui-monospace, SFMono-Regular, Menlo, monospace; color:var(--accent); word-break:break-all; }
  .ads { display:grid; grid-template-columns:repeat(auto-fill, minmax(200px, 1fr)); gap:18px; }
  .ad video { width:100%; aspect-ratio:1080/2348; background:#000; border-radius:14px; display:block; }
  .ad h3 { font-size:15px; margin:10px 0 2px; }
  .ad p { margin:0; font-size:13px; color:var(--muted); }
  .apps { list-style:none; padding:0; margin:0; }
  .apps li { padding:12px 0; border-bottom:1px solid var(--rule); }
  .apps li:last-child { border-bottom:0; }
  .apps p { margin:2px 0 0; font-size:14px; color:var(--muted); }
  .crumb { font-size:14px; margin:0 0 14px; }
"""


def page(title, body, crumb=""):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex">
<title>{html.escape(title)}</title>
<link rel="icon" type="image/png" href="/favicon.png">
<style>{STYLE}</style>
</head>
<body>
<div class="stage">
{crumb}{body}
</div>
</body>
</html>
"""


def ad_card(a, extra=""):
    mb = a["bytes"] / 1_000_000
    return f"""  <div class="ad">
    <video src="{video_url(a)}" controls playsinline preload="metadata"></video>
    <h3>{html.escape(a['title'])}</h3>
    <p>{html.escape(products[a['product']]['name'])}, {a['device']}, {a['width']} x {a['height']}, {a['seconds']} s, {mb:.1f} MB</p>
    <p>Shown {region_note(a)}</p>{'<p><strong>HIDDEN:</strong> no game shows it (in schema 2 marked hidden, not in schema 1); the Advert Viewer shows it, tagged</p>' if hidden(a) else ''}
    <p><a href="{video_url(a)}">{a['file'] if "/" in a['file'] else "library/" + a['file']}</a>{extra}</p>
  </div>"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


# THE SECTION'S FRONT PAGE: the target apps, then the library.
apps = "\n".join(
    f"""  <li><a href="{t['id']}/">{html.escape(t['name'])}</a>
    <p>{html.escape(t['about'])} Shows {len(shown(t))} ad{'s' if len(shown(t)) != 1 else ''}{f" ({len(t['ads']) - len(shown(t))} more hidden)" if len(shown(t)) != len(t['ads']) else ''}.
    Manifests: <code>{SITE}/{t['id']}/manifest-2.json</code> (schema 2) and
    <code>{SITE}/{t['id']}/manifest.json</code> (schema 1, no region-limited ads)</p></li>"""
    for t in cat["targets"])
cards = "\n".join(ad_card(a) for a in cat["library"])
write(os.path.join(HERE, "index.html"), page("BaseCodex house ads", f"""<h1>House ads</h1>
<p class="lede">Adverts for our own products, shown in our free apps. Every video lives once in the
library; each app has a manifest listing the ones it shows. Stable copies for outside campaigns:
<a href="permalinks/">permalinks</a> (<code>{SITE}/permalinks.json</code>).</p>
<section>
<h2>Target apps</h2>
<ul class="apps">
{apps}
</ul>
</section>
<section>
<h2>Library</h2>
<div class="ads">
{cards}
</div>
</section>"""))

# EACH TARGET APP: its manifest and a page showing what it plays.
for t in cat["targets"]:
    m = manifest(t, 2)
    m1 = manifest(t, 1)
    write(os.path.join(HERE, t["id"], "manifest-2.json"), json.dumps(m, indent=2, ensure_ascii=False) + "\n")
    write(os.path.join(HERE, t["id"], "manifest.json"), json.dumps(m1, indent=2, ensure_ascii=False) + "\n")
    regions = (" It shows every ad wherever it is (everyRegion), the hidden ones too, marked hidden." if every_region(t) else "")
    left = [library[e["ad"]]["title"] for e in t["ads"] if e not in shown(t)]
    if left:
        regions += f" Hidden (in schema 2 marked hidden, never shown; not in schema 1): {'; '.join(left)}."
    cards = "\n".join(
        ad_card(library[e["ad"]], f"<br>Weight {e.get('weight', 1)}").replace('href="library/', 'href="../library/')
        for e in t["ads"])
    write(os.path.join(HERE, t["id"], "index.html"), page(f"{t['name']} house ads", f"""<h1>{html.escape(t['name'])}</h1>
<p class="lede">{html.escape(t['about'])} Bundle {html.escape(t['bundleId'])}.</p>
<p class="lede">Manifest: <a href="manifest-2.json"><code>{SITE}/{t['id']}/manifest-2.json</code></a> (schema 2, version {m['version']});
for apps released before 29 Nov 2026 <a href="manifest.json"><code>{SITE}/{t['id']}/manifest.json</code></a> (schema 1, version {m1['version']},
{len(m1['ads'])} of its {len(m['ads'])} ads: no region-limited nor hidden ones).{regions}</p>
<section>
<h2>Ads it shows</h2>
<div class="ads">
{cards}
</div>
</section>""", crumb='<p class="crumb"><a href="../">House ads</a></p>\n'))

# THE PERMALINKS: a copy of each cut at an address that never changes, for
# outside campaigns to download or share (no app reads them), and a list of
# them. The video follows its advert (owner, 8 Dec 2026: "If I update the
# video the permalink will not change, it will point to an actual changes
# file"): a re-made advert's new cut is copied over its permalink. Never
# removed by this build.
# Grouped (owner, 8 Dec 2026: "the different dimensions of each variant are
# grouped under a single section, and ... metadata that makes this grouping
# clear"): campaigns > variants > versions (a or b) > videos, one per size.
# What a version's sizes share (title, voiceover, tap) is said once, on it.
groups = {}  # (product, campaign) > variant > ab > [videos]
entries = []
for name, src, a, link, w, h in permalinks:
    dst = os.path.join(HERE, "permalinks", name)
    # stored once, as its permalink (8 Dec 2026): nothing to copy
    if os.path.abspath(src) != os.path.abspath(dst) and (not os.path.exists(dst) or sha256(src) != sha256(dst)):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, "rb") as f, open(dst + ".tmp", "wb") as g:
            g.write(f.read())
        os.replace(dst + ".tmp", dst)
    entries.append(name)
    video = {"file": name, "url": f"{SITE}/permalinks/{name}", "size": f"{w}x{h}",
             "device": a["device"], "orientation": "landscape" if w > h else "portrait",
             "width": w, "height": h, "seconds": a["seconds"], "bytes": os.path.getsize(dst),
             "sha256": sha256(dst), "codec": "HEVC (H.265)", "advert": a["id"]}
    groups.setdefault((link["product"], link["campaign"]), {}).setdefault(link["variant"], {}) \
          .setdefault(link["ab"], []).append((video, a))

ORDER = {("iphone", "portrait"): 0, ("iphone", "landscape"): 1, ("ipad", "landscape"): 2, ("ipad", "portrait"): 3}
campaigns = []
for (product, campaign), variants in sorted(groups.items()):
    p = products[product]
    vlist = []
    for variant, versions in sorted(variants.items()):
        alist = []
        for ab, vids in sorted(versions.items()):
            vids.sort(key=lambda va: (ORDER.get((va[0]["device"], va[0]["orientation"]), 9), va[0]["size"]))
            main = next((a for _, a in vids if not a["id"].endswith("-ipad")), vids[0][1])
            tag = f"{product}-{campaign}-{variant}-{ab}"
            alist.append({
                "id": tag, "ab": ab,
                "title": re.sub(r" \(iPad[^)]*\)$", "", main["title"]),
                "made": main.get("made"), "seconds": main["seconds"], "voiceover": main.get("voiceover"),
                # where a tap should go: the advert's own link (the December
                # adverts: Apple's redeem page with PODYGLOT90 filled in), and
                # the store page with this version's own campaign token
                "tapUrl": main.get("tap") or f"{p['store']}?ct={tag}",
                "storeUrl": f"{p['store']}?ct={tag}",
                "sizes": [v["size"] for v, _ in vids],
                "videos": [v for v, _ in vids],
            })
        vlist.append({"id": f"{product}-{campaign}-{variant}", "variant": variant,
                      "versions": alist})
    campaigns.append({"id": f"{product}-{campaign}", "product": product, "productName": p["name"],
                      "campaign": campaign, "variants": vlist})
orphans = sorted(set(os.listdir(os.path.join(HERE, "permalinks")) if os.path.isdir(os.path.join(HERE, "permalinks")) else [])
                 - seen - {"index.html"})
write(os.path.join(HERE, "permalinks.json"), json.dumps({
    "format": 2,
    "about": cat.get("permalinks", {}).get("about", ""),
    "structure": "campaigns[] > variants[] > versions[] (a and b, the A/B test) > videos[] (one per size). "
                 "Each level has an id that is the start of its permalinks' file names: campaign podyglot-main, "
                 "variant podyglot-main-gift, version podyglot-main-gift-a, video podyglot-main-gift-a-1080x2348.mp4. "
                 "What a version's sizes share (title, voiceover, length, tap links) is on the version; "
                 "what differs (size, device, orientation, bytes, checksum, url) is on each video.",
    "naming": "<product>-<campaign>-<variant>-<a|b>-<width>x<height>.mp4",
    "campaigns": campaigns}, indent=2, ensure_ascii=False) + "\n")
if entries:
    sections = []
    for c in campaigns:
        for v in c["variants"]:
            for x in v["versions"]:
                cards = "\n".join(f"""  <div class="ad">
    <video src="{e['file']}" controls playsinline preload="metadata" style="aspect-ratio:{e['width']}/{e['height']}"></video>
    <h3>{e['size']}</h3>
    <p>{e['device']} {e['orientation']}, {e['bytes'] / 1_000_000:.1f} MB</p>
    <p><code>{e['url']}</code></p>
  </div>""" for e in x["videos"])
                sections.append(f"""<section>
<h2>{html.escape(x['id'])}</h2>
<p class="lede">{html.escape(c['productName'])}, campaign {html.escape(c['campaign'])}, variant {html.escape(v['variant'])}, version {x['ab']}:
{html.escape(x['title'])}. {x['seconds']} s; {len(x['videos'])} sizes.</p>
<div class="ads">
{cards}
</div>
</section>""")
    write(os.path.join(HERE, "permalinks", "index.html"), page("BaseCodex advert permalinks", f"""<h1>Permalinks</h1>
<p class="lede">Stable addresses of advert videos for outside campaigns, named
product-campaign-variant-a or b-width x height, one section per version, every size in it.
An address never changes; when an advert is re-made, its permalink serves the new video.
All of them, grouped the same way and with each one's details, in
<a href="../permalinks.json"><code>{SITE}/permalinks.json</code></a>.</p>
{chr(10).join(sections)}""", crumb='<p class="crumb"><a href="../">House ads</a></p>\n'))
if orphans:
    print(f"permalinks no longer listed in the catalogue (kept; remove by hand only if no campaign uses them): {', '.join(orphans)}")
# GitHub Pages refuses a site over 1 GB, counted in thousands (8 Dec 2026: the
# first permalinks took it to 1,000,555,274 bytes and the build failed).
ROOT = os.path.dirname(HERE)
site = sum(os.path.getsize(os.path.join(d, f)) for d, dirs, fs in os.walk(ROOT)
           if not dirs.__setitem__(slice(None), [x for x in dirs if x != ".git"]) for f in fs)
print(f"built ads: {len(cat['library'])} in the library, {len(cat['targets'])} target apps, {len(entries)} permalinks; "
      f"the site is {site / 1e6:.1f} MB of GitHub Pages' 1000 MB")
if site >= 1_000_000_000:
    sys.exit("OVER GITHUB PAGES' 1 GB: the site will not build. Remove videos before pushing.")
if site >= 950_000_000:
    print("warning: under 50 MB left on the site")
