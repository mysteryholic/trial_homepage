import { expect, test } from "@playwright/test";

test("홈 진입과 상품 목록 → 상세", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "함께 사는 하루가 더 다정해지도록" })).toBeVisible();
  await page.getByRole("link", { name: "전체상품" }).click();
  await expect(page.getByRole("heading", { name: "오래 곁에 둘 물건" })).toBeVisible();
  await page.getByRole("link", { name: "가벼운 데일리 토트" }).first().click();
  await expect(page.getByRole("heading", { name: "가벼운 데일리 토트" })).toBeVisible();
});

test("장바구니 담기, 수량 변경, checkout stub 완료", async ({ page }) => {
  await page.goto("/products/daily-tote");
  await page.getByRole("button", { name: "장바구니" }).click();
  await expect(page.getByRole("heading", { name: "장바구니" })).toBeVisible();
  await page.locator(".quantity.small button").last().click();
  await page.getByRole("link", { name: "주문하기" }).click();
  await page.getByLabel("받는 분").fill("테스터");
  await page.getByLabel("이메일").fill("tester@example.com");
  await page.getByLabel("연락처").fill("010-0000-0000");
  await page.getByLabel("우편번호").fill("00000");
  await page.getByLabel("주소", { exact: true }).fill("서울시 테스트로 1");
  await page.getByRole("button", { name: /결제하기/ }).click();
  await expect(page.getByRole("heading", { name: "주문이 완료되었습니다" })).toBeVisible();
});

test("고객 로그인", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("아이디").fill("customer");
  await page.getByLabel("비밀번호").fill("demo1234");
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page.getByRole("heading", { name: "주문 내역", exact: true })).toBeVisible();
});
