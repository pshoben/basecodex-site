# House ads

Adverts for our own products, shown in our free apps
(https://basecodex.com/ads/).

- `library/`: every video, once. The Podyglot ones are made as
  `docs/HOUSE_ADS.md` in the Podyglot repository describes.
- `<target>/manifest-2.json`: what one app shows (schema 2, with regions).
  The app fetches it, then the videos it names that are for its region.
  `<target>/index.html` shows the same list to a person.
- `<target>/manifest.json`: the same in schema 1, for apps released before
  29 Nov 2026. They know nothing of regions or `hidden` and would show a
  region-limited or hidden ad, so it leaves those ads out.
- `catalogue.json`: the source of all of it. Edit it, run
  `python3 ads/build.py`, commit and push. Never edit a manifest or a page by
  hand.

## Regions (the owner, 29 Nov 2026: "Create an ad portfolio per region, eg uk devices see the GCSE Podyglot ad, but other regions do not see it")

An ad in the catalogue's library may name:

- `regions`: ISO 3166-1 alpha-2 codes (`["GB"]`, the whole UK, Northern
  Ireland included). It is shown only there.
- `notRegions`: codes where it is never shown.

Neither: it is shown everywhere. Schema 2 carries both fields on each ad.
The app decides on the phone, from the phone's Region setting
(`Locale.current.region`); nothing about the player is sent, and an ad not
for its region is never downloaded. A phone with no region set sees only the
ads shown everywhere. A target with `"everyRegion": true` (the owner's Advert
Viewer) shows every ad wherever it is, and its manifests name no regions.

### The portfolio per region (Monoscopic Pinball, Mirror Cube and Dust Squad)

Dust Squad (`dust-squad`, com.basecodex.monoscopic.dustsquad) shows an
advert after every game (the owner, 29 Nov 2026: "Add ad shows to dust
squad: show an ad after every game").

| Region | Ads shown (equal weight) |
|---|---|
| GB (the UK) | GCSE French: mock exams and listening; Understand spoken French: tune your ear; Remember more, learn faster; 14 days free for all your household |
| Everywhere else | Understand spoken French: tune your ear; Remember more, learn faster; 14 days free for all your household |
| Apps before schema 2 (any region) | as everywhere else |

### Monoscopic Pinball: play for free (29 Nov 2026)

The owner: "Can you make a live action ad for Monoscopic pinball, take it
through the 3 screens, show a level complete on each, keep it short 10
seconds. Tagline is: play for free, ad it to the ad server."
`library/monoscopic-pinball-play-free-iphone.mp4` (10 s, `length: "short"`,
the game's own play and sound, made by retroarcade
`apps/quicksilver/tools/ads/`, its SPEC §6.0i) is in every app's list but
Monoscopic Pinball's own (it never advertises itself), every region. The game
has no App Store listing yet nor a page here, so its product's `store` is
basecodex.com and the ad is hidden in the games (see Hidden; until then it
was held at weight 0); the Advert Viewer shows it. Once it's listed: its
`store` to `https://apps.apple.com/app/id<id>` and remove its `hidden`.

Remade the same day (PINAD2). The owner: "The pinball ad should be 10secs
only, no need for longer one. Use the mad music from the game, no need for
voiceover", and "Add a popover download from App Store to the last couple of
secs of pinball ad." One version only, still exactly 10.0 s: the game's own
music (its start tune into its LEVEL COMPLETE fanfare for each table, played
fast on its own synth) over the tables' sounds, never silent; from 8.15 s a
"Download on the App Store" card pops in over the end card's scores and
pulses (drawn in the badge's style, not Apple's badge: the game isn't listed
yet). It has `lingers: 0`, so it's gone as its video ends: 10 s on screen.

## Hidden (29 Nov 2026)

The owner: "mark this pinball add As 'hidden' in the manifest. Games will not
show hidden ads, but ad viewer will show them (tagged as hidden on the grid)";
then "Update pinball (and all future games containing the ad client) to
respect the hidden flag. We will update the manifest later to make it
unhidden, so pinball won't need changed."

An ad in the library may have `"hidden": true`. Then:

- **Schema 2** (`manifest-2.json`): every target that lists it carries it,
  with its real weight and `"hidden": true`. The app drops it as it reads the
  manifest (Flatiron's FlatironAds, `HouseAds.decode`): never downloaded,
  never picked, never shown.
- **Schema 1** (`manifest.json`): a game's leaves it out. Apps released
  before schema 2 can't read the flag and would show it.
- **The Advert Viewer** (`"everyRegion": true`) has it in both manifests with
  `"hidden": true`, and shows it with a HIDDEN label on its grid.

**To un-hide it:** remove `"hidden": true` from the ad in `catalogue.json`,
run `python3 ads/build.py`, commit and push. That's all: the games' schema 2
manifests already list it at its weight, so it's shown without an app
update, and it's back in schema 1 too.

`monoscopic-pinball-play-free` is hidden (no App Store listing yet). Its
weight in Mirror Cube and Dust Squad is 1, so it's shown there once it's
un-hidden (set its product's `store` to the App Store link first).

## Lingers (schema 2, 29 Nov 2026)

An ad in the library may name `lingers`: the seconds it stays on screen
after its voiceover ends (found in its soundtrack; after its video ends if it
has none). Absent, the app's own (5 s in the Flatiron games). `0`: it goes as
its video ends, whatever its soundtrack (an advert with music to its last
frame, which the app would take for a voice). Schema 2 carries it on that ad;
schema 1 never does (those apps keep their 5 s).

## The manifest (schema 2)

Schema 1, below, with two optional fields on each ad:

```json
{
  "schema": 2,
  "app": {"id": "quicksilver", "name": "Monoscopic Pinball", "bundleId": "com.basecodex.monoscopic.pinball"},
  "ads": [{
    "id": "podyglot-gcse-french",
    "…": "as schema 1",
    "regions": ["GB"]
  }],
  "version": "…"
}
```

- `regions`, `notRegions`: as in the catalogue; absent, everywhere.
- `hidden`: `true` on an ad no app shows (see Hidden); absent, shown.
- An app reads `manifest-2.json`, and `manifest.json` only if that can't be
  fetched.

## The manifest (schema 1)

```json
{
  "schema": 1,
  "app": {"id": "quicksilver", "name": "Quicksilver", "bundleId": "com.pshoben.quicksilver"},
  "ads": [{
    "id": "podyglot-14-days",
    "product": "Podyglot",
    "title": "14 days free for all your household",
    "video": {"url": "https://basecodex.com/ads/library/podyglot-14-days-iphone.mp4",
              "device": "iphone", "width": 1080, "height": 2348, "seconds": 19.5, "bytes": 11417596},
    "tapUrl": "https://apps.apple.com/app/id6775258823?ct=quicksilver-podyglot-14-days",
    "weight": 1
  }],
  "version": "…"
}
```

- `version` changes exactly when what the app should show changes, so an app
  can keep its downloaded videos until it does.
- `weight`: pick an ad with probability weight / total weight.
- `tapUrl` opens the product's App Store page. Its `ct` says which app and
  which ad sent the install; App Store Connect counts it only once the
  provider token (`pt`, from App Analytics, Campaigns) is added to the link.
- The videos stream (`video/mp4`, range requests, the index at the front of
  the file), so `AVPlayer(url:)` plays one directly.

## Short and long (the owner, 29 Nov 2026: "Let's make a 10 sec version of each ad. These are the most common versions. You get one of the longer versions every 10th ad show")

Each Podyglot advert has a 10 second version (`<id>-short`, `length: "short"`
in the catalogue) beside its full one (`length: "long"`, the default).

- **Weights do it for every app as it is:** in each game the long advert has
  weight 1 and its 10 second version weight 9, so a pick by weight shows a
  long one about one time in ten, in schema 1 and schema 2 alike.
- **`longEvery` says it exactly** (schema 2 only): a target's `longEvery: 10`
  is in its manifest, and each ad carries its `length`. An app that counts
  its shows plays a long ad on every 10th (picked by weight among the long
  ones) and a short one otherwise (by weight among the short ones). The count
  and the choice are the app's, kept on the phone.
- The Advert Viewer lists them all, short and long, each its own button.

## The December offer, and an advert's own tap (30 Nov 2026)

The owner: "We just need to make a new advert with the offer text and link to
the redeem url. Can you make 3 versions of that video advert: 15 seconds,
each one based on the existing advert but with animated pretty, semi
transparent falling snowflakes and a sticker stuck in saying Black Friday All
December and the 90 day code, add them to the Advert Viewer."

Three 18 s adverts (15 s at first; 18 s since the owner's closing line,
"Redeem this December offer on the App Store, to claim your ninety days
free, for all your household!", and the Starter Course's padlocks popping
open in a wave, both 30 Nov 2026), `podyglot-december-ear`, `-remember` and `-gcse`, each
an iPhone and an iPad cut (made by the Podyglot repo's
`wordprep/ads/feature_adverts.py`): snow falling over the whole advert,
sleigh bells (synthesised) jingling on repeat under the voice, a red
"BLACK FRIDAY / ALL DECEMBER / 90 DAYS FREE / CODE PODYGLOT90" sticker
modelled in 3D with a holographic border, peeled and stuck down on the phone
and later peeled off and stuck down again on the end card, and a Christmas
ribbon that wraps the end card, pulls tight and ties in a bow in front of
the camera, its loose ends curling into bouncing helices (owner, 30 Nov 2026). They carry `tap`, an App Store link of
their own that replaces the product's store link: Apple's redeem page with
the code filled in
(`https://apps.apple.com/redeem?ctx=offercodes&id=6775258823&code=PODYGLOT90`).
Their collection is "December offer: PODYGLOT90". The Advert Viewer lists
them; no game does yet. PODYGLOT90 runs out at 500 redemptions or on 31 Dec
2026: take them out of every target by then.

**Replaced by the New Year campaign (21 Dec 2026).** The owner: "make new
Podyglot videos to replace the December offer and replace the permalinks and
the manifests on the website. It is a new campaign using Sutherlands style
and technique, with a new year resolution theme". Every December advert (the
three above, the four Ogilvy and the four Sutherland, iPhone and iPad) left
the library and the Advert Viewer, and their library files were deleted (they stay
in the git history); their permalinks were kept and now serve the New Year
adverts (see Permalinks). In their place, four New Year adverts, iPhone and iPad,
in the Advert Viewer under "New Year: 90 days free": the launch offer's 90
days from the first day, no code and no subscription, so they carry no
`tap` and a tap goes to the App Store page with the advert's campaign token.
Made by the Podyglot repo's `wordprep/ads/feature_adverts.py` (`NEWYEAR`,
its docs/HOUSE_ADS.md section 15). No game lists them yet.

## A re-made advert gets a new file name (30 Nov 2026)

The owner: "Give it a new name then." This host caches every file for up to
10 minutes, so a video re-published under its old name can be handed out
old after the manifest says new (the Advert Viewer kept the first December
sleigh bells that way; a game would too). So a rendered advert is published
with the Podyglot repo's `wordprep/ads/publish_adverts.py`, which names each
file after its content, `<ad>-<shape>-<first 8 of its SHA-1>.mp4`, points
the catalogue entry at it, removes the file it replaced and runs build.py.
The same video keeps its name; any change is a new name, which no cache
holds. The December offer's six are the first so named.

## Lessons (30 Nov 2026)

The owner: "Can you make a portrait format version of the very first starter
lesson. Use Serena premium voice." Starter Course lessons as 9:16 videos to
watch (for YouTube Shorts, TikTok and Reels), filed under a collection
starting "Lessons" ("Lessons: Starter Course"), which the Advert Viewer
shows in its own Lessons tab and plays in the system player. The Advert
Viewer only; no game lists them. Made by the Podyglot repo's
`wordprep/ads/lesson_video.py` from a recording of the lesson on the owner's
iPhone (its docs/HOUSE_ADS.md section 8).

## Both orientations (4 Dec 2026)

The owner: "For every size of the advert: create a new layout that fits
landscape orientation. Make the alternative orientations part of the
manifest and make the game clients choose the correct orientation when
displaying the ad." A library advert may name `alternate`, its cut for the
other way round (`file`, `width`, `height`): the iPhone advert (upright) its
cut for a phone on its side, the iPad advert (on its side) its cut for an
iPad upright. Schema 2 then carries `orientations`, `{"portrait": video,
"landscape": video}`, beside `video` (still one of them), and build.py
checks the alternate exists and is the other way round. retroarcade's
FlatironAds (8226c60a) downloads both cuts and shows the one for the way the
game's screen is held; an app that knows nothing of it shows `video` as
before. Schema 1 is unchanged. `publish_adverts.py` (Podyglot repo) sets
`alternate` from the `-iphone-landscape` and `-ipad-portrait` renders.

## Permalinks (the owner, 8 Dec 2026: "I want permalinks. Permalink should be: product-campaign-variant-aorb- dimensions")

Stable video addresses for outside campaigns, apart from the apps' manifests
(no app reads them; for outside campaigns to download or share directly): `permalinks/<product>-<campaign>-<variant>-<a|b>-<width>x<height>.mp4`,
all listed in `permalinks.json`, grouped (the owner, 8 Dec 2026: "the
different dimensions of each variant are grouped under a single section"):
`campaigns[] > variants[] > versions[] (a, b) > videos[]`, one video per
size. Each level's `id` is the start of its file names (`podyglot-main`,
`podyglot-main-gift`, `podyglot-main-gift-a`); a version carries what its
sizes share (title, voiceover, length, the tap link and a store link with
its own campaign token), each video what differs (size, device,
orientation, bytes, SHA-256, url). Shown to a person, one section per
version, in `permalinks/index.html`.

- The catalogue's `permalinks.links` names them: product, campaign, variant,
  a or b, and the advert. `build.py` copies every cut of the advert (both
  orientations).
- **The address never changes; the video follows its advert** (the owner:
  "If I update the video the permalink will not change, it will point to an
  actual changes file"). Re-make the advert, run `build.py`, and the new cut
  is copied over its permalink; `permalinks.json` gives its new bytes and
  SHA-256. basecodex.com's host may serve the old video for up to 10
  minutes after a push, and a campaign that downloaded a copy keeps its copy.
- **A permalink is never deleted** (the owner, 21 Dec 2026: "The entire
  point of the permalink is that it is permanent. We are going to swap out
  the content of the permalinks while keeping the URLs pointing to
  *something*"). A new campaign takes over the existing addresses: point
  their `permalinks.links` at the new adverts, and add the new campaign's
  own addresses beside them. `build.py` keeps one it no longer lists, and
  reports it.
- **Stored once** (the owner, 8 Dec 2026: "rename the adverts that are the
  Sutherland ones ... so we store the video only once"): an advert's
  catalogue `file` (and its `alternate`'s) may be a path under `ads/`, such
  as `permalinks/podyglot-main-gift-a-1080x2348.mp4`, and the manifests
  point at it. The four Sutherland adverts' iPhone cuts live only there.
  `publish_adverts.py` (Podyglot repository) writes a re-made cut over such a
  file, keeping its name; the Advert Viewer fetches with its size in the
  address, so the host's 10 minute cache cannot hand it the old one.
- A permalink whose advert still names a library file is a second copy of its video, so it counts against GitHub Pages' 1 GB (1,000,000,000 bytes; `build.py` fails at it).

Each version comes in four sizes: iPhone upright (1080x2348) and on its
side (2348x1080), iPad on its side (2048x1536) and upright (1536x2048).
Thirty-two permalinks since 21 Dec 2026, two addresses for each of the four
New Year adverts' sixteen cuts:

| Permalink (campaign `main`, follows the current campaign) | Permalink (campaign `newyear`) | Advert |
|---|---|---|
| podyglot-main-gift-a | podyglot-newyear-resolution-a | New Year A: a resolution you'll keep |
| podyglot-main-gift-b | podyglot-newyear-resolution-b | New Year B: don't make French your resolution |
| podyglot-main-hook-a | podyglot-newyear-goal-a | New Year C: off to France in 2027 |
| podyglot-main-hook-b | podyglot-newyear-goal-b | New Year D: GCSE French this summer |

The `main` addresses date from 8 Dec 2026, when they served the four December
Sutherland adverts (Sutherland A, D, B and C in that order). The New Year
adverts are stored once as their `newyear` files, so each `main` file is a
second copy (the site is 544 MB).
