// Fetch a public page with headless Chrome; save its text and HTML (for the M7 source checks).
// Usage: node scripts/fetch_page.mjs <url> <out prefix>
// --no-sandbox: Ubuntu AppArmor blocks Chrome's user-namespace sandbox on this machine.
import puppeteer from 'puppeteer';
import fs from 'fs';
const [url, out] = process.argv.slice(2);
const browser = await puppeteer.launch({headless: 'shell', args: ['--no-sandbox']});
const page = await browser.newPage();
await page.setUserAgent('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0 Safari/537.36');
await page.goto(url, {waitUntil: 'networkidle2', timeout: 90000});
await new Promise((r) => setTimeout(r, 3000));
fs.writeFileSync(out + '.txt', await page.evaluate(() => document.body.innerText));
fs.writeFileSync(out + '.html', await page.content());
console.log('title:', await page.title(), 'final url:', page.url(), 'fetched:', new Date().toISOString());
await browser.close();
