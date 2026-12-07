import {navigate} from './navigation'
import {test,expect} from '@playwright/test'

test('Hồ sơ Worlds 2014 lấy tướng từ hàng tuyển thủ',async ({page})=>{
  await page.goto('/#teams')
  await page.getByRole('combobox',{name:'Năm',exact:true}).selectOption('2014')
  await page.getByRole('combobox',{name:'Giải đấu',exact:true}).selectOption('WLDS')
  await page.locator('.team-directory a').filter({has:page.getByText('Royal Club',{exact:true})}).click()
  await expect(page.locator('.team-totals strong').first()).toHaveText('20')
  const cola=page.locator('.player-grid article').filter({has:page.getByRole('heading',{name:'Cola',exact:true})})
  await expect(cola).toContainText('20 ván')
  await expect(cola.getByRole('link',{name:/Ryze/})).toContainText('8 ván')
})

test('Tra cứu tướng, đổi thống kê và mở hồ sơ trên điện thoại',async ({page})=>{
  await page.setViewportSize({width:375,height:840})
  await page.goto('/#champions')
  const cards=page.locator('.champion-list a')
  const summary=await (await page.request.get('/api/site')).json()
  const area=summary.regions.find((r:{code:string})=>r.code==='LCK')
  await page.getByRole('combobox',{name:'Khu vực',exact:true}).selectOption(area.code)
  await expect(page.locator('.champion-head')).toContainText(area.games.toLocaleString('vi-VN'))
  await cards.first().click()
  await expect(page.getByRole('combobox',{name:'Khu vực',exact:true})).toHaveValue(area.code)
  await expect(page.locator('.champion-evidence ul li').first()).toContainText(area.code)
  await page.getByRole('link',{name:'Danh mục tướng'}).click()
  await page.getByRole('combobox',{name:'Khu vực',exact:true}).selectOption('ALL')
  await expect(page.getByRole('combobox',{name:'Năm',exact:true}).locator('option')).toHaveCount(1+Object.keys(summary.years).length)
  for(const width of [320,768,1440]){
    await page.setViewportSize({width,height:840})
    await expect(cards.first()).toBeVisible()
    const tops=await cards.first().locator('.champion-numbers b').evaluateAll(nodes=>nodes.map(n=>n.getBoundingClientRect().top))
    expect(Math.max(...tops)-Math.min(...tops)).toBeLessThan(1)
  }
  await page.setViewportSize({width:375,height:840})
  const year=Object.keys(summary.years).sort().at(-1)!
  await page.getByRole('combobox',{name:'Năm',exact:true}).selectOption(year)
  const annual=summary.years[year]
  await expect(page.getByRole('combobox',{name:'Patch',exact:true}).locator('option')).toHaveCount(1+Object.keys(summary.patches[year]).length)
  await expect(page.locator('.champion-head')).toContainText(annual.games.toLocaleString('vi-VN'))
  await page.getByLabel('Sắp xếp').selectOption('bans')
  await expect(cards.first()).toContainText('Ván cấm')
  await page.getByLabel('Vị trí').selectOption('mid')
  await expect(cards.first()).toContainText('Đường giữa')
  const href=await cards.first().getAttribute('href')
  const name=decodeURIComponent(href!.split('/')[1])
  const picks=annual.picks[name]??0
  const winrate=picks?((annual.wins[name]??0)*100/picks).toLocaleString('vi-VN',{maximumFractionDigits:1})+'%':'Chưa có mẫu'
  await expect(cards.first().locator('.champion-winrate b')).toHaveText(winrate)
  await cards.first().click()
  await expect(page.locator('.champion-profile')).toContainText('Tỷ lệ thắng khi chọn')
  const history=await (await page.request.get('/api/champions/'+encodeURIComponent(name)+'/history?year='+year)).json()
  await expect(page.locator('.champion-evidence ol li')).toHaveCount(history.teams.length)
  await expect(page.locator('.champion-evidence ul li').first()).toContainText(history.recent[0].team)
  const patch=Object.keys(summary.patches[year])[0]
  await page.getByRole('combobox',{name:'Patch',exact:true}).selectOption(year+'/'+patch)
  await expect(page.locator('.patch-history tbody tr')).toHaveCount(1)
  const stats=summary.patches[year][patch]
  await expect(page.locator('.patch-history td').first()).toHaveText((stats.picks[name]??0).toLocaleString('vi-VN'))
  await page.getByRole('link',{name:'Danh mục tướng'}).click()
  await expect(page.getByLabel('Vị trí')).toHaveValue('mid')
  await expect(page.getByRole('combobox',{name:'Năm',exact:true})).toHaveValue(year)
  await expect(page.getByRole('combobox',{name:'Patch',exact:true})).toHaveValue(year+'/'+patch)
  await expect(cards.first()).toContainText('Ván đã chơi')
  await page.getByLabel('Tìm theo tên').fill('zzzzzzzzz')
  await expect(cards).toHaveCount(0)
  await page.getByRole('button',{name:'Xóa bộ lọc'}).click()
  await expect(cards.first()).toBeVisible()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
})

test('Điều hướng co gọn theo chiều rộng và dùng được bằng bàn phím', async ({page}) => {
  await page.route(/^https:/, route => route.abort())
  const nav = page.getByRole('navigation', {name: 'Điều hướng chính'})
  const links = nav.locator('#site-links a')
  for (const width of [320, 390, 768, 1100, 1101, 1440]) {
    await page.setViewportSize({width, height: 900})
    await page.goto('/#library')
    const toggle = nav.getByRole('button')
    if (width <= 1100) {
      await expect(links.first()).toBeHidden()
      await toggle.focus()
      await page.keyboard.press('Enter')
      await page.keyboard.press('Escape')
      await expect(toggle).toBeFocused()
      await expect(toggle).toHaveAttribute('aria-expanded', 'false')
      await toggle.click()
    }
    await expect(links).toHaveCount(8)
    await expect(links.last()).toBeVisible()
    expect(await nav.evaluate(el => el.scrollWidth <= innerWidth)).toBe(true)
    await links.first().click()
    await expect(nav.locator('[aria-current="page"]')).toHaveAttribute('href', '#home')
    if (width <= 1100) await expect(links.first()).toBeHidden()
    await page.goBack()
    await expect(nav.locator('[aria-current="page"]')).toHaveAttribute('href', '#library')
  }
})

test('Trang chủ, hồ sơ và thư viện dùng dữ liệu cục bộ',async ({page})=>{
  await page.route(/^https?:\/\//,route=>new URL(route.request().url()).hostname==='127.0.0.1'?route.continue():route.abort())
  for(const width of [390,1440]){
    await page.setViewportSize({width,height:900})
    await page.goto('/')
    await expect(page.locator('.hero-lineup a')).toHaveCount(8)
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
    await page.locator('.hero-lineup a').first().click()
    await expect(page.locator('.profile dl')).toContainText('Ván được chọn')
    await navigate(page, 'Đội tuyển')
    const directory=page.locator('.team-directory')
    await expect(directory.locator('a').first()).toBeVisible()
    const aligned=await directory.evaluate(el=>{
      const rows=new Map<number,number[]>()
      for(const card of el.querySelectorAll('a')){
        const bounds=card.getBoundingClientRect()
        const positions=['.team-logo','small','.team-card-stats'].map(selector=>card.querySelector(selector)!.getBoundingClientRect().top)
        const first=rows.get(bounds.top)
        if(bounds.right>innerWidth||first?.some((y,i)=>Math.abs(y-positions[i])>1))return false
        rows.set(bounds.top,positions)
      }
      return true
    })
    expect(aligned).toBe(true)
    await page.getByRole('combobox',{name:'Giải đấu',exact:true}).selectOption('LCK')
    await page.getByRole('combobox',{name:'Năm',exact:true}).selectOption('2025')
    await page.getByLabel('Tìm theo tên').fill('T1')
    const logo=page.locator('.team-directory a').filter({has:page.getByText('T1',{exact:true})}).locator('.team-logo img')
    await expect.poll(()=>logo.evaluate(el=>(el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
    await page.locator('.directory a').filter({has:page.getByText('T1',{exact:true})}).click()
    await expect(page.locator('.club-pick')).toHaveCount(5)
    await expect.poll(()=>page.locator('h1 .team-logo img').evaluate(el=>(el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
    const teams=await (await page.request.get('/api/teams?year=2025&league=LCK')).json()
    const team=teams.find((row:{name:string})=>row.name==='T1')
    await expect(page.locator('.team-totals strong').first()).toHaveText(String(team.games))
    await expect(page.locator('.team-recent').first()).toContainText(team.recent[0].opponent)
    const players=await (await page.request.get('/api/teams/T1/players?year=2025&league=LCK')).json()
    await expect(page.locator('.player-grid article')).toHaveCount(players.length)
    await expect(page.locator('.player-grid article').first()).toContainText(players[0].name)
    await navigate(page, 'Thư viện')
    await page.getByRole('button',{name:'Kinh tế theo vị trí'}).click()
    await expect.poll(()=>page.locator('figure img').evaluate(el=>(el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
    expect((await page.request.get('/api/library/report')).ok()).toBe(true)
    await navigate(page, 'Đấu giải · Draft')
    await expect(page.getByTestId('candidate-0')).toBeVisible()
    await navigate(page, 'Rank · Đối đầu')
    await expect(page.getByTestId('rank-row-0')).toBeVisible()
  }
})
