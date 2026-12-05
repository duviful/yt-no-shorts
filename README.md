# No Shorts for YouTube

A small Chrome extension that removes YouTube Shorts:

- Hides Shorts shelves, Shorts in feeds, search results, recommendations and notifications, the Shorts entry in the sidebar, and the Shorts tab on channel pages.
- Opens any `/shorts/<id>` link in the normal video player (`/watch?v=<id>`) instead.

It has no settings, keeps no data and makes no network requests. It can only access `www.youtube.com` and `m.youtube.com`.

## Install

Works in Chrome, Chromium and other Chromium-based browsers (version 105 or later) on any OS.

1. Clone this repository.
2. Open `chrome://extensions` and switch on **Developer mode**.
3. Click **Load unpacked** and select the `extension/` folder.

To update, run `git pull` and click the reload icon on the extension's card in `chrome://extensions`.

## Layout

| File | Purpose |
| --- | --- |
| `extension/manifest.json` | Extension manifest (Manifest V3). |
| `extension/hide.css` | Selectors for every Shorts element that gets hidden. |
| `extension/content.js` | Redirects Shorts pages and links to the normal player during in-page navigation. |
| `extension/rules.json` | Redirects Shorts URLs opened directly (typed, bookmarked or from another site). |
| `scripts/package.sh` | Builds a zip of `extension/` for uploading to the Chrome Web Store. |

## When YouTube changes its layout

If Shorts start reappearing, open DevTools on the page, find the element wrapping the Shorts item, and add a selector for it to `extension/hide.css`. Prefer matching on links to `/shorts/` (`:has(a[href^="/shorts/"])`) over YouTube's internal class names, since those change more often.

## Packaging

```sh
scripts/package.sh
```

Writes `dist/no-shorts-<version>.zip`, ready to upload.

## License

MIT, see [LICENSE](LICENSE).
