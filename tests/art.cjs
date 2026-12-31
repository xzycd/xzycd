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

  await scene("runner/cat");
  const poses = await page.evaluate(async () => {
    const frames = [...document.querySelectorAll(".f")];
    const seen = new Set();
    for (let i = 0; i < 320; i++) {
      await new Promise(requestAnimationFrame);
      if (i === 110 || i === 200) document.documentElement.classList.toggle("purr");
      const active = frames.filter(frame => +getComputedStyle(frame).opacity > 0);
      if (active.length !== 1) throw Error(`${active.length} hounds at frame ${i}`);
      seen.add(active[0]);
    }
    return seen.size;
  });
  assert.equal(poses, 24);
  await page.emulateMedia({ reducedMotion: "reduce" });
  assert.equal(await page.locator(".f").evaluateAll(frames =>
    frames.filter(frame => +getComputedStyle(frame).opacity > 0).length), 1);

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
