# Browser verification playbook

The point of this file: when you need to *see* the UI and the MCP browser is unavailable, you can
still verify quickly with your own headless Playwright. Screenshots answer "does it match the
design?"; **probes** (computed styles + console) answer "is it really X?" objectively, so you don't
ship on a guess or get fooled by a confident-but-wrong claim.

## Table of contents
1. Find a running dev server (and which worktree it serves)
2. Locate Playwright
3. Screenshot at multiple breakpoints + RTL
4. Probe computed styles and the console
5. Element-level crops for tight comparisons
6. Gotchas

## 1. Find a running dev server — and which code it serves

Multiple dev servers may be running, each from a different worktree. "Missing UI" is usually branch
divergence, not a bug — so bind the port to the actual checkout before trusting it:

```bash
lsof -nP -iTCP -sTCP:LISTEN | grep -iE 'node|next'        # find listening dev servers + PIDs
lsof -a -p <PID> -d cwd -Fn                                # print that server's working directory
```

If none serves your branch, start one in your worktree on a free port (e.g. Next: `npx nx dev
<project> --port=3020`, or the project's documented dev command), then wait for readiness without a
foreground sleep:

```bash
curl -s -o /dev/null -w "%{http_code}\n" --retry-connrefused --retry 40 --retry-delay 2 \
  --max-time 120 http://localhost:3020/
```

## 2. Locate Playwright

Prefer, in order: the repo's `node_modules/playwright`, then the npx cache:

```bash
ls node_modules/.bin/playwright 2>/dev/null
find ~/.npm/_npx -maxdepth 4 -type d -name playwright 2>/dev/null | head
ls ~/Library/Caches/ms-playwright 2>/dev/null   # browser binaries (macOS)
```

The bundled `scripts/screenshot.mjs` resolves Playwright from these locations automatically. If
none exists, `npx playwright@latest` will fetch it (slower, needs network).

Note: the playwright package is CommonJS — in an ESM script import the default and destructure:
`import pw from '…/playwright/index.js'; const { chromium } = pw;`

## 3. Screenshot at multiple breakpoints + RTL

Always capture **desktop (~1440)**, **mobile (~390)**, and an **RTL** route (`/ar/…`) for
Arabic-capable apps. Use `deviceScaleFactor: 2` for crisp text, `waitUntil: 'networkidle'`, and
scroll the full height first so lazy images/IntersectionObserver content loads:

```js
await page.evaluate(async () => {
  await new Promise((res) => {
    let y = 0;
    const step = () => {
      window.scrollBy(0, window.innerHeight); y += window.innerHeight;
      if (y < document.body.scrollHeight + window.innerHeight) setTimeout(step, 120);
      else { window.scrollTo(0, 0); setTimeout(res, 400); }
    };
    step();
  });
});
await page.screenshot({ path: out, fullPage: true });
```

Then read each PNG back (the Read tool renders images) and compare side-by-side with the Figma
frame for that breakpoint. `scripts/screenshot.mjs` does all of this — pass the URL and widths.

## 4. Probe computed styles and the console — the tie-breaker

When a claim is in doubt ("the section is light", "the chip has no icon"), don't argue from a
screenshot — measure it in the page. This catches real bugs and dismisses false positives:

```js
page.on('console', (m) => { if (m.type() !== 'log') warnings.push(`${m.type()}: ${m.text()}`); });
const data = await page.evaluate(() => {
  const find = (t) => [...document.querySelectorAll('h1,h2,h3,p')]
    .find((e) => e.textContent.trim().toLowerCase() === t.toLowerCase());
  const section = find('By the Numbers')?.closest('section');
  return {
    bg: section && getComputedStyle(section).backgroundColor,           // "is it really dark?"
    iconRendered: !!section?.querySelector('svg'),                       // "did the icon render?"
  };
});
// console warnings catch the silent failures — e.g. "Icon: no mapping for 'eco'"
```

A computed `rgb(34,34,34)` settles "dark vs light" definitively; an empty `svg` check + a console
warning settles "icon rendered" definitively. Capture this kind of evidence before claiming done.

## 5. Element-level crops for tight comparisons

For per-section fidelity, screenshot just the element rather than the whole page — locate it by a
heading's text and shoot its enclosing `section`:

```js
const el = (await page.evaluateHandle((t) => [...document.querySelectorAll('h2,h3')]
  .find((e) => e.textContent.trim() === t)?.closest('section'), 'Our Pillars')).asElement();
await el.scrollIntoViewIfNeeded();
await el.screenshot({ path: 'crop.png' });
```

(One caveat: a `position: fixed` header can paint over the top of an element crop — that's a capture
artifact, not a layout bug. Confirm with a probe if unsure.)

## 6. Gotchas

- **MCP browser locked** ("Browser is already in use… use --isolated"): expected when another
  session holds it. Don't block — drive your own Playwright as above.
- **Figma asset URLs are short-lived.** `curl` the screenshot URL to a file immediately; don't rely
  on it later.
- **Very tall full-page shots scale narrow.** For legibility, crop per section (step 5) or cap the
  capture height.
- **Lazy media.** If images are blank, you didn't scroll — run the full-height scroll first.
