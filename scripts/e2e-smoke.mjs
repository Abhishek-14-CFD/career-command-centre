import { chromium } from "playwright";

const baseURL = process.env.BASE_URL || "http://127.0.0.1:4173";
const errors = [];
const browser = await chromium.launch({ headless: true });
try {
  for (const viewport of [{ name: "desktop", width: 1440, height: 900 }, { name: "tablet", width: 820, height: 900 }, { name: "mobile", width: 390, height: 844 }]) {
    const page = await browser.newPage({ viewport: { width: viewport.width, height: viewport.height } });
    page.on("pageerror", error => errors.push(viewport.name + " page error: " + error.message));
    page.on("console", message => { if (message.type() === "error") errors.push(viewport.name + " console: " + message.text()); });
    page.on("requestfailed", request => errors.push(viewport.name + " request failed: " + request.url()));
    const response = await page.goto(baseURL, { waitUntil: "networkidle" });
    if (!response?.ok()) throw new Error(viewport.name + ": dashboard HTTP response was not successful");
    await page.waitForFunction(() => document.querySelector("#health")?.textContent !== "Checking…");
    const nav = page.locator(".nav button");
    if (await nav.count() !== 6) throw new Error(viewport.name + ": expected six navigation items");
    const pages = ["today", "jobs", "applications", "projects", "skills", "german"];
    for (const id of pages) {
      await page.locator('.nav button[data-page="' + id + '"]').click();
      if (!(await page.locator("#" + id).isVisible())) throw new Error(viewport.name + ": page not visible: " + id);
      if (await page.locator("#" + id).getAttribute("hidden") !== null) throw new Error(viewport.name + ": active page still hidden: " + id);
    }
    await page.locator('.nav button[data-page="jobs"]').click();
    await page.locator("#jobs").waitFor({ state: "visible" });
    await page.locator("#jobSearch").fill("supply chain");
    await page.locator("#trackFilter").selectOption("A");
    await page.locator("#laneFilter").selectOption("verify");
    if (!(await page.locator("#compareBtn").isDisabled())) throw new Error(viewport.name + ": compare should be disabled with no eligible job cards");
    await page.locator('.nav button[data-page="applications"]').click();
    await page.locator("#applications").waitFor({ state: "visible" });
    if (!(await page.locator("#appQuality").innerText()).includes("withheld pending reconciliation")) throw new Error(viewport.name + ": unreconciled application status is not shown");
    if ((await page.locator("#appTotal").innerText()).trim() !== "46" || (await page.locator("#appRejected").innerText()).trim() !== "15") throw new Error(viewport.name + ": preliminary application counts are not displayed correctly");
    await page.locator('.nav button[data-page="projects"]').click();
    await page.locator("#projects").waitFor({ state: "visible" });
    if (await page.locator("#projectList .project").count() < 1) throw new Error(viewport.name + ": project cards did not render");
    await page.locator('.nav button[data-page="german"]').click();
    await page.locator("#german").waitFor({ state: "visible" });
    if (!(await page.locator("#germanHistory").innerText()).toLowerCase().includes("not yet recorded")) throw new Error(viewport.name + ": missing German study history state");
    const overflow = await page.evaluate(() => ({ body: document.documentElement.scrollWidth, viewport: document.documentElement.clientWidth }));
    if (overflow.body > overflow.viewport + 1) throw new Error(viewport.name + ": horizontal page overflow " + JSON.stringify(overflow));
    await page.close();
  }
  if (errors.length) throw new Error(errors.join("\n"));
  console.log("Phase 7 browser smoke tests passed: desktop, tablet, mobile, six-page navigation, filters, empty states, privacy state, project rendering and horizontal overflow.");
} finally {
  await browser.close();
}
