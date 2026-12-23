const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const base = "http://127.0.0.1:8000";
(async () => {
 const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH || undefined,args:['--no-sandbox']});
 try {
  const page = await browser.newPage({viewport:{width:375,height:812}});
  const errors=[];
  page.on("pageerror", e=>errors.push(e.message));
  await page.route("https://maps.google.com/**",r=>r.abort());
  // Mock API response; deliberately include HTML-looking review text to exercise safe rendering.
  await page.route("**/api/reviews", route => {
   assert.equal(route.request().method(), "POST");
   assert.equal(route.request().headers()["x-abr-reviews"], "1");
   return route.fulfill({json:{
    rating:4.7, userRatingCount:23, googleMapsURI:"https://www.google.com/maps",
    attributions:[], reviews:[{rating:5, text:"<img src=x onerror=alert(1)> " + "A useful test review. ".repeat(20),
     publishTime:"2026-11-01", authorAttribution:{displayName:"Test Reviewer",uri:"https://www.google.com/maps"}}]
   }});
  });
  const urls = fs.readFileSync("sitemap.xml","utf8").match(/<loc>[^<]+<\/loc>/g).map(s=>s.slice(5,-6).replace("https://abrprotowing.com",base));
  const guides = ["underground-towing","flatbed-towing","winch-out-recovery"].map(s=>"/services/"+s+".html");
  const areas = JSON.parse(fs.readFileSync("_src/site.json","utf8")).service_areas;
  const coverage = ["Greater Toronto Area, Ontario, Canada",...areas.map(a=>a+", ON")];
  const added = ["fuel-delivery","motorcycle-towing"].map(s=>"/services/"+s+".html");
  for(const path of [...guides,...added]) assert.ok(urls.includes(base+path),path);
  for (const width of [320,375,430,768,1024,1280,1920]) {
   await page.setViewportSize({width,height:900});
   for (const url of urls) {
    const response=await page.goto(url,{waitUntil:"domcontentloaded"});
    assert.equal(response.status(),200,url);
    assert.equal(await page.locator("h1").count(),1,url);
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2);
    assert.equal(overflow,false,"Horizontal overflow: "+width+" "+url);
    assert.ok(await page.locator('a[href="tel:+16478925167"]').first().count());
    assert.ok(await page.locator('a[href="sms:+16478925167"]').count(),url);
    const path = new URL(url).pathname;
    if(["/","/services/","/towing-mississauga.html","/towing-oakville.html","/pricing.html"].includes(path)){
      for(const guide of guides) assert.ok(await page.locator('main a[href="'+guide+'"]').count(),path+" → "+guide);
    }
    if(["/","/services/","/towing-mississauga.html","/pricing.html"].includes(path)){
      for(const guide of added) assert.ok(await page.locator('main a[href="'+guide+'"]').count(),path+" → "+guide);
    }
    if([...guides,...added].includes(path)){
      for(const href of ["tel:+16478925167","sms:+16478925167"]){
        assert.ok(await page.locator('.page-hero a[href="'+href+'"]').isVisible(),path+" "+href);
      }
      const graph=JSON.parse(await page.locator('script[type="application/ld+json"]').first().textContent())["@graph"];
      const service=graph.find(item=>item["@type"]==="Service");
      assert.equal(service.url,"https://abrprotowing.com"+path);
      assert.equal(service.provider["@id"],"https://abrprotowing.com/#business");
      assert.deepEqual(service.areaServed.map(a=>a.name).sort(),[...coverage].sort());
      const faq=graph.find(item=>item["@type"]==="FAQPage").mainEntity;
      const sections=page.locator(".faq details");
      assert.equal(await sections.count(),faq.length);
      for(const [i,entry] of faq.entries()){
        assert.equal(await sections.nth(i).locator("summary").textContent(),entry.name);
        assert.equal(await sections.nth(i).locator("p").textContent(),entry.acceptedAnswer.text);
      }
      if(width===375 || width===1280){
        await page.screenshot({path:"browser-evidence/"+path.split("/").pop().replace(".html","-"+width+".png"),fullPage:true});
      }
    }
   }
   await page.goto(base+"/",{waitUntil:"load"});
   if(await page.locator(".nav-toggle").isVisible()){
    await page.locator(".nav-toggle").click();
    assert.equal(await page.locator(".nav-toggle").getAttribute("aria-expanded"),"true");
    assert.ok(await page.locator("#nav a").first().isVisible());
    await page.locator(".nav-toggle").click();
    assert.equal(await page.locator(".nav-toggle").getAttribute("aria-expanded"),"false");
   }
   await page.screenshot({path:"browser-evidence/home-"+width+".png",fullPage:true});
  }
  console.log("PASS: specialty guide discovery, FAQ parity, service coverage and phone/SMS actions");
  await page.goto(base+"/reviews.html");
  assert.ok(await page.locator('a[href="https://share.google/GNsj14FYJZ46z7Qpz"]').count());
  assert.equal(await page.locator(".live-reviews").count(),1,"Live reviews must be configured");
  assert.equal(await page.locator(".live-reviews").getAttribute("data-place"),"ChIJgyIjHDrhvq4R4Gz5Axv73Us");
  assert.ok(await page.locator('a[href="https://g.page/r/CeBs-QMb-91LEAE/review"]').count());
  await page.locator(".live-reviews").scrollIntoViewIfNeeded();
  await page.locator(".google-results .gr-card").waitFor();
  assert.ok(await page.locator(".live-reviews > button").isHidden());
  assert.equal(await page.locator(".gr-number").innerText(),"4.7");
  assert.match(await page.locator(".gr-count").innerText(),/23 Google ratings/);
  assert.equal(await page.locator(".gr-expand").getAttribute("aria-expanded"),"false");
  await page.locator(".gr-expand").click();
  assert.equal(await page.locator(".gr-expand").getAttribute("aria-expanded"),"true");
  assert.equal(await page.locator(".gr-clamped").count(),0);
  await page.locator(".gr-expand").click();
  assert.equal(await page.locator(".gr-clamped").count(),1);
  assert.ok((await page.locator(".google-results").innerText()).includes("<img src=x onerror=alert(1)>"));
  assert.equal(await page.locator(".google-results img").count(),0);
  for(const width of [320,375,768,1280]){
    await page.setViewportSize({width,height:900});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2),false);
  }
  await page.screenshot({path:"browser-evidence/reviews-mocked.png",fullPage:true});
  // Form contract only: intercept the outbound request, never send a real message.
  await page.route("https://formsubmit.co/**",async r=>{
   assert.equal(r.request().method(),"POST");
   assert.match(r.request().postData(),/test/i);
   await r.fulfill({status:200,contentType:"text/html",body:"<h1>Mock form received</h1>"});
  });
  await page.goto(base+"/contact.html");
  await page.locator("#f-name").fill("Test Only");
  await page.locator("#f-phone").fill("6475550100");
  await page.locator("#f-where").fill("Test pickup");
  await page.locator('button[type="submit"]').click();
  await page.getByRole("heading",{name:"Mock form received"}).waitFor();
  assert.deepEqual(errors,[]);
  console.log("PASS: "+urls.length+" pages at 7 widths, mobile menu, phone CTA, Google fallback, mocked review rendering/XSS safety, intercepted contact form");

  const contact=await browser.newPage({viewport:{width:390,height:900}});
  const origin="https://abrprotowing.com";
  const cityPath="/towing-mississauga.html";
  const events=[];
  await contact.addInitScript(()=>{
    document.addEventListener("click",event=>{
      if(event.target.closest('a[href^="tel:"], a[href^="sms:"]')) event.preventDefault();
    },true);
  });
  await contact.route("**/*",async route=>{
    const req=route.request();
    const url=new URL(req.url());
    if(url.origin!==origin)return route.abort();
    if(url.pathname==="/api/contact-interaction"){
      const h=await req.allHeaders();
      assert.equal(h.origin,origin);
      assert.equal(h["sec-fetch-site"] ?? "same-origin","same-origin");
      assert.equal(h.referer,origin+"/");
      assert.ok(!h.cookie);
      events.push(req.postDataJSON());
      return route.fulfill({status:204});
    }
    if([cityPath,"/js/site.js","/css/site.css"].includes(url.pathname)){
      return route.fulfill({path:"."+url.pathname});
    }
    return route.abort();
  });
  await contact.goto(origin+cityPath+"?test=not-sent");
  // The page's own buttons come first; the bar takes over once they leave the screen.
  await Promise.all([
    contact.waitForResponse(origin+"/api/contact-interaction"),
    contact.locator('.page-hero a[href^="sms:"]').click()
  ]);
  await contact.evaluate(()=>scrollTo(0,1600));
  await Promise.all([
    contact.waitForResponse(origin+"/api/contact-interaction"),
    contact.locator('.callbar a[href^="tel:"]').dblclick()
  ]);
  await Promise.all([
    contact.waitForResponse(origin+"/api/contact-interaction"),
    contact.locator('.callbar a[href^="sms:"]').click()
  ]);
  assert.deepEqual(events.map(({id,...payload})=>{
    assert.match(id,/^[a-f0-9-]{36}$/);
    return payload;
  }),[
    {action:"sms_cta_click",path:cityPath,placement:"content"},
    {action:"phone_cta_click",path:cityPath,placement:"sticky"},
    {action:"sms_cta_click",path:cityPath,placement:"sticky"}
  ]);
  assert.notEqual(events[0].id,events[1].id);
  console.log("PASS: real browser click payloads, duplicate blocking and no personal fields, cookies or query strings");
  const sample=Array.from({length:5},(_,i)=>({rating:5,text:"Sample text for the layout. ".repeat(i%2?14:3),publishTime:"2026-11-01",googleMapsURI:"https://www.google.com/maps",
    authorAttribution:{displayName:"Test Reviewer "+i,uri:"https://www.google.com/maps"}}));
  await require("./ux-test.cjs")(browser,base,urls.map(url=>new URL(url).pathname),
    {rating:4.7,userRatingCount:23,googleMapsURI:"https://www.google.com/maps",attributions:[],reviews:sample});
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
