import { test, expect } from '@playwright/test'
import { mkdir } from 'node:fs/promises'

const artifacts = process.env.DRAFT_UI_ARTIFACTS || '../reports/ban_pair_availability_20261127/browser'

test('a broken pair adds no second denial bonus and the base stays visible', async ({ page }) => {
  const session = {settings: {region: 'WLDS', blue_team: 'T1', red_team: 'Gen.G', ban_strategy: 'contextual', as_of: '2026-11-04'}, completed: [], current: {first_side: 'blue', swaps: [], history: [
    {side: 'blue', action: 'ban', champion: 'Rumble', role: null},
    {side: 'red', action: 'ban', champion: 'Seraphine', role: null},
  ]}}
  const response = await page.request.post('/api/draft/view', {data: {session, only_role: 'bot'}})
  expect(response.status()).toBe(200)
  const data = await response.json()
  await page.goto('/#pro')
  await page.evaluate(s => localStorage.setItem('draft-lab-session-v1', JSON.stringify({version: 1, session: s})), data.session)
  await page.reload()
  const manual = page.getByRole('region', {name: 'Chọn tướng thủ công'})
  await manual.getByLabel('Tìm tướng', {exact: true}).fill('Ashe')
  await manual.getByRole('button', {name: 'Ashe', exact: true}).click()
  await manual.getByRole('button', {name: 'Xác nhận cấm Ashe', exact: true}).click()
  await expect(page.locator('.timeline-step').nth(2)).toBeEnabled()
  const explain = page.waitForResponse(r => r.url().endsWith('/api/draft/explain'))
  await page.locator('.timeline-step').nth(2).click()
  const advice = (await (await explain).json()).advice
  const enemy = advice.ban_partner_availability.find((r: {side: string}) => r.side === 'enemy')
  expect(enemy.base_score).toBeGreaterThan(0)
  expect(enemy.base_preserved).toBe(true)
  expect(advice.ban_value_breakdown.enemy_pair_loss).toBe(0)
  expect(advice.ban_value_breakdown.enemy_base_loss).toBeGreaterThan(0)
  const details = page.getByTestId('ban-partner-availability')
  await expect(details).toBeVisible()
  await details.locator('summary').click()
  await expect(details).toContainText('Seraphine')
  await expect(details).toContainText('đã cấm/chọn/khóa')
  await expect(details).toContainText('Điểm nền giữ nguyên')
  const breakdown = page.getByTestId('ban-value-breakdown')
  await breakdown.locator('summary').click()
  await expect(breakdown).toContainText('Lợi ích phá cặp còn mở: 0.000')
  await expect(breakdown).toContainText('Chi phí tự cấm nền')
  await expect(page.getByTestId('configuration')).toContainText('Theo ngữ cảnh (Contextual)')
  await mkdir(artifacts, {recursive: true})
  await page.screenshot({path: `${artifacts}/blocked-partner.png`, fullPage: true})
})

test('an open pair has a separate denial value without subtracting base score', async ({ page }) => {
  const session = {settings: {region: 'WLDS', blue_team: 'T1', red_team: 'Gen.G', ban_strategy: 'contextual', as_of: '2026-11-04'}, completed: [], current: {first_side: 'blue', swaps: [], history: [
    {side: 'blue', action: 'ban', champion: 'Ashe', role: null},
  ]}}
  const response = await page.request.post('/api/draft/view', {data: {session}})
  expect(response.status()).toBe(200)
  const data = await response.json()
  await page.goto('/#pro')
  await page.evaluate(s => localStorage.setItem('draft-lab-session-v1', JSON.stringify({version: 1, session: s})), data.session)
  await page.reload()
  const explain = page.waitForResponse(r => r.url().endsWith('/api/draft/explain'))
  await page.locator('.timeline-step').nth(0).click()
  const advice = (await (await explain).json()).advice
  expect(advice.ban_value_breakdown.enemy_pair_loss).toBeGreaterThan(0)
  expect(advice.ban_partner_availability.find((r: {side: string}) => r.side === 'enemy').base_preserved).toBe(true)
  const details = page.getByTestId('ban-value-breakdown')
  await details.locator('summary').click()
  await expect(details).toContainText('Giá trị cặp tính một lần cho cả đội')
  await mkdir(artifacts, {recursive: true})
  await page.screenshot({path: `${artifacts}/open-pair.png`, fullPage: true})
})
