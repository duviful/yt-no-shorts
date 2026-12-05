# Contributing

Thanks for helping. Most fixes here are small: YouTube changes its page structure, Shorts start showing again, and a selector needs updating.

## Reporting Shorts that still show

Open an issue with the **Shorts still showing** template. The page URL and a screenshot are the most useful things to include.

## Making a change

1. Fork the repository and create a branch.
2. Load the `extension/` folder as an unpacked extension (`chrome://extensions` → Developer mode → **Load unpacked**). After each edit, click the reload icon on the extension's card and refresh the YouTube tab.
3. Run the checks:

   ```sh
   scripts/validate.py
   node --check extension/content.js
   ```

4. Open a pull request. CI runs the same checks, and every pull request needs the maintainer's approval before it's merged.

## Guidelines

- **Selectors** go in `extension/hide.css`. Prefer matching links to Shorts (`:has(a[href^="/shorts/"])`) over YouTube's internal element names, which change more often. Make sure a new selector doesn't hide regular videos.
- **Keep the extension small.** It has no settings, stores nothing and makes no network requests of its own. Changes that need new permissions or collect data are unlikely to be accepted; open an issue to discuss first.
- **No dependencies or build step.** The files in `extension/` are what ships.
- **Don't change the version** in `manifest.json`; it's bumped when a release is made.
