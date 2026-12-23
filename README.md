# basecodex.com

The BaseCodex website. Static, served by GitHub Pages. No cookies, no
analytics, no third-party requests: every script, picture and video is
served from this repository.

- `index.html`: the home page, a grid of the apps (one for now: Podyglot).
- `podyglot/index.html`: the Podyglot product page. The launch splash
  (`splash.mp4`) plays behind everything; the App Store badge
  (`app-store-badge.svg`, Apple's own artwork) is locked in the top bar; each
  feature plays a recording from the app (`podyglot/media/*.mp4`) in a phone
  frame as it scrolls into view. A tour scrolls itself from piece to piece,
  saying each one's spiel (Serena Premium, rendered on an iPhone:
  `podyglot/voice/*.m4a`, shown as a caption until the visitor taps for
  sound), and loops back to the top for ever.
- `metalvsdust/index.html`: the page for Metal vs Dust (the iPhone game, in
  the retroarcade repository, apps/terrain3), `metalvsdust/support/` its
  support page and `metalvsdust/privacy/` its privacy policy; the App Store listing's marketing and support links. Its
  page is its two trailers alone (`media/teaser.mp4`, `gameplay.mp4`: the owner,
  23 Dec 2026); `style.css` is the support and privacy pages'.
- The recordings come from the app repository's
  `PodyglotUITests/WebsiteShotTests.swift` (`test_3_stepAndRecord`,
  `test_5_recordEarTraining`), recorded with `xcrun simctl io recordVideo`.
