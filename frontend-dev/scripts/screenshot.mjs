#!/usr/bin/env node
/**
 * Headless multi-breakpoint screenshotter for design-to-code verification.
 *
 * Usage:
 *   node screenshot.mjs <url> [--out <dir>] [--widths 1440,390] [--name <prefix>] [--no-scroll]
 *
 * Examples:
 *   node screenshot.mjs http://localhost:3020/en/about
 *   node screenshot.mjs http://localhost:3020/ar/about --name about-rtl --widths 1440
 *
 * Captures a full-page PNG per width (default 1440 desktop + 390 mobile), at
 * deviceScaleFactor 2, after scrolling the full height so lazy / IntersectionObserver
 * content loads. Point it at the app's RTL route to capture RTL. Resolves Playwright from
 * the repo's node_modules or the npx cache; errors with an install hint if neither has it.
 */
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { homedir } from 'node:os';

function resolveChromium() {
  const require = createRequire(import.meta.url);
  const candidates = [];
  // 1) cwd node_modules (and a couple of levels up for monorepos)
  for (const base of [process.cwd(), join(process.cwd(), '..'), join(process.cwd(), '..', '..')]) {
    candidates.push(join(base, 'node_modules', 'playwright', 'index.js'));
    candidates.push(join(base, 'node_modules', 'playwright-core', 'index.js'));
  }
  // 2) npx cache (~/.npm/_npx/<hash>/node_modules/playwright)
  const npx = join(homedir(), '.npm', '_npx');
  if (existsSync(npx)) {
    for (const hash of readdirSync(npx)) {
      candidates.push(join(npx, hash, 'node_modules', 'playwright', 'index.js'));
    }
  }
  for (const p of candidates) {
    if (existsSync(p)) {
      const mod = require(p);
      return mod.chromium ?? mod.default?.chromium;
    }
  }
  // 3) bare specifier (works if installed/resolvable)
  try {
    return require('playwright').chromium;
  } catch {
    throw new Error(
      'Playwright not found. Install it (pnpm add -D playwright) or run via `npx playwright`.',
    );
  }
}

function parseArgs(argv) {
  const args = { url: null, out: process.cwd(), widths: [1440, 390], name: null, scroll: true };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--out') args.out = argv[++i];
    else if (a === '--widths') args.widths = argv[++i].split(',').map((n) => parseInt(n, 10));
    else if (a === '--name') args.name = argv[++i];
    else if (a === '--no-scroll') args.scroll = false;
    else if (!a.startsWith('--') && !args.url) args.url = a;
  }
  return args;
}

const args = parseArgs(process.argv.slice(2));
if (!args.url) {
  console.error('Usage: node screenshot.mjs <url> [--out dir] [--widths 1440,390] [--name prefix]');
  process.exit(1);
}
mkdirSync(args.out, { recursive: true });
const prefix = args.name || new URL(args.url).pathname.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') || 'page';

const chromium = resolveChromium();
const browser = await chromium.launch();
try {
  for (const width of args.widths) {
    const label = width >= 1024 ? 'desktop' : width >= 600 ? 'tablet' : 'mobile';
    const ctx = await browser.newContext({ viewport: { width, height: Math.round(width * 0.7) }, deviceScaleFactor: 2 });
    const page = await ctx.newPage();
    const resp = await page.goto(args.url, { waitUntil: 'networkidle', timeout: 90000 });
    if (args.scroll) {
      await page.evaluate(async () => {
        await new Promise((res) => {
          let y = 0;
          const step = () => {
            window.scrollBy(0, window.innerHeight);
            y += window.innerHeight;
            if (y < document.body.scrollHeight + window.innerHeight) setTimeout(step, 120);
            else { window.scrollTo(0, 0); setTimeout(res, 400); }
          };
          step();
        });
      });
      await page.waitForTimeout(500);
    }
    const file = join(args.out, `${prefix}-${label}-${width}.png`);
    await page.screenshot({ path: file, fullPage: true });
    console.log(`[${resp?.status() ?? '?'}] ${label} ${width}w -> ${file}`);
    await ctx.close();
  }
} catch (err) {
  console.error('screenshot failed:', err?.message ?? err);
  process.exitCode = 1;
} finally {
  await browser.close();
}
