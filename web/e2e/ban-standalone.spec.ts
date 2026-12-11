import { test, expect } from '@playwright/test'
import { readFile, mkdir, writeFile } from 'node:fs/promises'

const artifacts = process.env.DRAFT_UI_ARTIFACTS || '../reports/ban_repro_20261128/browser'

test('supplied game two auto picks a supported ban and history explains the demoted Ashe', async ({ page }) => {
  const original = JSON.parse(await readFile('../tests/fixtures/ban_pair_session.json', 'utf8'))
  const prefix = structuredClone(original)
  prefix.snapshot_id = null
  prefix.current.history = prefix.current.history.slice(0,4)
  const response = await page.request.post('/api/draft/view', {data: {session: prefix}})
  expect(response.status()).toBe(200)
  const data = await response.json()
  expect(data.recommendations[0].champion).toBe('Akali')
  expect(data.recommendations.some((r: {champion: string}) => r.champion === 'Ashe')).toBe(false)
  const auto = await page.request.post('/api/draft/action', {data: {session: data.session, auto: true}})
  expect(auto.status()).toBe(200)
  const afterAuto = await auto.json()
  expect(afterAuto.games.at(-1).bans.blue).toEqual(['Seraphine','Orianna','Akali'])
  // The original manually chosen Ashe is still reviewable, without rewriting it.
  original.snapshot_id = null
  original.current.history = original.current.history.slice(0,5)
  const history = await (await page.request.post('/api/draft/view', {data: {session: original}})).json()
  await page.goto('/#pro')
  await page.evaluate(session => localStorage.setItem('draft-lab-session-v1', JSON.stringify({version: 1, session})), history.session)
  await page.reload()
  await page.locator('.timeline-step').nth(4).click()
  const warning = page.getByTestId('ban-evidence-review')
  await expect(warning).toContainText('20/21')
  await expect(warning).toContainText('0 mẫu')
  await expect(page.getByTestId('configuration')).toContainText('Theo ngữ cảnh (Contextual)')
  await mkdir(artifacts, {recursive: true})
  await writeFile(`${artifacts}/corrected-prefix.json`, JSON.stringify(afterAuto, null, 2), 'utf8')
  await page.screenshot({path: `${artifacts}/standalone-warning.png`, fullPage: true})
})
