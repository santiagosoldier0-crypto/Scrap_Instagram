import asyncio
import json
import re
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright


class InstagramScraper:

    def __init__(self, cookies_path="cookies.json"):
        self.cookies_path = cookies_path

    # ─────────────────────────────
    # PARSE NUMBERS CORRECTO
    # ─────────────────────────────
    def parse_number(self, text):
        if not text:
            return 0

        text = text.lower().replace("\xa0", "").replace(" ", "")
        text = text.replace(",", ".")

        if "mil" in text or "k" in text:
            num = float(re.findall(r"\d+\.?\d*", text)[0])
            return int(num * 1000)

        if "m" in text:
            num = float(re.findall(r"\d+\.?\d*", text)[0])
            return int(num * 1_000_000)

        nums = re.findall(r"\d+", text)
        return int(nums[0]) if nums else 0

    # ─────────────────────────────
    # PERFIL
    # ─────────────────────────────
    async def get_profile(self, page, username):

        await page.goto(f"https://www.instagram.com/{username}/")
        await page.wait_for_timeout(4000)

        data = {
            "username": username,
            "followers": 0,
            "following": 0,
            "biography": ""
        }

        # followers / following usando title
        items = page.locator("header ul li")

        for i in range(await items.count()):
            li = items.nth(i)

            try:
                text = (await li.inner_text()).lower()

                span = li.locator("span[title]").first
                if await span.count():
                    raw = await span.get_attribute("title")
                    num = int(re.sub(r"[^\d]", "", raw))
                else:
                    raw = await li.inner_text()
                    num = self.parse_number(raw)

                if "seguidor" in text:
                    data["followers"] = num
                elif "seguido" in text:
                    data["following"] = num

            except:
                pass

        # bio
        try:
            bio = await page.locator("header section span").first.inner_text()
            data["biography"] = bio
        except:
            pass

        return data

    # ─────────────────────────────
    # LINKS POSTS
    # ─────────────────────────────
    async def get_links(self, page, username, limit=10):

        links = set()

        for _ in range(10):

            anchors = await page.locator("a").evaluate_all(
                "els => els.map(e => e.href)"
            )

            for a in anchors:
                if "/p/" in a or "/reel/" in a:
                    links.add(a.split("?")[0])

            if len(links) >= limit:
                break

            await page.mouse.wheel(0, 3000)
            await page.wait_for_timeout(2000)

        return list(links)[:limit]

    # ─────────────────────────────
    # SCRAP POST (USANDO API INTERNA)
    # ─────────────────────────────
    async def scrape_post(self, context, url):

        api = url + "/?__a=1&__d=dis"

        try:
            res = await context.request.get(api)
            data = await res.json()
        except:
            return {"url": url, "likes": 0, "comments": []}

        media = data.get("graphql", {}).get("shortcode_media")

        if not media:
            return {"url": url, "likes": 0, "comments": []}

        likes = media.get("edge_media_preview_like", {}).get("count", 0)

        comments_edges = media.get("edge_media_to_parent_comment", {}).get("edges", [])

        comments = []

        for c in comments_edges[:3]:
            txt = c["node"]["text"]

            if "http" in txt:
                comments.append("img")
            else:
                comments.append(txt)

        return {
            "url": url,
            "likes": likes,
            "comments": comments
        }

    # ─────────────────────────────
    # MAIN
    # ─────────────────────────────
    async def run(self, username):

        async with async_playwright() as p:

            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context()

            # cargar cookies
            if Path(self.cookies_path).exists():
                cookies = json.load(open(self.cookies_path))
                await context.add_cookies(cookies)

            page = await context.new_page()

            profile = await self.get_profile(page, username)
            links = await self.get_links(page, username)

            posts = []

            for link in links:
                post = await self.scrape_post(context, link)
                posts.append(post)

            result = {
                "scraped_at": datetime.utcnow().isoformat(),
                "profile": profile,
                "posts": posts
            }

            # guardar JSON
            with open(f"{username}.json", "w", encoding="utf-8") as f:
                json.dump(result, f, indent=4, ensure_ascii=False)

            await browser.close()

            print("\n✅ TERMINADO")
            print(json.dumps(result, indent=2, ensure_ascii=False))


# ─────────────────────────────
# RUN
# ─────────────────────────────
if __name__ == "__main__":
    scraper = InstagramScraper()
    asyncio.run(scraper.run("dilanesalvaje"))