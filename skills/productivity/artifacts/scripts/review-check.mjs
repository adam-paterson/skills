#!/usr/bin/env node
// Load a page the way the Artifact Server Review viewer and the Inbox preview do:
// a sandboxed srcdoc iframe under the viewer's CSP, which blocks scripts and
// styles from other hosts. Prints CSP violations and console errors, saves a
// screenshot, and exits 1 when there are any.
//
//   node review-check.mjs PAGE.html SHOT.png [--width 390]
//
// Run it from a folder where `npm i playwright` has been done.
// PLAYWRIGHT_CHROMIUM points at a chromium binary when the bundled one is missing.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

// Resolve playwright from the working directory, so it can live in a scratch folder.
const { chromium } = createRequire(`${process.cwd()}/`)('playwright');

const [page, shot, flag, width] = process.argv.slice(2);
if (!page || !shot) { console.error('usage: review-check.mjs PAGE.html SHOT.png [--width N]'); process.exit(2); }
// Copied from the server's /review-frame response; update if the server changes it.
const csp = "default-src 'none'; script-src 'self' 'unsafe-inline' https://*.adampaterson.me; " +
  "style-src 'self' 'unsafe-inline' https://*.adampaterson.me; img-src 'self' * data: blob:; " +
  "font-src * data:; media-src * data: blob:; connect-src https://*.adampaterson.me";

const browser = await chromium.launch(process.env.PLAYWRIGHT_CHROMIUM ? { executablePath: process.env.PLAYWRIGHT_CHROMIUM } : {});
const tab = await browser.newPage({ viewport: { width: flag === '--width' ? Number(width) : 390, height: 844 } });
const errors = [];
tab.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
tab.on('pageerror', (e) => errors.push(String(e)));
await tab.route('https://review.invalid/', (r) => r.fulfill({
  contentType: 'text/html',
  headers: { 'content-security-policy': csp },
  body: '<!doctype html><body style="margin:0"><iframe id="f" sandbox="allow-scripts" style="width:100%;height:100vh;border:0"></iframe>',
}));
await tab.goto('https://review.invalid/');
await tab.evaluate((html) => { document.getElementById('f').srcdoc = html; }, readFileSync(page, 'utf8'));
await tab.waitForTimeout(2500);
await tab.screenshot({ path: shot, fullPage: true });
await browser.close();
for (const e of errors) console.log(`error: ${e.slice(0, 200)}`);
console.log(errors.length ? `${errors.length} error(s); fix before publishing` : `clean; screenshot at ${shot}`);
process.exit(errors.length ? 1 : 0);
