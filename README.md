# No Shorts for YouTube

A small Chrome extension that removes YouTube Shorts:

- Hides Shorts shelves, Shorts in feeds, search results, recommendations and notifications, the Shorts entry in the sidebar, and the Shorts tab on channel pages.
- Opens any `/shorts/<id>` link in the normal video player (`/watch?v=<id>`) instead.

It has no settings, keeps no data and makes no network requests. It can only access `www.youtube.com` and `m.youtube.com`.

## Install

Works in Chrome, Chromium and other Chromium-based browsers (version 105 or later) on any OS.

1. Download `no-shorts-<version>.zip` from the [latest release](https://github.com/duviful/yt-no-shorts/releases/latest) and unzip it into a folder you'll keep (Chrome loads the extension from there).
2. Open `chrome://extensions` and switch on **Developer mode**.
3. Click **Load unpacked** and select the unzipped folder.

To update, unzip the new release over the same folder and click the reload icon on the extension's card in `chrome://extensions`.

To run the latest unreleased code instead, clone the repository and load its `extension/` folder; update with `git pull` and the reload icon.

## Layout

| File | Purpose |
| --- | --- |
| `extension/manifest.json` | Extension manifest (Manifest V3). |
| `extension/hide.css` | Selectors for every Shorts element that gets hidden. |
| `extension/content.js` | Redirects Shorts pages and links to the normal player during in-page navigation. |
| `extension/rules.json` | Redirects Shorts URLs opened directly (typed, bookmarked or from another site). |
| `extension/icons/` | Rendered icons (16, 32, 48, 128 px). |
| `assets/icon.svg`, `assets/icon-small.svg` | Icon sources: the first for 48 and 128 px, the second (no padding, simpler) for 16 and 32 px. |
| `scripts/render-icons.sh` | Renders the PNG icons from the SVG sources. |
| `scripts/validate.py` | Checks the manifest, referenced files, icon sizes, redirect rules and CSS syntax. Runs in CI. |
| `scripts/package.sh` | Builds the release zip of `extension/`. |

## When YouTube changes its layout

If Shorts start reappearing, open DevTools on the page, find the element wrapping the Shorts item, and add a selector for it to `extension/hide.css`. Prefer matching on links to `/shorts/` (`:has(a[href^="/shorts/"])`) over YouTube's internal class names, since those change more often.

## Icons

After editing an SVG in `assets/`, re-render the PNGs:

```sh
scripts/render-icons.sh
```

Requires `rsvg-convert` (librsvg).

## Checks

```sh
scripts/validate.py
```

CI (`.github/workflows/validate.yml`) runs this on every pull request and push to `main`, along with a JavaScript syntax check, `shellcheck` and a package build. Dependabot keeps the workflow's actions up to date. CI can't tell whether the selectors still match YouTube's current layout; that is checked by using the extension.

## Releasing

1. In a pull request, bump `version` in `extension/manifest.json` and merge it.
2. Tag the merged commit on `main` and push the tag:

   ```sh
   git tag v<version> && git push origin v<version>
   ```

The release workflow (`.github/workflows/release.yml`) checks that the tag matches the manifest version and is on `main`, runs the checks, and publishes a GitHub release with the zip and its SHA-256 checksum. The same zip is what gets uploaded to the Chrome Web Store.

To build the zip locally, run `scripts/package.sh`; it writes `dist/no-shorts-<version>.zip`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report Shorts that still show, open an issue with the **Shorts still showing** template. Report security problems privately as described in [SECURITY.md](SECURITY.md).

## License

MIT, see [LICENSE](LICENSE).
