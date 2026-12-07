import {expect,test} from '@playwright/test'

test('Tra giải ngoài trang hiện tại và lấy trang hai đúng năm',async ({page})=>{
  await page.route(/^https:/,r=>r.abort())
  await page.route('**/api/schedule/leagues?name=CKTG',r=>r.fulfill({json:{status:'ok',leagues:[{id:297,name:'Worlds'}]}}))
  await page.route('**/api/schedule?*',r=>{
    const q=new URL(r.request().url()).searchParams
    const found=q.get('period')==='past' && q.get('league_id')==='297' && q.get('year')==='2025'
    const first=q.get('page')==='1'
    const matches=Array.from({length:found?(first?25:16):0},(_,i)=>({id:i+(first?1:26),teams:['A','B'],logos:[],league:'Worlds',league_id:297,start:'2025-10-25T12:00:00Z'}))
    return r.fulfill({json:{status:'ok',matches,total:found?41:0,has_more:found&&first}})
  })
  await page.goto('/#schedule')
  await page.getByLabel('Năm thi đấu').selectOption('2025')
  await page.locator('.fixture-filter summary').click()
  await page.getByLabel('Tìm giải đấu').fill('CKTG')
  await page.getByRole('checkbox',{name:'Worlds',exact:true}).click()
  await expect(page.locator('.fixture-filter summary')).toHaveText('Worlds')
  await expect(page.locator('.fixture-card')).toHaveCount(25)
  await page.locator('.fixture-scroll').evaluate(el=>{el.scrollTop=el.scrollHeight})
  await expect(page.locator('.fixture-card')).toHaveCount(41)
})

test('Tải trước theo hướng cuộn và dùng lại trang đã lấy',async ({page})=>{
  let fetched=0
  await page.route(/^https:/,r=>r.abort())
  await page.route('**/api/schedule?*',r=>{
    const q=new URL(r.request().url()).searchParams
    const first=q.get('page')==='1'
    if(!first) fetched++
    const matches=Array.from({length:first?25:1},(_,i)=>({id:first?i+1:26,teams:['A','B'],logos:[],start:'2026-12-05T08:00:00Z'}))
    return r.fulfill({json:{status:'ok',has_more:first,matches}})
  })
  await page.goto('/#schedule')
  await page.getByRole('button',{name:'Sắp đấu',exact:true}).click()
  const box=page.getByRole('region',{name:'Danh sách trận theo ngày'})
  await expect(box.locator('article')).toHaveCount(25)
  await box.evaluate(el=>{el.scrollTop=Math.max(1,el.scrollHeight-el.clientHeight*2.2)})
  await expect.poll(()=>fetched).toBe(1)
  await expect(box.locator('article')).toHaveCount(25)
  await box.evaluate(el=>{el.scrollTop=el.scrollHeight})
  await expect(box.locator('article')).toHaveCount(26)
  expect(fetched).toBe(1)
})

test('Mở ở hôm nay và giữ vị trí khi kéo lên lấy lịch cũ',async ({page})=>{
  await page.clock.setFixedTime(new Date('2026-12-03T18:00:00Z'))
  const match=(id:number,date:string)=>({id,teams:['A','B'],league:'Giải',logos:[],status:'finished',start:date+'T08:00:00Z'})
  let finishPast!:()=>void
  const waiting=new Promise<void>(resolve=>{finishPast=resolve})
  await page.route(/^https:/,r=>r.abort())
  await page.route('**/api/schedule?*',async r=>{
    const params=new URL(r.request().url()).searchParams
    const period=params.get('period'), first=params.get('page')==='1'
    if(period==='past'&&!first) await waiting
    const matches=period==='past'?(first?[match(1,'2026-12-03')]:[match(2,'2026-12-02'),match(1,'2026-12-03')]):
      period==='upcoming'?[match(first?3:4,first?'2026-12-05':'2026-12-06')]:[]
    return r.fulfill({json:{status:'ok',matches,has_more:first&&period!=='running'}})
  })
  await page.goto('/#schedule')
  const box=page.getByRole('region',{name:'Danh sách trận theo ngày'})
  const nearest=box.locator('section').filter({has:page.getByRole('heading',{name:/3 tháng 12/})}).locator('article')
  await expect(nearest).toBeVisible()
  await expect(box.getByRole('heading',{name:/Hôm nay/})).toHaveCount(0)
  const y=async (el:typeof box)=>(await el.boundingBox())!.y
  const center=async (el:typeof box)=>{const r=(await el.boundingBox())!;return r.y+r.height/2}
  await expect.poll(async()=>Math.abs(await center(nearest)-await center(box))).toBeLessThan(3)
  const old=box.getByRole('heading',{name:/3 tháng 12/})
  const pos=await box.evaluate(el=>{el.scrollTop=0;return el.querySelector('h2')!.getBoundingClientRect().top})
  const loader=box.getByRole('img',{name:'Đang tải thêm trận'})
  await expect(loader).toBeInViewport()
  const ring=(await loader.boundingBox())!
  expect(ring.y+ring.height).toBeLessThanOrEqual(pos)
  for(const visible of [24,82]){
    await box.evaluate((el,h)=>{
      el.scrollTop+=el.firstElementChild!.getBoundingClientRect().bottom-el.getBoundingClientRect().top-h
    },visible)
    await expect.poll(async()=>{
      const icon=(await loader.boundingBox())!, frame=(await box.boundingBox())!
      const slot=(await box.locator('.fixture-load-status').first().boundingBox())!
      const top=Math.max(0,slot.y,frame.y)
      const bottom=Math.min(slot.y+slot.height,frame.y+frame.height,page.viewportSize()!.height)
      return icon.height<=bottom-top && Math.abs(icon.y+icon.height/2-(top+bottom)/2)<2
    }).toBe(true)
    if(visible===24) expect((await loader.boundingBox())!.height).toBeLessThan(40)
  }
  await box.evaluate(el=>{el.scrollTop=0})
  finishPast()
  await expect(box.locator('article')).toHaveCount(3)
  expect(Math.abs(await y(old)-pos)).toBeLessThan(3)
  await box.evaluate(el=>{el.scrollTop=el.scrollHeight})
  await expect(box.locator('article')).toHaveCount(4)
  await page.getByRole('button',{name:'Về trận gần nhất'}).click()
  await expect.poll(async()=>Math.abs(await center(nearest)-await center(box))).toBeLessThan(3)
})

test('Cuộn ở mép danh sách ngắn vẫn tự tải trang tiếp theo',async ({page})=>{
  const pages:number[]=[]
  let finishPage!:()=>void
  const waiting=new Promise<void>(resolve=>{finishPage=resolve})
  await page.route(/^https:/,route=>route.abort())
  await page.route('**/api/schedule?*',async route=>{
    const query=new URL(route.request().url()).searchParams
    const n=Number(query.get('page'))
    if(query.get('period')==='upcoming') pages.push(n)
    if(n===2) await waiting
    return route.fulfill({json:{status:'ok',has_more:n===1,matches:[{id:n,teams:['A','B'],logos:[],start:'2026-12-05T08:00:00Z'}]}})
  })
  await page.goto('/#schedule')
  await page.getByRole('button',{name:'Sắp đấu',exact:true}).click()
  const box=page.getByRole('region',{name:'Danh sách trận theo ngày'})
  await expect(box.locator('article')).toHaveCount(1)
  await expect(box.getByRole('button')).toHaveCount(0)
  expect(await box.evaluate(el=>el.scrollHeight===el.clientHeight)).toBe(true)
  await box.hover()
  await page.mouse.wheel(0,250)
  const spinner=page.getByRole('img',{name:'Đang tải thêm trận'})
  await expect(spinner).toBeVisible()
  const icon=(await spinner.boundingBox())!, frame=(await box.boundingBox())!
  expect(icon.width).toBeGreaterThanOrEqual(48)
  expect(Math.abs(icon.x+icon.width/2-frame.x-frame.width/2)).toBeLessThan(1)
  const lastDay=(await box.locator('.fixture-day').last().boundingBox())!
  expect(icon.y).toBeGreaterThanOrEqual(lastDay.y+lastDay.height)
  finishPage()
  await expect(box.locator('article')).toHaveCount(2)
  await expect(spinner).toHaveCount(0)
  expect(pages.filter(n=>n===2)).toHaveLength(1)
})

test('Tỷ số nằm đúng hàng đội, trận sắp đấu và trận thiếu kết quả',async ({page})=>{
  await page.route(/^https:/,route=>route.abort())
  const row={id:1,teams:['Đội A','Đội B'],logos:['/test-team.png',null],league:'Giải thử',start:'2026-12-01T17:30:00Z',format:3}
  await page.route('**/test-team.png',route=>route.fulfill({contentType:'image/png',body:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/avkAAAAASUVORK5CYII=','base64')}))
  await page.route('**/api/schedule?*',route=>{
    const period=new URL(route.request().url()).searchParams.get('period')
    const matches=period==='past'?[{...row,codes:['DA','DB'],stage:'Playoffs',status:'finished',scores:[0,2],games:[{id:8,number:1,winner:'Đội B',forfeit:false,start:null}]},{...row,id:2,league:'Giải khác',status:'finished',scores:null}]:
      period==='running'?[]:[{...row,status:'not_started',scores:null}]
    const selected=new URL(route.request().url()).searchParams.getAll('league_id')
    const scoped=matches.map(m=>({...m,league_id:m.id===2?2:1})).filter(m=>!selected.length||selected.includes(String(m.league_id)))
    return route.fulfill({json:{status:'ok',matches:scoped}})
  })
  for(const width of [320,390,760,768,1280]){
    await page.setViewportSize({width,height:800})
    await page.goto('about:blank')
    await page.goto('/#schedule')
    await page.getByRole('button',{name:'Sắp đấu',exact:true}).click()
    await expect(page.locator('.fixture-card footer')).toHaveText('Sắp đấu')
    await expect(page.locator('.fixture-team b')).toHaveCount(0)
    await page.getByRole('button',{name:'Đã diễn ra'}).click()
    const teams=page.locator('.fixture-card').first().locator('.fixture-team')
    await expect(teams.first().locator('b')).toHaveText('0')
    await expect(teams.last().locator('b.leading')).toHaveText('2')
    await expect.poll(()=>teams.first().locator('img').evaluate(img=>(img as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
    await expect(teams.last().locator('.fixture-emblem')).toHaveText('ĐB')
    const [first,second]=await page.locator('.fixture-card').evaluateAll(cards=>cards.map(card=>card.getBoundingClientRect().toJSON()))
    expect(second.top).toBeGreaterThanOrEqual(first.bottom)
    const centers=await page.locator('.fixture-card').first().locator('header strong, header span, .fixture-team strong, .fixture-emblem, .fixture-team b, footer').evaluateAll(items=>
      items.map(item=>{const box=item.getBoundingClientRect();return box.top+box.height/2}))
    expect(Math.max(...centers)-Math.min(...centers)).toBeLessThan(2)
    await expect(page.locator('.fixture-card').last()).toContainText('Chờ cập nhật tỷ số')
    await expect(teams.first().locator('strong')).toHaveText('DA')
    await expect(page.locator('.fixture-competition').first()).toContainText('Playoffs · BO3')
    await page.getByText('Xem 1 ván',{exact:true}).click()
    await expect(page.locator('.fixture-games li')).toContainText('Đội B thắng')
    await page.locator('.fixture-filter summary').click()
    await expect(page.locator('.fixture-filter label').first()).toHaveCSS('flex-direction','row')
    await page.getByLabel('Giải thử',{exact:true}).check()
    await expect(page.locator('.fixture-card')).toHaveCount(1)
    await page.locator('.fixture-filter summary').click()
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
    await page.getByRole('button',{name:'Đang đấu'}).click()
    await expect(page.getByRole('status')).toHaveText('Hiện chưa có trận đang đấu.')
  }
})
