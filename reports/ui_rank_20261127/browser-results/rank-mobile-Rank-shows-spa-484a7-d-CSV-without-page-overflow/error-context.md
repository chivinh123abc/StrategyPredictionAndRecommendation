# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: rank.spec.ts >> mobile Rank shows sparse evidence, empty results and CSV without page overflow
- Location: e2e\rank.spec.ts:48:1

# Error details

```
Error: expect(received).toBeLessThan(expected)

Expected: < 5
Received:   10
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test'
  2  | import { mkdir, readFile } from 'node:fs/promises'
  3  | 
  4  | const artifacts = process.env.DRAFT_UI_ARTIFACTS || '../reports/ui_rank_20261127/browser'
  5  | 
  6  | test('Rank filters, named matchups, exports and return to saved Pro draft', async ({ page }) => {
  7  |   await page.goto('/')
  8  |   await expect(page.getByTestId('candidate-0')).toBeVisible()
  9  |   await page.getByTestId('candidate-0').click()
  10 |   const action = page.waitForResponse(response => response.url().endsWith('/api/draft/action'))
  11 |   await page.locator('.recommendations .action-row .primary').click()
  12 |   expect((await action).status()).toBe(200)
  13 |   await expect(page.getByTestId('candidate-0')).toBeEnabled()
  14 |   await page.getByRole('button', {name: 'Rank · Đối đầu', exact: true}).click()
  15 |   await expect(page.getByTestId('rank-row-0')).toBeVisible()
  16 |   await expect(page.getByTestId('rank-source')).toContainText('2.029')
  17 |   const enemy = (await page.getByTestId('rank-row-0').locator('strong').first().textContent())!
  18 |   const matchups = page.waitForResponse(response => response.url().endsWith('/api/rank/matchups') && response.request().postDataJSON().opponent === enemy)
  19 |   await page.getByLabel('Đối thủ Rank', {exact: true}).selectOption(enemy)
  20 |   const data = await (await matchups).json()
  21 |   expect(data.rows.length).toBeGreaterThan(0)
  22 |   expect(data.rows.every((row: {opponent: string; role: string}) => row.opponent === enemy && row.role === 'top')).toBe(true)
  23 |   await expect(page.getByTestId('rank-row-0')).toBeVisible()
  24 |   await expect(page.getByRole('complementary', {name: 'Chi tiết kèo Rank'})).toContainText('Wilson CI95')
  25 |   const filtered = page.waitForResponse(response => response.url().endsWith('/api/rank/matchups') && response.request().postDataJSON().platform === 'KR')
  26 |   await page.getByLabel('Máy chủ Rank', {exact: true}).selectOption('KR')
  27 |   const narrow = await (await filtered).json()
  28 |   expect(narrow.rows.every((row: {platforms: string[]}) => row.platforms.length === 1 && row.platforms[0] === 'KR')).toBe(true)
  29 |   await expect(page.getByRole('button', {name: '↓ Xuất bảng JSON'})).toBeEnabled()
  30 |   await mkdir(artifacts, {recursive: true})
  31 |   const downloaded = page.waitForEvent('download')
  32 |   await page.getByRole('button', {name: '↓ Xuất bảng JSON'}).click()
  33 |   const file = await downloaded
  34 |   expect(file.suggestedFilename()).toBe('draft-lab-rank.json')
  35 |   await file.saveAs(`${artifacts}/rank-export.json`)
  36 |   const exported = JSON.parse(await readFile(`${artifacts}/rank-export.json`, 'utf8'))
  37 |   expect(exported.filters.platform).toBe('KR')
  38 |   expect(exported.sources.rank_games).toBe(2029)
  39 |   expect(exported.snapshot_id).toMatch(/^[0-9a-f]{64}$/)
  40 |   expect(exported.sources.affects_main_score).toBe(false)
  41 |   expect(exported.returned_rows).toBe(exported.rows.length)
  42 |   await page.screenshot({path: `${artifacts}/rank-desktop.png`, fullPage: true})
  43 |   await page.getByRole('button', {name: 'Đấu giải · Draft', exact: true}).click()
  44 |   await expect(page.getByTestId('current-turn')).toContainText('cấm 1')
  45 |   expect(await page.evaluate(() => JSON.parse(localStorage.getItem('draft-lab-session-v1')!).session.current.history.length)).toBe(1)
  46 | })
  47 | 
  48 | test('mobile Rank shows sparse evidence, empty results and CSV without page overflow', async ({ page }) => {
  49 |   await page.setViewportSize({width: 390, height: 844})
  50 |   const catalog = await (await page.request.get('/api/rank/catalog')).json()
  51 |   const rare = catalog.champions.filter((c: {roles: string[]}) => c.roles.includes('top')).sort((a: {games: number}, b: {games: number}) => a.games - b.games)[0]
> 52 |   expect(rare.games).toBeLessThan(5)
     |                      ^ Error: expect(received).toBeLessThan(expected)
  53 |   await page.goto('/')
  54 |   await page.getByRole('button', {name: 'Rank · Đối đầu', exact: true}).click()
  55 |   await expect(page.getByTestId('rank-row-0')).toBeVisible()
  56 |   await page.getByLabel('Đối thủ Rank', {exact: true}).selectOption(rare.name)
  57 |   await expect(page.getByTestId('rank-empty')).toBeVisible()
  58 |   await page.getByRole('button', {name: 'Hiện cả kèo ít mẫu'}).click()
  59 |   await expect(page.getByTestId('rank-row-0')).toBeVisible()
  60 |   await expect(page.getByTestId('rank-sparse-warning')).toBeVisible()
  61 |   await expect(page.getByRole('button', {name: '↓ CSV'})).toBeEnabled()
  62 |   const downloaded = page.waitForEvent('download')
  63 |   await page.getByRole('button', {name: '↓ CSV'}).click()
  64 |   const file = await downloaded
  65 |   expect(file.suggestedFilename()).toBe('draft-lab-rank.csv')
  66 |   await mkdir(artifacts, {recursive: true})
  67 |   await file.saveAs(`${artifacts}/rank-export.csv`)
  68 |   expect(await readFile(`${artifacts}/rank-export.csv`, 'utf8')).toContain('win_ci95_low')
  69 |   expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  70 |   await page.screenshot({path: `${artifacts}/rank-mobile.png`, fullPage: true})
  71 |   await page.getByLabel('Số trận tối thiểu Rank', {exact: true}).selectOption('50')
  72 |   await expect(page.getByTestId('rank-empty')).toBeVisible()
  73 | })
  74 | 
  75 | test('Rank request failure permits retry and never exports stale rows', async ({ page }) => {
  76 |   await page.goto('/')
  77 |   await page.route('**/api/rank/matchups', route => route.fulfill({status: 503, json: {detail: 'Nguồn Rank tạm thời không đọc được'}}), {times: 1})
  78 |   await page.getByRole('button', {name: 'Rank · Đối đầu', exact: true}).click()
  79 |   await expect(page.getByRole('alert')).toContainText('Nguồn Rank tạm thời không đọc được')
  80 |   await expect(page.getByRole('button', {name: '↓ Xuất bảng JSON'})).toBeDisabled()
  81 |   await page.getByRole('button', {name: 'Thử lại', exact: true}).click()
  82 |   await expect(page.getByTestId('rank-row-0')).toBeVisible()
  83 |   await expect(page.getByRole('alert')).toHaveCount(0)
  84 | })
  85 | 
  86 | test('missing Rank snapshot has an explicit empty state without fabricated tables', async ({ page }) => {
  87 |   const catalog = await (await page.request.get('/api/rank/catalog')).json()
  88 |   await page.route('**/api/rank/catalog', route => route.fulfill({json: {...catalog, status: 'no_data', champions: [], sources: {...catalog.sources, rank_games: 0, rank_observations: 0}}}))
  89 |   await page.goto('/')
  90 |   await page.getByRole('button', {name: 'Rank · Đối đầu', exact: true}).click()
  91 |   await expect(page.getByRole('heading', {name: 'Chưa có snapshot Rank'})).toBeVisible()
  92 |   await expect(page.getByTestId('rank-row-0')).toHaveCount(0)
  93 |   await expect(page.getByRole('button', {name: '↓ Xuất bảng JSON'})).toBeDisabled()
  94 |   await expect(page.getByLabel('Số trận tối thiểu Rank', {exact: true})).toBeDisabled()
  95 | })
  96 | 
```