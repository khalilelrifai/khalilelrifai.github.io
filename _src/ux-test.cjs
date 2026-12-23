// Behaviour checks for menus, contact buttons, folding groups, photos, reviews and pages without scripts.
// Runs from browser-test.cjs. axe-core is used when it is installed.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const site = JSON.parse(fs.readFileSync("_src/site.json", "utf8"));
const TEL = `a[href="tel:${site.phone_e164}"]`, SMS = `a[href="sms:${site.phone_e164}"]`;
const PHONES = [[320, 568], [360, 740], [390, 844], [430, 932]];

module.exports = async function (browser, base, paths, reviews) {
  const services = paths.filter(p => /^\/services\/.+\.html$/.test(p));
  const cities = site.service_areas.map(a => `/towing-${a.toLowerCase().replaceAll(" ", "-")}.html`);
  assert.equal(services.length, 12); assert.equal(cities.length, 9);
  const errors = [];
  const open = async (width, height, options = {}) => {
    const phone = width < 800;
    const context = await browser.newContext({ viewport: { width, height }, isMobile: phone, hasTouch: phone, ...options });
    const page = await context.newPage();
    page.on("pageerror", e => errors.push(e.message));
    await page.route("**/*", r => r.request().url().includes("/api/reviews") ? r.fulfill({ json: reviews }) : r.request().url().startsWith(base) ? r.continue() : r.abort());
    return page;
  };
  const jump = (page, y) => page.evaluate(async y => {
    scrollTo({ top: y === "end" ? document.documentElement.scrollHeight : y, behavior: "instant" });
    await new Promise(r => requestAnimationFrame(() => setTimeout(r, 260)));
  }, y);
  // A control counts only if a finger can hit it: on screen, 44 px, and nothing on top of it.
  const reachable = (page, selector) => page.evaluate(selector => [...document.querySelectorAll(selector)].some(a => {
    const r = a.getBoundingClientRect();
    if (r.height < 44 || r.width < 44 || r.top < 0 || r.bottom > innerHeight || r.left < 0 || r.right > innerWidth) return false;
    return a.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2));
  }), selector);

  // 1. On a phone, calling and texting are one tap away at every point of every page.
  for (const [width, height] of PHONES) {
    const page = await open(width, height);
    for (const path of paths) {
      await page.goto(base + path, { waitUntil: "load" });
      const length = await page.evaluate(() => document.documentElement.scrollHeight);
      for (const y of [0, height * .6, length / 2, "end"]) {
        await jump(page, y);
        for (const link of [TEL, SMS]) assert.ok(await reachable(page, link), `${path} at ${width}px, scrolled to ${y}: no usable ${link}`);
      }
      // Nothing at the end of the page hides behind the bar.
      const covered = await page.evaluate(() => { const bar = document.querySelector(".callbar").getBoundingClientRect(), last = document.querySelector(".footer-bottom").getBoundingClientRect(); return last.bottom > bar.top + 1; });
      assert.equal(covered, false, `${path} at ${width}px: the contact bar covers the end of the page`);
    }
    await page.context().close();
  }

  // 1b. The first phone screen, at the height that is left when the browser's own bars show.
  for (const [width, height] of [[360, 640], [390, 664]]) {
    const page = await open(width, height);
    const seen = selector => page.evaluate(selector => [...document.querySelectorAll(selector)].filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom <= innerHeight; }).length, selector);
    await page.goto(base + "/", { waitUntil: "load" });
    assert.equal(await seen("h1"), 1); assert.equal(await seen(".hero-rating a"), 1); assert.equal(await seen("#help-title"), 1);
    assert.ok(await seen(".problems a") >= 4, `homepage at ${width}px: four problems on the first screen`);
    for (const path of [...services, ...cities]) {
      await page.goto(base + path, { waitUntil: "load" });
      assert.equal(await seen(".page-hero h1"), 1, path); assert.equal(await seen(".hero-line"), 1, `${path} at ${width}px: 24/7 and the rating on the first screen`);
    }
    await page.context().close();
  }

  // 2. Every control on a phone is big enough. Links inside sentences are exempt.
  {
    const page = await open(390, 844);
    for (const path of paths) {
      await page.goto(base + path, { waitUntil: "load" });
      if (await page.locator(".live-reviews").count()) { await page.locator(".live-reviews").scrollIntoViewIfNeeded(); await page.locator(".gr-card").first().waitFor(); }
      const small = await page.evaluate(() => [...document.querySelectorAll("a,button,summary,select,textarea,input:not([type=hidden]):not(.hp)")].filter(el => {
        const r = el.getBoundingClientRect();
        if (!el.checkVisibility({ visibilityProperty: true }) || r.width < 2 || (r.height >= 43.5 && r.width >= 43.5)) return false;
        const text = el.closest("p,dd,li,figcaption");
        return !(el.tagName === "A" && text && text.textContent.trim().length > el.textContent.trim().length + 8) && !el.closest(".crumbs,.skip");
      }).map(el => `${el.textContent.trim().slice(0, 40)} ${Math.round(el.getBoundingClientRect().width)}x${Math.round(el.getBoundingClientRect().height)}`));
      assert.deepEqual(small, [], `${path}: controls under 44 px`);
    }
    await page.context().close();
  }

  // 2b. No word sticks out of its button, tile, heading or table cell at the widths where space is tight.
  for (const width of [320, 360, 700, 900, 1180]) {
    const page = await open(width, 900);
    for (const path of paths) {
      await page.goto(base + path, { waitUntil: "load" });
      const clipped = await page.evaluate(() => {
        const out = new Set();
        for (const el of document.querySelectorAll("a,button,summary,h1,h2,h3,li,dt,dd,label,td,th,.panel,.plate")) {
          if (!el.checkVisibility({ visibilityProperty: true }) || el.closest(".sr-only,.skip,.gr-grid,.photos")) continue;
          const style = getComputedStyle(el), edge = el.getBoundingClientRect().right - parseFloat(style.paddingRight) - parseFloat(style.borderRightWidth);
          const texts = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), range = document.createRange();
          while (texts.nextNode()) {
            if (!texts.currentNode.data.trim() || texts.currentNode.parentElement.closest(".sr-only")) continue;
            range.selectNodeContents(texts.currentNode);
            for (const r of range.getClientRects()) if (r.right > edge + 1.5) out.add(texts.currentNode.data.trim().slice(0, 40));
          }
        }
        return [...out];
      });
      assert.deepEqual(clipped, [], `${path} at ${width}px: words stick out of their box`);
    }
    await page.context().close();
  }

  // 3. Phone menu: every service and city in two taps, the page behind it is out of the way, Escape returns to the button.
  {
    const page = await open(390, 844);
    await page.goto(base + "/about.html");
    const toggle = page.locator(".nav-toggle");
    await toggle.tap();
    assert.equal(await toggle.getAttribute("aria-expanded"), "true");
    assert.equal(await toggle.innerText(), "Close");
    assert.equal(await page.evaluate(() => document.querySelector("main").inert), true);
    for (const path of [...services, ...cities, "/", "/reviews.html", "/contact.html", "/pricing.html"]) assert.ok(await page.locator(`#nav a[href="${path}"]`).first().isVisible(), path + " is missing from the phone menu");
    await page.waitForTimeout(300);
    for (const link of [TEL, SMS]) assert.ok(await reachable(page, link), "contact bar must stay usable over the menu");
    await page.keyboard.press("Escape");
    assert.equal(await toggle.getAttribute("aria-expanded"), "false");
    assert.ok(await page.evaluate(() => document.activeElement.classList.contains("nav-toggle") && !document.querySelector("main").inert));
    await toggle.tap();
    await page.locator('#nav a[href="/services/winch-out-recovery.html"]').tap();
    await page.waitForURL("**/services/winch-out-recovery.html");
    await page.context().close();
  }

  // 4. Desktop menus: mouse, keyboard, Escape, one at a time, click outside.
  {
    const page = await open(1440, 900);
    await page.goto(base + "/reviews.html");
    const button = key => page.locator(`button[aria-controls="menu-${key}"]`), menu = key => page.locator(`#menu-${key}`);
    const expanded = async key => (await button(key).getAttribute("aria-expanded")) === "true" && await menu(key).isVisible();
    await button("services").focus(); await page.keyboard.press("Enter");
    assert.ok(await expanded("services"));
    for (const path of services) assert.ok(await menu("services").locator(`a[href="${path}"]`).isVisible(), path);
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(() => document.activeElement.getAttribute("href")), "/services/emergency-towing.html");
    await page.keyboard.press("Escape");
    assert.equal(await expanded("services"), false);
    assert.equal(await page.evaluate(() => document.activeElement.getAttribute("aria-controls")), "menu-services");
    await button("areas").click(); assert.ok(await expanded("areas"));
    for (const path of cities) assert.ok(await menu("areas").locator(`a[href="${path}"]`).isVisible(), path);
    await button("about").click(); assert.ok(await expanded("about") && !(await expanded("areas")));
    await page.mouse.click(700, 700); assert.equal(await expanded("about"), false);
    await page.mouse.move(700, 700); await page.locator('.nav-list a[href="/services/"]').first().hover(); await page.waitForTimeout(250);
    assert.ok(await expanded("services"), "resting the mouse opens the menu");
    await button("services").click(); assert.ok(await expanded("services"), "a click right after that must not close it");
    await page.mouse.move(700, 800); await page.waitForTimeout(400); assert.equal(await expanded("services"), false);
    // Using a link in the menu closes it, also when it leads to a place on the same page.
    await page.goto(base + "/about.html"); await button("about").focus(); await page.keyboard.press("Enter");
    await menu("about").locator('a[href="/about.html#photos"]').click(); assert.equal(await expanded("about"), false);
    // Leaving the menu with the keyboard closes it.
    await button("about").focus(); await page.keyboard.press("Enter");
    for (let i = 0; i < 5; i++) await page.keyboard.press("Tab");
    assert.equal(await expanded("about"), false);
    await page.context().close();
  }

  // 5. Folding groups are buttons on phones and plain headings on wide screens.
  {
    const page = await open(390, 844);
    await page.goto(base + "/");
    const fold = page.locator(".site-footer .fold").first(), control = fold.locator("button");
    assert.equal(await control.getAttribute("aria-expanded"), "false");
    assert.equal(await fold.locator("a").first().isVisible(), false);
    await control.focus(); await page.keyboard.press("Enter");
    assert.equal(await control.getAttribute("aria-expanded"), "true");
    assert.ok(await fold.locator("a").first().isVisible());
    // The Ontario disclosure is never folded away.
    assert.ok(await page.locator('.site-footer .operator a[href="/towing-rates.html"]').isVisible());
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.waitForFunction(() => !document.querySelector(".fold button"));
    assert.ok(await fold.locator("a").first().isVisible());
    await page.context().close();
  }

  // 6. Questions open with the keyboard. Photos open in a viewer that gives focus back.
  {
    const page = await open(1280, 900);
    await page.goto(base + "/");
    const question = page.locator(".faq summary").first();
    await question.focus(); await page.keyboard.press("Enter");
    assert.equal(await page.locator(".faq details").first().evaluate(d => d.open), true);
    const photos = page.locator("[data-photo]"), viewer = page.locator("dialog.viewer");
    const gallery = site.gallery.filter(i => !i.page_only);
    assert.equal(await photos.count(), gallery.length);
    await photos.nth(1).focus(); await page.keyboard.press("Enter");
    assert.ok(await viewer.isVisible());
    assert.match(await viewer.locator(".viewer-count").innerText(), new RegExp(`Photo 2 of ${gallery.length}`));
    assert.equal(await viewer.locator("img").getAttribute("alt"), gallery[1].alt);
    await page.keyboard.press("ArrowRight");
    assert.equal(await viewer.locator("img").getAttribute("alt"), gallery[2].alt);
    await viewer.locator('[data-step="-1"]').click();
    await page.keyboard.press("Escape");
    assert.equal(await viewer.isVisible(), false);
    assert.equal(await page.evaluate(() => [...document.querySelectorAll("[data-photo]")].indexOf(document.activeElement)), 1);
    // Reviews: one row with two buttons.
    await page.locator(".live-reviews").scrollIntoViewIfNeeded();
    await page.locator(".gr-card").first().waitFor();
    const row = page.locator(".gr-grid[role=region]"), next = page.locator(".gr-next"), previous = page.locator(".gr-prev");
    assert.ok(await previous.isDisabled());
    await next.click(); await page.waitForTimeout(700);
    assert.ok(await row.evaluate(el => el.scrollLeft > 50)); assert.equal(await previous.isDisabled(), false);
    assert.equal(await page.locator("#reviews .review-snapshot").count(), 0, "the dated rating gives way to the live one");
    await page.context().close();
  }

  // 7. The form: call and text stay on screen, the send button is never covered, a useless phone number is refused.
  {
    const page = await open(390, 700);
    await page.goto(base + "/contact.html#request");
    await page.locator("#f-where").tap();
    await page.waitForTimeout(400);
    assert.ok(await reachable(page, TEL), "call stays within reach while someone fills in the form");
    const names = await page.locator(".tow-form [name]").evaluateAll(els => els.map(e => e.name));
    assert.deepEqual(names.sort(), ["_honey", "_next", "_subject", "_template", "dropoff_location", "email", "message", "name", "phone", "pickup_location", "service"]);
    assert.equal(await page.locator("#f-service option").count(), services.length + 1);
    assert.equal(await page.locator(".tow-form").getAttribute("action"), "https://formsubmit.co/" + site.email);
    await page.locator('.tow-form button[type="submit"]').tap();
    assert.equal(await page.locator("#f-name").evaluate(i => i.matches(":invalid")), true, "a name is required");
    for (const [number, good] of [["647", false], ["abc", false], ["(647) 555-0100", true], ["+1 647 555 0100", true], ["6475550100", true]]) {
      await page.locator("#f-phone").fill(number);
      assert.equal(await page.locator("#f-phone").evaluate(i => i.checkValidity()), good, number);
    }
    await page.context().close();
  }

  // 8. Without scripts everything is still there: links, questions, photos, contact bar, form.
  {
    const page = await open(390, 844, { javaScriptEnabled: false });
    for (const path of ["/", "/contact.html", "/services/battery-boost.html"]) {
      await page.goto(base + path);
      assert.ok(await page.locator(".callbar").isVisible());
      for (const href of [...services, ...cities]) assert.ok(await page.locator(`.site-footer a[href="${href}"]`).isVisible(), `${path} without scripts: ${href}`);
    }
    await page.goto(base + "/reviews.html");
    assert.ok(await page.locator(`.review-snapshot a[href="${site.gbp_owner_share_url}"]`).isVisible());
    await page.context().close();
  }

  // 8b. A script that never arrives: after 3 seconds the contact bar and every link are there without it.
  {
    const page = await open(390, 664);
    await page.route("**/js/site.js*", () => {});
    await page.goto(base + "/", { waitUntil: "commit" });
    await page.waitForFunction(() => document.querySelector(".site-footer") && !document.documentElement.classList.contains("js"), null, { timeout: 8000 });
    await jump(page, 2500);
    for (const link of [TEL, SMS]) assert.ok(await reachable(page, link), "contact bar without the page script");
    for (const href of [...services, ...cities]) assert.ok(await page.locator(`.site-footer a[href="${href}"]`).isVisible(), href);
    await page.context().close();
  }

  // 8c. Files that change with a release carry its version. Phones get the small photo files.
  {
    const page = await open(390, 844, { deviceScaleFactor: 3 });
    for (const path of ["/towing-mississauga.html", "/"]) {
      await page.goto(base + path, { waitUntil: "load" });
      const files = await page.evaluate(() => [...document.querySelectorAll('script[src^="/js/"],link[rel=stylesheet][href^="/css/site"]')].map(f => f.getAttribute("src") || f.getAttribute("href")));
      assert.equal(files.length, 3); for (const file of files) assert.match(file, /\?v=\w+$/);
    }
    await page.locator("#photos").scrollIntoViewIfNeeded(); await page.waitForTimeout(500);
    assert.match(await page.evaluate(() => document.querySelector("[data-photo] img").currentSrc), /-640\.webp$/);
    await page.goto(base + "/towing-mississauga.html", { waitUntil: "load" });
    assert.match(await page.evaluate(() => document.querySelector(".page-photo img").currentSrc), /-640\.webp$/);
    await page.context().close();
  }

  // 8d. Reviews that take 2 seconds must not push the page away under a finger.
  for (const [width, height] of [[390, 844], [1440, 900]]) {
    const page = await open(width, height);
    await page.route("**/api/reviews*", async r => { await new Promise(done => setTimeout(done, 2000)); await r.fulfill({ json: reviews }); });
    await page.goto(base + "/", { waitUntil: "load" });
    await page.locator(".live-reviews").scrollIntoViewIfNeeded(); await page.waitForTimeout(600);
    const before = await page.locator("#photos").evaluate(el => el.offsetTop);
    await page.locator(".gr-card").first().waitFor(); await page.waitForTimeout(300);
    const moved = Math.abs(await page.locator("#photos").evaluate(el => el.offsetTop) - before);
    assert.ok(moved <= 90, `${width}px: late reviews moved the page by ${moved}px`);
    await page.context().close();
  }

  // 9. Google's reviews can fail. The dated rating stays and links to Google.
  {
    const page = await open(390, 844);
    await page.unroute("**/*");
    await page.route("**/*", r => r.request().url().includes("/api/reviews") ? r.fulfill({ status: 503, body: "{}" }) : r.request().url().startsWith(base) ? r.continue() : r.abort());
    await page.goto(base + "/");
    await page.locator(".live-reviews").scrollIntoViewIfNeeded();
    await page.getByText("temporarily unavailable").waitFor();
    assert.ok(await page.locator("#reviews .review-snapshot a").isVisible());
    await page.context().close();
  }
  assert.deepEqual(errors, []);
  console.log("PASS: contact within one tap at every scroll position, no clipped words, menus, folding groups, photo viewer, review row, form focus, pages without scripts");

  let axe;
  try { axe = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8"); } catch { console.log("SKIP: axe-core isn't installed"); return; }
  for (const [width, height] of [[390, 844], [1440, 900]]) {
    const page = await open(width, height, { reducedMotion: "reduce" });
    for (const path of [...paths, "/404.html", "/thank-you.html"]) {
      await page.goto(base + path, { waitUntil: "load" });
      await page.evaluate(axe);
      const found = await page.evaluate(async () => (await axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] })).violations.map(v => v.id + ": " + v.nodes[0].target));
      assert.deepEqual(found, [], `${path} at ${width}px`);
    }
    // Open states count too.
    await page.goto(base + "/");
    await page.locator(width < 1180 ? ".nav-toggle" : 'button[aria-controls="menu-services"]').click();
    await page.evaluate(axe);
    assert.deepEqual(await page.evaluate(async () => (await axe.run(document)).violations.map(v => v.id + ": " + v.nodes[0].target)), [], "open menu at " + width);
    await page.keyboard.press("Escape");
    await page.locator("[data-photo]").first().click();
    await page.evaluate(axe);
    assert.deepEqual(await page.evaluate(async () => (await axe.run("dialog.viewer")).violations.map(v => v.id + ": " + v.nodes[0].target)), [], "photo viewer at " + width);
    await page.context().close();
  }
  console.log(`PASS: axe-core finds nothing on ${paths.length + 2} pages at 2 widths, with menus and viewer open`);
};
