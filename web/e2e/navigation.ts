import {expect, type Page} from '@playwright/test'

export async function navigate(page: Page, name: string) {
  const nav = page.getByRole('navigation', {name: 'Điều hướng chính'})
  const toggle = nav.getByRole('button', {name: 'Mở điều hướng'})
  if (await toggle.isVisible()) await toggle.click()
  await nav.getByRole('link', {name, exact: true}).click()
  await expect(nav.locator('[aria-current="page"]')).toHaveText(name)
}
