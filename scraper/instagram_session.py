import os
from playwright.async_api import async_playwright

STATE_FILE = "data/instagram_state.json"


class CookiesManager:

    async def ensure_login(self):
        if os.path.exists(STATE_FILE):
            print("✅ Sesión ya existe")
            return

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context()
            page = await context.new_page()

            await page.goto("https://www.instagram.com/accounts/login/")

            print("👉 Haz login manual (60s)")
            await page.wait_for_timeout(60000)

            await context.storage_state(path=STATE_FILE)

            print("✅ Sesión guardada")

            await browser.close()