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
      for(const name of ["runner","sakura","seasonal","oni","moth"]) {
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
      // Still on moth. Every patch must name its own day on both wings, without restarting the wings.
      await page.locator("button").press("Enter");
      await page.waitForTimeout(2500);
      const list = await (await page.request.get(url+"moth/days.json")).json();
      const read = await page.evaluate(list=>{
        const art=document.querySelector("object"), svg=art.contentDocument, box=art.getBoundingClientRect();
        const at=svg.getElementById("wings").getScreenCTM(), seen=new Set();
        for(const [date,count,,path] of list) {
          // Aim at the widest row, since the thinnest are under a pixel on a phone.
          let left=0, y=0, x=0, row=0, run=0;
          for(const [,dx,dy,n] of path.matchAll(/m(-?[\d.]+) (-?[\d.]+)h(\d+)/gi)) {
            left+=+dx; y+=+dy;
            if(+n>run) [x,row,run]=[left,y,+n];
            left+=+n;
          }
          for(const side of [1,-1]) {
            const p=new DOMPoint(side*(x+run/2),row).matrixTransform(at);
            document.querySelector("button").dispatchEvent(new PointerEvent("pointermove",
              {clientX:p.x+box.left,clientY:p.y+box.top,pointerType:"mouse"}));
            const day=new Date(date).toLocaleDateString("en-GB",{timeZone:"UTC",day:"numeric",month:"short",year:"numeric"});
            const text=document.querySelector("#day").textContent;
            if(!text.startsWith((count||"No")+" ") || !text.endsWith(day)) throw Error(date+" reads "+text);
          }
          seen.add(date);
        }
        return seen.size;
      },list);
      assert(read>=365);
      const shot = ()=>page.locator("object").screenshot();
      const png = await shot();
      await page.locator("button").press("ArrowRight");
      assert.equal(await page.locator("#day a").count(),1);
      assert((await shot()).length>png.length*.8,"The wings dimmed when a day was chosen");
      await page.locator("button").press("Enter");
      assert.equal(await page.innerText("#day"),"");
      // Days that arrive after the visitor has moved on must not land on another theme.
      await page.route("**/days.json",async route=>{await new Promise(r=>setTimeout(r,700)); await route.continue().catch(()=>{})});
      await page.goto(url+"#runner");
      await page.click('nav a[href="#moth"]');
      await page.waitForTimeout(250);
      await page.click('nav a[href="#oni"]');
      await page.waitForTimeout(900);
      await page.locator("button").press("ArrowLeft");
      assert.equal(await page.innerText("#day"),"");
      assert.deepEqual(errors,[]);
      await page.close();
    }
    console.log("Studio, file downloads, archive, preview links and taps passed");
  } finally {await b.close()}
})();
