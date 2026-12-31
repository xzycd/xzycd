const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
(async () => {
  const b = await chromium.launch({executablePath:process.argv[2]});
  try {
    const url = process.argv[3] || "http://127.0.0.1:8792/";
    for(const width of [340,825]) {
      const page = await b.newPage({viewport:{width,height:900}});
      const errors = [];
      page.on("pageerror", e=>errors.push(e.message));
      await page.goto(url+"studio.html");
      await page.waitForSelector("#play:enabled");
      for(const name of ["runner","sakura","seasonal","oni"]) {
        await page.selectOption("#theme",name);
        await page.waitForSelector("#svg:enabled");
        await page.locator("#art").evaluate(img=>img.decode());
        await page.fill("#ink","#aa4411");
        await page.locator("#size").press("ArrowLeft");
        for(const format of ["svg","png"]) {
          const [download] = await Promise.all([page.waitForEvent("download"),page.click("#"+format)]);
          const file = await fs.readFile(await download.path());
          assert(file.length>5000);
          if(format==="svg") {
            assert(file.includes("#aa4411") && file.includes("scale(0.99)"));
            assert(file.includes('class="handle"'));
          } else assert.equal(file.toString("ascii",1,4),"PNG");
        }
        await page.click("#reset");
      }
      await page.selectOption("#year","2021");
      assert.match(await page.innerText("#sum"),/^2 through/);
      await page.click("#play");
      await page.locator("canvas").press("Home");
      assert.match(await page.innerText("#day"),/2021-01-01/);
      await page.locator("canvas").press("ArrowRight");
      assert.match(await page.getAttribute("#open","href"),/2021-01-02/);
      assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
      await page.goto(url+"#runner");
      for (const theme of ["runner","oni","sakura","moth"]) {
        await page.click('nav a[href="#'+theme+'"]');
        await page.waitForFunction(t=>document.documentElement.dataset.theme===t &&
          document.querySelector("object").contentDocument?.querySelector("svg") &&
          [...document.images].every(i=>i.complete && i.naturalWidth),theme);
        await page.click("button",{position:{x:40,y:40}});
        await page.waitForFunction(()=>document.querySelector("object").contentDocument?.documentElement.classList.contains("purr"));
        assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
      }
      assert.deepEqual(errors,[]);
      await page.close();
    }
    console.log("Studio, file downloads, archive, preview links and taps passed");
  } finally {await b.close()}
})();
