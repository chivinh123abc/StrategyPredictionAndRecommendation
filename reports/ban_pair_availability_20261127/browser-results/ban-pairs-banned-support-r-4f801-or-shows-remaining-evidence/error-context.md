# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: ban-pairs.spec.ts >> banned support reduces bot pool allocation and the inspector shows remaining evidence
- Location: e2e\ban-pairs.spec.ts:6:1

# Error details

```
TypeError: Cannot read properties of undefined (reading 'ban_partner_availability')
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test'
  2  | import { mkdir } from 'node:fs/promises'
  3  | 
  4  | const artifacts = process.env.DRAFT_UI_ARTIFACTS || '../reports/ban_pair_availability_20261127/browser'
  5  | 
  6  | test('banned support reduces bot pool allocation and the inspector shows remaining evidence', async ({ page }) => {
  7  |   const session = {settings: {region: 'WLDS', blue_team: 'T1', red_team: 'Gen.G', ban_strategy: 'contextual', as_of: '2026-11-04'}, completed: [], current: {first_side: 'blue', swaps: [], history: [
  8  |     {side: 'blue', action: 'ban', champion: 'Rumble', role: null},
  9  |     {side: 'red', action: 'ban', champion: 'Seraphine', role: null},
  10 |   ]}}
  11 |   const response = await page.request.post('/api/draft/view', {data: {session, only_role: 'bot'}})
  12 |   expect(response.status()).toBe(200)
  13 |   const data = await response.json()
  14 |   const ashe = data.recommendations.find((r: {champion: string}) => r.champion === 'Ashe')
> 15 |   const enemy = ashe.ban_partner_availability.find((r: {side: string}) => r.side === 'enemy')
     |                      ^ TypeError: Cannot read properties of undefined (reading 'ban_partner_availability')
  16 |   expect(enemy.adjusted_score).toBeGreaterThan(0)
  17 |   expect(enemy.adjusted_score).toBeLessThan(enemy.base_score)
  18 |   await page.goto('/')
  19 |   await page.evaluate(s => localStorage.setItem('draft-lab-session-v1', JSON.stringify({version: 1, session: s})), data.session)
  20 |   await page.reload()
  21 |   const manual = page.getByRole('region', {name: 'Chọn tướng thủ công'})
  22 |   await manual.getByLabel('Tìm tướng', {exact: true}).fill('Ashe')
  23 |   await manual.getByRole('button', {name: 'Ashe', exact: true}).click()
  24 |   await manual.getByRole('button', {name: 'Xác nhận cấm Ashe', exact: true}).click()
  25 |   await expect(page.locator('.timeline-step').nth(2)).toBeEnabled()
  26 |   await page.locator('.timeline-step').nth(2).click()
  27 |   const details = page.getByTestId('ban-partner-availability')
  28 |   await expect(details).toBeVisible()
  29 |   await details.locator('summary').click()
  30 |   await expect(details).toContainText('Seraphine')
  31 |   await expect(details).toContainText('đã cấm/chọn/khóa')
  32 |   await expect(details).toContainText('Điểm pool gốc')
  33 |   await mkdir(artifacts, {recursive: true})
  34 |   await page.screenshot({path: `${artifacts}/blocked-partner.png`, fullPage: true})
  35 | })
  36 | 
```