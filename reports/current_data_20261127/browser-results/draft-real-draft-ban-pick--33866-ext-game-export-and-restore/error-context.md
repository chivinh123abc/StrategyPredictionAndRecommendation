# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: draft.spec.ts >> real draft: ban/pick, evidence, flex, undo, next game, export and restore
- Location: e2e\draft.spec.ts:4:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByTestId('candidate-0')
Expected: visible
Timeout: 30000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByTestId('candidate-0') with timeout 30000ms
  - waiting for getByTestId('candidate-0')

```

```yaml
- banner:
  - link "DRAFTLAB BAN / PICK WORKSPACE":
    - /url: "#"
  - text: Đấu giải · Bản chụp lịch sử
  - button "↓ Xuất JSON"
  - button "↻ Phiên mới" [disabled]
- heading "Mỗi lượt chọn, một căn cứ." [level=1]
- complementary:
  - text: THIẾT LẬP PHIÊN
  - heading "Draft của bạn" [level=2]
  - text: FEARLESS BO5 · Ván 1
  - button "1" [disabled]
  - button "2" [disabled]
  - button "3" [disabled]
  - button "4" [disabled]
  - button "5" [disabled]
  - text: Giải / khu vực
  - combobox "Giải / khu vực" [disabled]:
    - option "Worlds · WLDS"
    - option "LCK"
    - option "LPL"
    - option "LCP"
    - option "MSI"
    - option "EWC"
    - option "INTERNATIONAL"
    - option "ALL" [selected]
  - text: Đội xanh
  - combobox "Đội xanh" [disabled]:
    - option "My Team · Đội của tôi"
    - option "100 Thieves"
    - option "Anyone's Legend"
    - option "BNK FEARX"
    - option "Bilibili Gaming"
    - option "CTBC Flying Oyster"
    - option "Chiefs Esports Club"
    - option "Cloud9"
    - option "DN SOOPers"
    - option "Deep Cross Gaming"
    - option "DetonatioN FocusMe"
    - option "Dignitas"
    - option "Disguised"
    - option "Dplus Kia"
    - option "EDward Gaming"
    - option "FENNEL"
    - option "FURIA"
    - option "Fluxo W7M"
    - option "FlyQuest"
    - option "Fnatic"
    - option "Frank Esports"
    - option "Fukuoka SoftBank HAWKS gaming"
    - option "FunPlus Phoenix"
    - option "G2 Esports"
    - option "GAM Esports"
    - option "Galions"
    - option "Gen.G" [disabled]
    - option "GiantX"
    - option "Ground Zero Gaming"
    - option "HANJIN BRION"
    - option "Hanwha Life Esports"
    - option "Inferno Esports"
    - option "Invictus Gaming"
    - option "JD Gaming"
    - option "KT Rolster"
    - option "Karmine Corp"
    - option "Kiwoom DRX"
    - option "LGD Gaming"
    - option "LNG Esports"
    - option "LOUD"
    - option "LYON"
    - option "Leviatan"
    - option "LØS"
    - option "MGN Vikings Esports"
    - option "MVK Esports"
    - option "Movistar KOI"
    - option "Natus Vincere"
    - option "Ninjas in Pyjamas"
    - option "Nongshim RedForce"
    - option "Nothin'Here"
    - option "Oh My God"
    - option "PSG Talon"
    - option "QT DIG∞"
    - option "RED Canids"
    - option "Royal Never Give Up"
    - option "SK Gaming"
    - option "Saigon Dino"
    - option "Saigon Warriors"
    - option "Saving OCE"
    - option "Sentinels"
    - option "Shifters"
    - option "Shopify Rebellion"
    - option "Solary"
    - option "T1" [selected]
    - option "Team Gromp"
    - option "Team Heretics"
    - option "Team Liquid"
    - option "Team Secret"
    - option "Team Secret Whales"
    - option "Team Vitality"
    - option "Team WE"
    - option "ThunderTalk Gaming"
    - option "Top Esports"
    - option "Ultra Prime"
    - option "Vivo Keyd Stars"
    - option "Weibo Gaming"
    - option "paiN Gaming"
  - text: Đội đỏ
  - combobox "Đội đỏ" [disabled]:
    - option "My Team · Đội của tôi"
    - option "100 Thieves"
    - option "Anyone's Legend"
    - option "BNK FEARX"
    - option "Bilibili Gaming"
    - option "CTBC Flying Oyster"
    - option "Chiefs Esports Club"
    - option "Cloud9"
    - option "DN SOOPers"
    - option "Deep Cross Gaming"
    - option "DetonatioN FocusMe"
    - option "Dignitas"
    - option "Disguised"
    - option "Dplus Kia"
    - option "EDward Gaming"
    - option "FENNEL"
    - option "FURIA"
    - option "Fluxo W7M"
    - option "FlyQuest"
    - option "Fnatic"
    - option "Frank Esports"
    - option "Fukuoka SoftBank HAWKS gaming"
    - option "FunPlus Phoenix"
    - option "G2 Esports"
    - option "GAM Esports"
    - option "Galions"
    - option "Gen.G" [selected]
    - option "GiantX"
    - option "Ground Zero Gaming"
    - option "HANJIN BRION"
    - option "Hanwha Life Esports"
    - option "Inferno Esports"
    - option "Invictus Gaming"
    - option "JD Gaming"
    - option "KT Rolster"
    - option "Karmine Corp"
    - option "Kiwoom DRX"
    - option "LGD Gaming"
    - option "LNG Esports"
    - option "LOUD"
    - option "LYON"
    - option "Leviatan"
    - option "LØS"
    - option "MGN Vikings Esports"
    - option "MVK Esports"
    - option "Movistar KOI"
    - option "Natus Vincere"
    - option "Ninjas in Pyjamas"
    - option "Nongshim RedForce"
    - option "Nothin'Here"
    - option "Oh My God"
    - option "PSG Talon"
    - option "QT DIG∞"
    - option "RED Canids"
    - option "Royal Never Give Up"
    - option "SK Gaming"
    - option "Saigon Dino"
    - option "Saigon Warriors"
    - option "Saving OCE"
    - option "Sentinels"
    - option "Shifters"
    - option "Shopify Rebellion"
    - option "Solary"
    - option "T1" [disabled]
    - option "Team Gromp"
    - option "Team Heretics"
    - option "Team Liquid"
    - option "Team Secret"
    - option "Team Secret Whales"
    - option "Team Vitality"
    - option "Team WE"
    - option "ThunderTalk Gaming"
    - option "Top Esports"
    - option "Ultra Prime"
    - option "Vivo Keyd Stars"
    - option "Weibo Gaming"
    - option "paiN Gaming"
  - text: Đội chọn trước
  - combobox "Đội chọn trước" [disabled]:
    - option "T1 · Xanh" [selected]
    - option "Gen.G · Đỏ"
  - text: Cách gợi ý ban
  - combobox "Cách gợi ý ban" [disabled]:
    - option "Contextual · Theo ngữ cảnh" [selected]
    - option "Legacy · Theo lịch sử"
  - text: Mốc dữ liệu lịch sử
  - textbox "Mốc dữ liệu lịch sử" [disabled]
  - paragraph: Blue/Red chọn trước theo từng ván, có thể cùng bên suốt BO5. Không tự luân phiên.
  - paragraph: 0 tướng bị khóa từ các ván trước. Ban thường được đặt lại mỗi ván.
  - checkbox "Cho phép chọn thiếu bằng chứng (chỉ test)" [disabled]
  - text: Cho phép chọn thiếu bằng chứng (chỉ test)
- main:
  - text: VÁN 1 / 5
  - heading "Đang nạp lịch sử…" [level=2]
  - text: 0/20 lượt
  - region "Bảng đội xanh":
    - text: BLUE SIDE
    - strong: T1
    - text: B1 B2 B3 B4 B5 T Top
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ J Rừng
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ M Mid
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ B Xạ thủ
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ S Hỗ trợ
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ 0/5 vị trí Kéo thả tướng để đổi đường · Menu hỗ trợ bàn phím/chạm
  - region "Bảng đội đỏ":
    - text: RED SIDE
    - strong: Gen.G
    - text: B1 B2 B3 B4 B5 T Top
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ J Rừng
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ M Mid
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ B Xạ thủ
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ S Hỗ trợ
    - strong: Chưa chọn
    - text: Chưa có hồ sơ tuyển thủ 0/5 vị trí Kéo thả tướng để đổi đường · Menu hỗ trợ bàn phím/chạm
  - region "Gợi ý từ hệ thống":
    - text: LỰA CHỌN THAM KHẢO
    - heading "Sẵn sàng cho ván tiếp theo" [level=2]
  - heading "Diễn biến ván 1" [level=2]
  - button "← Hoàn tác ban/pick" [disabled]
  - paragraph: Bấm vào một lượt để tính lại bằng chứng từ trạng thái trước lượt đó.
- contentinfo: DRAFTLAB · Minh họa ứng dụng khoa học dữ liệu Công thức hiện hành · Rank chỉ là bằng chứng bổ sung · Không tối ưu toàn BO5
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test'
  2   | import { mkdir } from 'node:fs/promises'
  3   | 
  4   | test('real draft: ban/pick, evidence, flex, undo, next game, export and restore', async ({ page }) => {
  5   |   const browserErrors: string[] = []
  6   |   page.on('pageerror', error => browserErrors.push(error.message))
  7   |   await page.goto('/')
> 8   |   await expect(page.getByTestId('candidate-0')).toBeVisible()
      |                                                 ^ Error: expect(locator).toBeVisible() failed
  9   |   await expect(page.getByText('Mỗi lượt chọn, một căn cứ.')).toBeVisible()
  10  |   await expect(page.getByTestId('current-turn')).toContainText('cấm 1')
  11  |   await expect(page.getByRole('region', { name: 'Chọn tướng thủ công' })).toBeVisible()
  12  |   await expect(page.getByRole('region', { name: 'Gợi ý từ hệ thống' })).toBeVisible()
  13  |   await expect(page.getByTestId('configuration')).toContainText('current')
  14  |   const setupBox = await page.locator('.setup').boundingBox()
  15  |   const recommendationBox = await page.locator('.recommendations').boundingBox()
  16  |   const manualBox = await page.locator('.manual-choice').boundingBox()
  17  |   await expect(page.locator('.inspector')).toHaveCount(0)
  18  |   expect(setupBox!.y + setupBox!.height).toBeLessThan(recommendationBox!.y)
  19  |   expect(Math.abs(recommendationBox!.y - manualBox!.y)).toBeLessThan(2)
  20  |   expect(recommendationBox!.x).toBeLessThan(manualBox!.x)
  21  |   const boardsBox = await page.locator('.teams-grid').boundingBox()
  22  |   expect(recommendationBox!.x + recommendationBox!.width).toBeLessThan(boardsBox!.x)
  23  |   expect(boardsBox!.x + boardsBox!.width).toBeLessThan(manualBox!.x)
  24  | 
  25  |   const identity = await page.getByTestId('configuration').locator('code').textContent()
  26  | 
  27  |   async function commitSelection() {
  28  |     await page.getByTestId('candidate-0').click()
  29  |     const response = page.waitForResponse(r => r.url().endsWith('/api/draft/action'))
  30  |     await page.locator('.recommendations .action-row .primary').click()
  31  |     expect((await response).status()).toBe(200)
  32  |     await expect(page.getByTestId('candidate-0')).toBeEnabled()
  33  |   }
  34  | 
  35  |   const manual = page.getByRole('region', { name: 'Chọn tướng thủ công' })
  36  |   const firstBan = (await page.getByTestId('candidate-0').locator('.candidate-copy strong').textContent())!
  37  |   await manual.getByLabel('Tìm tướng').fill(firstBan)
  38  |   await manual.getByRole('button', { name: firstBan, exact: true }).click()
  39  |   const manualResponse = page.waitForResponse(r => r.url().endsWith('/api/draft/action'))
  40  |   await manual.getByRole('button', { name: `Xác nhận cấm ${firstBan}` }).click()
  41  |   expect((await manualResponse).status()).toBe(200)
  42  |   await expect(page.getByTestId('candidate-0')).toBeEnabled()
  43  |   for (let index = 0; index < 5; index++) await commitSelection()
  44  |   await expect(page.getByTestId('current-turn')).toContainText('chọn 1')
  45  |   const filtered = page.waitForResponse(r => r.url().endsWith('/api/draft/view'))
  46  |   await page.getByLabel('Lọc vị trí gợi ý').selectOption('mid')
  47  |   expect((await filtered).status()).toBe(200)
  48  |   await expect(page.getByTestId('candidate-0')).toBeEnabled()
  49  |   await commitSelection()
  50  |   await page.getByTestId('candidate-0').click()
  51  |   await expect(page.getByTestId('source-comparison').first()).toBeVisible()
  52  |   await expect(page.locator('.source-table').first()).toContainText('Pro')
  53  |   await expect(page.locator('.source-table').first()).toContainText('Rank')
  54  | 
  55  |   const blue = page.getByRole('region', { name: 'Bảng đội xanh' })
  56  |   const name = (await blue.locator('.role-slot.filled .slot-copy strong').textContent())!
  57  |   const swapped = page.waitForResponse(r => r.url().endsWith('/api/draft/swap'))
  58  |   await page.getByTestId('slot-blue-mid').dragTo(page.getByTestId('slot-blue-top'))
  59  |   expect((await swapped).status()).toBe(200)
  60  |   await expect(blue.locator('.role-slot').first()).toContainText(name)
  61  |   await expect(page.getByTestId('candidate-0')).toBeEnabled()
  62  | 
  63  |   const undone = page.waitForResponse(r => r.url().endsWith('/api/draft/view'))
  64  |   await page.getByRole('button', { name: /Hoàn tác ban\/pick/ }).click()
  65  |   expect((await undone).status()).toBe(200)
  66  |   await expect(blue.locator('.role-slot.filled')).toHaveCount(0)
  67  |   await commitSelection()
  68  |   await mkdir('../reports/ui_lane_revision', { recursive: true })
  69  |   await page.screenshot({ path: '../reports/ui_inspector_toggle/desktop.png', fullPage: true })
  70  | 
  71  |   const allowed = page.waitForResponse(r => r.url().endsWith('/api/draft/view'))
  72  |   await page.getByRole('checkbox', { name: /Cho phép chọn thiếu bằng chứng/ }).check()
  73  |   expect((await allowed).status()).toBe(200)
  74  |   await expect(page.getByRole('button', { name: 'Tự draft ván' })).toBeEnabled()
  75  |   await page.getByRole('button', { name: 'Tự draft ván' }).click()
  76  |   await expect(page.getByRole('button', { name: /Sang ván 2/ })).toBeVisible({ timeout: 120_000 })
  77  |   await expect(page.locator('.role-slot.filled')).toHaveCount(10)
  78  | 
  79  |   await expect(page.getByRole('button', { name: /Sang ván 2/ })).toBeDisabled()
  80  |   await page.getByLabel('Đội chọn trước ván tiếp theo').selectOption('blue')
  81  |   await page.getByRole('button', { name: /Sang ván 2/ }).click()
  82  |   await expect(page.getByTestId('current-turn')).toContainText('VÁN 2 / 5')
  83  |   await expect(page.getByTestId('current-turn')).toContainText('T1')
  84  |   await expect(page.locator('.setup .muted')).toContainText('10 tướng bị khóa')
  85  |   await page.getByLabel('Các ván draft').getByRole('button').nth(0).click()
  86  |   await expect(page.getByRole('complementary', { name: 'Bằng chứng gợi ý' })).toHaveCount(0)
  87  |   await page.getByLabel('Các ván draft').getByRole('button').nth(1).click()
  88  |   const downloaded = page.waitForEvent('download')
  89  |   await page.getByRole('button', { name: /Xuất JSON/ }).click()
  90  |   const exported = await downloaded
  91  |   expect(exported.suggestedFilename()).toBe('draft-lab-bo5.json')
  92  |   await exported.saveAs('../reports/ui_inspector_toggle/export.json')
  93  |   await page.reload()
  94  |   await expect(page.getByTestId('candidate-0')).toBeVisible()
  95  |   await expect(page.getByTestId('current-turn')).toContainText('VÁN 2 / 5')
  96  |   await page.setViewportSize({ width: 390, height: 844 })
  97  |   await page.screenshot({ path: '../reports/ui_inspector_toggle/mobile.png', fullPage: true })
  98  |   await expect(page.getByTestId('configuration').locator('code')).toHaveText(identity!)
  99  |   expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  100 |   expect(browserErrors).toEqual([])
  101 | })
  102 | 
  103 | test('changed snapshot preserves input export and can start a fresh session', async ({ page }) => {
  104 |   await page.goto('/')
  105 |   await expect(page.getByTestId('candidate-0')).toBeVisible()
  106 |   await page.evaluate(() => {
  107 |     const saved = JSON.parse(localStorage.getItem('draft-lab-session-v1')!)
  108 |     saved.session.snapshot_id = '0'.repeat(64)
```