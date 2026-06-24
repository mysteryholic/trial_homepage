import { expect, test } from "@playwright/test";

test("관리자 홈 블록 수정 후 preview/publish", async ({ page }) => {
  test.skip(!process.env.E2E_ADMIN, "관리자 브라우저 테스트는 E2E_ADMIN=1일 때 실행합니다.");
  const adminUrl = process.env.E2E_ADMIN_URL || "http://127.0.0.1:8000/admin/";
  await page.goto(adminUrl);
  await page.locator("#id_username").fill("admin");
  await page.locator("#id_password").fill("admin1234");
  await page.getByRole("button", { name: /로그인|sign in/i }).click();
  const homeResponse = await page.request.get("http://127.0.0.1:8000/api/cms/pages/home");
  const home = await homeResponse.json() as { id: number };
  await page.goto(`http://127.0.0.1:8000/admin/pages/${home.id}/edit/`);
  await expect(page.getByText("페이지 블록")).toBeVisible();
  await page.locator("#id_title").fill("홈");
  await expect(page.getByRole("button", { name: /미리보기|preview/i })).toBeVisible();
  await page.getByRole("button", { name: /더 많은 움직임|more actions/i }).click();
  const publish = page.getByRole("button", { name: /^(게시|publish)$/i });
  await expect(publish).toBeVisible();
  await publish.click();
  await expect.poll(async () => {
    const response = await page.request.get("http://127.0.0.1:8000/api/cms/pages/home");
    return (await response.json() as { title: string }).title;
  }).toBe("홈");
});
