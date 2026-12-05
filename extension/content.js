"use strict";

const SHORTS_PATH = /^\/shorts\/([A-Za-z0-9_-]+)/;

function watchUrlFor(url) {
  const match = SHORTS_PATH.exec(url.pathname);
  return match ? `${url.origin}/watch?v=${match[1]}` : null;
}

// rules.json catches full page loads; YouTube's in-page router never hits the network
// for navigation, so those have to be caught here.
function redirectIfShorts() {
  const target = watchUrlFor(location);
  if (target) location.replace(target);
}

redirectIfShorts();
document.addEventListener("yt-navigate-finish", redirectIfShorts);
document.addEventListener("state-navigateend", redirectIfShorts); // m.youtube.com
window.addEventListener("popstate", redirectIfShorts);

// Intercepting the click avoids briefly loading the Shorts player before the redirect.
window.addEventListener(
  "click",
  (event) => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
      return;
    }
    const link = event.target instanceof Element ? event.target.closest('a[href*="/shorts/"]') : null;
    if (!link) return;
    const target = watchUrlFor(new URL(link.href, location.href));
    if (!target) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    location.assign(target);
  },
  true,
);
