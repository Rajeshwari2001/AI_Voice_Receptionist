import { expect, test } from "@playwright/test";

test("loads the polished dashboard shell", async ({ page }) => {
  await page.route("**/api/appointments", async (route) => {
    await route.fulfill({
      contentType: "application/json",
      json: [
        {
          id: "appointment-1",
          customer_name: "Avery Patient",
          contact_detail: "avery@example.com",
          start_at: "2027-01-04T09:00:00",
          service: "cleaning"
        }
      ]
    });
  });

  await page.goto("/");

  await expect(page.getByRole("heading", { name: "AI Voice Receptionist" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Appointments" })).toBeVisible();
  await expect(page.getByText("Avery Patient")).toBeVisible();
  await expect(page.getByRole("button", { name: "Start" })).toBeVisible();
  await expect(page.getByLabel("Conversation message")).toBeVisible();
});