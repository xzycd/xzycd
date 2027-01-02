// Run after rendering with playwright-core available and pass the path to Chromium.
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");

async function check(browser, narrow) {
  const page = await browser.newPage({ viewport: { width: narrow ? 340 : 825, height: 800 } });
  const scene = name => page.goto(pathToFileURL(
    `${process.argv[3] || "public"}/${name}${narrow ? "-small" : ""}.svg`
  ).href);
  const seek = ms => page.evaluate(time => {
    for (const animation of document.getAnimations()) {
      animation.pause();
      animation.currentTime = time;
    }
  }, ms);
  const opacity = selector => page.locator(selector).evaluate(node => +getComputedStyle(node).opacity);

  // Safari redraws the whole picture on every frame, so these two must come to a full stop.
  const moving = () => page.evaluate(() => document.getAnimations().filter(a => a.effect.getComputedTiming().progress !== null).length);
  const cover = () => page.locator(".pen path").evaluate(path => path.getBoundingClientRect().top / innerHeight);
  const rings = () => page.locator(".k").evaluateAll(rings => rings.filter(ring => ring.checkVisibility({ visibilityProperty: true })).length);
  await scene("source/cat");
  await seek(0);
  assert.ok(await cover() < 0.05);
  await seek(4500);
  assert.ok(await cover() > 0.1);
  await seek(9000);
  assert.equal(await moving(), 0);
  assert.ok(await cover() > 1);
  // A minute in, the page is deleted from the bottom and written again. Nothing is left after half an hour.
  await seek(59000);
  assert.equal(await moving(), 0);
  await seek(59600);
  assert.ok(await cover() > 0.1 && await cover() < 0.9);
  await seek(60020);
  assert.ok(await cover() < 0.05);
  await seek(69000);
  assert.ok(await cover() > 1);
  await seek(1900000);
  assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
  await scene("spiral/cat");
  const all = await page.locator(".k").count();
  await seek(0);
  assert.ok(await rings() < 3);
  await seek(9000);
  assert.equal(await moving(), 0);
  assert.equal(await rings(), all);

  await page.emulateMedia({ reducedMotion: "reduce" });
  await scene(narrow ? "oni/cat" : "oni/scene");
  assert.equal(await page.locator(".intro").isVisible(), false);
  await page.emulateMedia({ reducedMotion: "no-preference" });
  for (const [ms, state] of [[0, "black"], [1000, "partial"], [5000, "open"],
                              [11000, "partial"], [11900, "black"]]) {
    await seek(ms);
    const colors = await page.locator(".intro path").evaluateAll(paths =>
      [...new Set(paths.map(p => getComputedStyle(p).stroke))]);
    if (state === "partial") assert.ok(colors.length > 1);
    else assert.deepEqual(colors, [state === "black" ? "rgb(0, 0, 0)" : "rgba(0, 0, 0, 0)"]);
  }

  await scene("cat");
  await seek(28000);
  assert.equal(await opacity(".dream"), 1);
  assert.equal(await opacity(".calm"), 0);
  assert.ok(await page.evaluate(() => document.getAnimations().length < 100));
  await page.evaluate(() => document.documentElement.classList.add("purr"));
  assert.equal(await opacity(".dream"), 0);
  assert.equal(await opacity(".said"), 1);

  await scene("skeleton/cat");
  const entry = await page.evaluate(() => Math.max(...document.getAnimations()
    .map(animation => animation.effect.getComputedTiming())
    .filter(timing => timing.iterations !== Infinity).map(timing => timing.endTime)));
  const inside = () => page.evaluate(() => {
    const key = document.getElementById("key").getBoundingClientRect();
    const lock = document.getElementById("lock").getBoundingClientRect();
    return Math.max(0, Math.min(key.right, lock.right) - Math.max(key.left, lock.left));
  });
  await seek(0);
  assert.equal(await inside(), 0);
  await seek(entry);
  assert.ok(await inside() > 0);
  const pins = await page.locator(".pin").evaluateAll(pins => {
    const frame = document.documentElement.getBoundingClientRect();
    return [pins.length, pins.filter(pin => {
      const box = pin.getBoundingClientRect();
      return pin.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && box.width > 0 &&
        box.left >= frame.left && box.right <= frame.right && box.top >= frame.top && box.bottom <= frame.bottom;
    }).length];
  });
  assert.ok(pins[0] >= (narrow ? 26 : 52));
  assert.equal(pins[1], pins[0]);
  await page.close();
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.argv[2] });
  try {
    await Promise.all([check(browser, false), check(browser, true)]);
    console.log("Desktop and mobile artwork passed");
  } finally {
    await browser.close();
  }
})();
