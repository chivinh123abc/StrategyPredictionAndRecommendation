import {navigate} from './navigation'
import { test, expect } from '@playwright/test'
import { mkdir, readFile } from 'node:fs/promises'

const artifacts = process.env.DRAFT_UI_ARTIFACTS || '../reports/ui_rank_20261127/browser'

test('Rank filters, named matchups, exports and return to saved Pro draft', async ({ page }) => {
  await page.goto('/#pro')
  await expect(page.getByTestId('candidate-0')).toBeVisible()
  await page.getByTestId('candidate-0').click()
  const action = page.waitForResponse(response => response.url().endsWith('/api/draft/action'))
  await page.locator('.recommendations .action-row .primary').click()
  expect((await action).status()).toBe(200)
  await expect(page.getByTestId('candidate-0')).toBeEnabled()
  await navigate(page, 'Rank · Đối đầu')
  await expect(page.getByTestId('rank-row-0')).toBeVisible()
  await expect(page.getByTestId('rank-source')).toContainText('2.029')
  const enemy = (await page.getByTestId('rank-row-0').locator('strong').first().textContent())!
  const matchups = page.waitForResponse(response => response.url().endsWith('/api/rank/matchups') && response.request().postDataJSON().opponent === enemy)
  await page.getByLabel('Đối thủ Rank', {exact: true}).selectOption(enemy)
  const data = await (await matchups).json()
  expect(data.rows.length).toBeGreaterThan(0)
  expect(data.rows.every((row: {opponent: string; role: string}) => row.opponent === enemy && row.role === 'top')).toBe(true)
  await expect(page.getByTestId('rank-row-0')).toBeVisible()
  await expect(page.getByRole('complementary', {name: 'Chi tiết kèo Rank'})).toContainText('Wilson CI95')
  const filtered = page.waitForResponse(response => response.url().endsWith('/api/rank/matchups') && response.request().postDataJSON().platform === 'KR')
  await page.getByLabel('Máy chủ Rank', {exact: true}).selectOption('KR')
  const narrow = await (await filtered).json()
  expect(narrow.rows.every((row: {platforms: string[]}) => row.platforms.length === 1 && row.platforms[0] === 'KR')).toBe(true)
  await expect(page.getByRole('button', {name: '↓ Xuất bảng JSON'})).toBeEnabled()
  await mkdir(artifacts, {recursive: true})
  const downloaded = page.waitForEvent('download')
  await page.getByRole('button', {name: '↓ Xuất bảng JSON'}).click()
  const file = await downloaded
  expect(file.suggestedFilename()).toBe('draft-lab-rank.json')
  await file.saveAs(`${artifacts}/rank-export.json`)
  const exported = JSON.parse(await readFile(`${artifacts}/rank-export.json`, 'utf8'))
  expect(exported.filters.platform).toBe('KR')
  expect(exported.sources.rank_games).toBe(2029)
  expect(exported.snapshot_id).toMatch(/^[0-9a-f]{64}$/)
  expect(exported.sources.affects_main_score).toBe(false)
  expect(exported.returned_rows).toBe(exported.rows.length)
  await page.screenshot({path: `${artifacts}/rank-desktop.png`, fullPage: true})
  await navigate(page, 'Đấu giải · Draft')
  await expect(page.getByTestId('current-turn')).toContainText('cấm 1')
  expect(await page.evaluate(() => JSON.parse(localStorage.getItem('draft-lab-session-v1')!).session.current.history.length)).toBe(1)
})

test('mobile Rank shows sparse evidence, empty results and CSV without page overflow', async ({ page }) => {
  await page.setViewportSize({width: 390, height: 844})
  const catalog = await (await page.request.get('/api/rank/catalog')).json()
  const candidates = catalog.champions.filter((c: {roles: string[]}) => c.roles.includes('top')).sort((a: {games: number}, b: {games: number}) => a.games - b.games)
  let rare: {champion: string; opponent: string; games: number} | undefined
  for (const candidate of candidates) {
    const response = await page.request.post('/api/rank/matchups', {data: {role: 'top', champion: candidate.name, min_games: 1, limit: 100, snapshot_id: catalog.snapshot_id}})
    rare = (await response.json()).rows.find((row: {games: number}) => row.games < 5)
    if (rare) break
  }
  expect(rare).toBeDefined()
  await page.goto('/#pro')
  await navigate(page, 'Rank · Đối đầu')
  await expect(page.getByTestId('rank-row-0')).toBeVisible()
  await page.getByLabel('Tướng của bạn Rank', {exact: true}).selectOption(rare!.champion)
  await page.getByLabel('Đối thủ Rank', {exact: true}).selectOption(rare!.opponent)
  await expect(page.getByTestId('rank-empty')).toBeVisible()
  await page.getByRole('button', {name: 'Hiện cả kèo ít mẫu'}).click()
  await expect(page.getByTestId('rank-row-0')).toBeVisible()
  await expect(page.getByTestId('rank-sparse-warning')).toBeVisible()
  await expect(page.getByRole('button', {name: '↓ CSV'})).toBeEnabled()
  const downloaded = page.waitForEvent('download')
  await page.getByRole('button', {name: '↓ CSV'}).click()
  const file = await downloaded
  expect(file.suggestedFilename()).toBe('draft-lab-rank.csv')
  await mkdir(artifacts, {recursive: true})
  await file.saveAs(`${artifacts}/rank-export.csv`)
  expect(await readFile(`${artifacts}/rank-export.csv`, 'utf8')).toContain('win_ci95_low')
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await page.screenshot({path: `${artifacts}/rank-mobile.png`, fullPage: true})
  await page.getByLabel('Số trận tối thiểu Rank', {exact: true}).selectOption('50')
  await expect(page.getByTestId('rank-empty')).toBeVisible()
})

test('Rank request failure permits retry and never exports stale rows', async ({ page }) => {
  await page.goto('/#pro')
  await page.route('**/api/rank/matchups', route => route.fulfill({status: 503, json: {detail: 'Nguồn Rank tạm thời không đọc được'}}), {times: 1})
  await navigate(page, 'Rank · Đối đầu')
  await expect(page.getByRole('alert')).toContainText('Nguồn Rank tạm thời không đọc được')
  await expect(page.getByRole('button', {name: '↓ Xuất bảng JSON'})).toBeDisabled()
  await page.getByRole('button', {name: 'Thử lại', exact: true}).click()
  await expect(page.getByTestId('rank-row-0')).toBeVisible()
  await expect(page.getByRole('alert')).toHaveCount(0)
})

test('missing Rank snapshot has an explicit empty state without fabricated tables', async ({ page }) => {
  const catalog = await (await page.request.get('/api/rank/catalog')).json()
  await page.route('**/api/rank/catalog', route => route.fulfill({json: {...catalog, status: 'no_data', champions: [], sources: {...catalog.sources, rank_games: 0, rank_observations: 0}}}))
  await page.goto('/#pro')
  await navigate(page, 'Rank · Đối đầu')
  await expect(page.getByRole('heading', {name: 'Chưa có snapshot Rank'})).toBeVisible()
  await expect(page.getByTestId('rank-row-0')).toHaveCount(0)
  await expect(page.getByRole('button', {name: '↓ Xuất bảng JSON'})).toBeDisabled()
  await expect(page.getByLabel('Số trận tối thiểu Rank', {exact: true})).toBeDisabled()
})
