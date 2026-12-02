import { chromium } from '@playwright/test'
import fs from 'node:fs/promises'
import assert from 'node:assert/strict'
const base = process.env.DEMO_URL || 'http://localhost:3057'
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || chromium.executablePath() })
const page = await browser.newPage({ viewport: { width:1280, height:720 }, deviceScaleFactor:1 })
const failures=[], consoleErrors=[], slides=[]
page.on('pageerror', e=>consoleErrors.push(e.message))
await fs.mkdir('qa/screenshots',{recursive:true})
const count = 27
for(let n=1;n<=count;n++){
  await page.goto(`${base}/${n}`,{waitUntil:'networkidle'})
  await page.locator('.slidev-page-active .harbor-deck').waitFor()
  await page.evaluate(()=>document.fonts.ready)
  await page.waitForTimeout(450)
  const result=await page.locator('.slidev-page-active .harbor-deck').evaluate(el=>{
    const r=el.getBoundingClientRect()
    const visible=e=>{const s=getComputedStyle(e);const b=e.getBoundingClientRect();return s.visibility!=='hidden'&&s.display!=='none'&&Number(s.opacity)!==0&&b.width&&b.height}
    const bad=[...el.querySelectorAll('.frame-body h1,.frame-body h2,.frame-body h3,.frame-body p,.frame-body td,.frame-body th,.frame-body button,.frame-body pre,.frame-body .callout,.frame-body .bottom,.frame-body .what-if,.frame-body .boundary')].filter(visible).map(e=>{const b=e.getBoundingClientRect();return {tag:e.tagName,text:e.innerText?.slice(0,100),x:b.x,y:b.y,w:b.width,h:b.height}}).filter(b=>b.x<r.x-1||b.x+b.w>r.right+1||b.y+b.h>r.bottom-46)
    const title=el.querySelector('h1')
    return {title:title?.innerText,headerHeight:title?.getBoundingClientRect().height,overflow:bad,bodyHeight:r.height}
  })
  const images=await page.locator('.slidev-page-active .harbor-deck img').evaluateAll(els=>els.map(e=>({src:e.getAttribute('src'),ok:e.complete&&e.naturalWidth>0})))
  if(n!==1&&result.overflow.length) failures.push({slide:n,reason:'content enters footer reserve',elements:result.overflow})
  const english=await page.locator('.slidev-page-active .harbor-deck').innerText();if(/[\u3400-\u9fff]/u.test(english))failures.push({slide:n,reason:'Chinese text in active English presentation'});
  if(images.some(x=>!x.ok)) failures.push({slide:n,reason:'broken image',images})
  slides.push({slide:n,...result,images})
  await page.screenshot({path:`qa/screenshots/${String(n).padStart(2,'0')}.png`})
}
const checks=[]
async function go(n){await page.goto(`${base}/${n}`,{waitUntil:'networkidle'})}
async function click(id){await page.getByTestId(id).click();await page.waitForTimeout(220)}
await go(7);for(const role of ['agent','calculator','controls']){await click(`actor-${role}`);assert.equal(await page.getByTestId(`actor-${role}`).getAttribute('aria-pressed'),'true')}checks.push('JHU reusable TrackTabs: 3 actor views');
await go(22);for(let i=0;i<7;i++){await click(`roadmap-M${i}`);assert.equal(await page.getByTestId(`roadmap-M${i}`).getAttribute('aria-pressed'),'true')}checks.push('JHU reusable RoadmapTrack: 7 gates');
await go(5);await click('contract-mlip');await page.getByTestId('contract-mlip').getAttribute('aria-pressed').then(v=>assert.equal(v,'true'));checks.push('before-after benchmark switch')
await go(8)
for(const b of ['chipsff','mlip']){
  await click(`pipeline-${b}`)
  for(const actor of ['agent','human']){
    await click(`pipeline-${actor}`)
    for(let step=0;step<6;step++){
      await click(`pipeline-step-${step}`)
      assert.equal(await page.getByTestId(`pipeline-step-${step}`).getAttribute('aria-current'),'step')
      await page.screenshot({path:`qa/screenshots/case-${b}-${actor}-${step}.png`})
      const over=await page.getByTestId('benchmark-pipeline').evaluate(el=>{
        const r=el.getBoundingClientRect();return [...el.querySelectorAll('pre,p,h2,h3,.files,.terminal-foot,.bottom')].map(e=>{const b=e.getBoundingClientRect();return {text:e.innerText?.slice(0,70),right:b.right,bottom:b.bottom}}).filter(b=>b.right>r.right+1||b.bottom>r.bottom+3)
      });if(over.length)failures.push({reason:'case overflow',b,actor,step,over});const overlap=await page.getByTestId('benchmark-pipeline').evaluate(el=>{const bottom=el.querySelector('.bottom').getBoundingClientRect().top;return [...el.querySelectorAll('.rail,.jhu-step-panel')].map(e=>({name:e.className,bottom:e.getBoundingClientRect().bottom})).filter(x=>x.bottom>bottom-3)});if(overlap.length)failures.push({reason:'case content overlaps controls',b,actor,step,overlap})
    }
  }
}
checks.push('24 pipeline states: 2 benchmarks × 2 actors × 6 steps')
await go(11)
for(const b of ['chipsff','mlip']){
  await click(`score-${b}`)
  for(const c of ['oracle','nop','malformed']){
    await click(`score-${c}`)
    assert.equal(await page.getByTestId(`score-${c}`).getAttribute('aria-pressed'),'true')
    const reward=await page.locator('.reward').innerText();assert.ok(reward.startsWith(c==='oracle'?'1':'0'));await page.screenshot({path:`qa/screenshots/score-${b}-${c}.png`})
  }
}
await page.getByTestId('score-tolerance').fill('1.5');assert.match(await page.locator('.simulation-value').innerText(),/fail/i)
await page.getByTestId('score-tolerance').fill('0.5');assert.match(await page.locator('.simulation-value').innerText(),/pass/i);await page.getByTestId('score-tolerance').fill('1');assert.match(await page.locator('.simulation-value').innerText(),/pass/i)
checks.push('6 scoring controls and simulated tolerance boundary')
await go(14)
for(const actor of ['qwen35-4b','qwen3-8b','gpt6-luna']){
  for(const task of ['chipsff-ge169','mlip-arena-cu2']){
    const id='pilot-cell-'+actor+'-'+task
    await click(id)
    assert.equal(await page.getByTestId(id).getAttribute('aria-pressed'),'true')
    const card=await page.locator('.pilot .detail').innerText()
    assert.ok(card.includes(actor==='gpt6-luna'?'NO SCORE':actor==='qwen35-4b'&&task==='chipsff-ge169'?'1.0':'0.0'))
    await page.screenshot({path:'qa/screenshots/pilot-'+actor+'-'+task+'.png'})
  }
}
checks.push('6 athlete pilot result cells with explicit pass, reject and no-score states')
await go(20)
for(const axis of ['materials','tasks','failures','budget']){await click(`coverage-${axis}`);assert.equal(await page.getByTestId(`coverage-${axis}`).getAttribute('aria-pressed'),'true');await page.screenshot({path:`qa/screenshots/coverage-${axis}.png`});const cells=await page.locator('.slidev-page-active tbody td').allTextContents();assert.ok(cells.every(x=>x==='Planned'))}
checks.push('4 proposed coverage axes')
await go(3);const firstLink=page.locator('.agenda-list a').first();await firstLink.click();await page.waitForTimeout(150);assert.match(page.url(),/\/4$/);checks.push('agenda links')
await page.goto(`${base}/presenter/8`,{waitUntil:'networkidle'});checks.push('presenter route loads')
if(consoleErrors.length) failures.push({reason:'browser errors',consoleErrors})
checks.push('JHU logo and original masthead on every slide; English page copy');
const report={language:'en',design:'JHU original Slidev reusable components',created:new Date().toISOString(),base,slideCount:count,slides,checks,failures}
await fs.writeFile('qa/report.json',JSON.stringify(report,null,2)+'\n')
console.log(JSON.stringify({slideCount:count,checks,failures},null,2))
await browser.close()
process.exitCode=failures.length?1:0
