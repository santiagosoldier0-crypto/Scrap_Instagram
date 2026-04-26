import asyncio
import json
import os
from datetime import datetime
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
from pathlib import Path

STATE_FILE = "data/instagram_state.json"


class InstagramScraper:

    def __init__(self):
        self.posts = []
        self.seen = set()

    # =========================
    # 👤 USER INFO (API REAL)
    # =========================
    async def get_user_info(self, page, username):

        try:
            data = await page.evaluate(f"""
                async () => {{
                    const res = await fetch(
                        "https://i.instagram.com/api/v1/users/web_profile_info/?username={username}",
                        {{
                            headers: {{
                                "x-ig-app-id": "936619743392459"
                            }}
                        }}
                    );
                    return await res.json();
                }}
            """)

            user = data["data"]["user"]

            return {
                "username": user["username"],
                "biography": user["biography"],
                "followers": user["edge_followed_by"]["count"],
                "following": user["edge_follow"]["count"],
                "posts": user["edge_owner_to_timeline_media"]["count"]
            }

        except:
            return {}

    # =========================
    # 📡 CAPTURAR POSTS (GRAPHQL)
    # =========================
    async def handle_response(self, response):

        if "graphql/query" not in response.url:
            return

        try:
            data = await response.json()
        except:
            return

        try:
            feed = data.get("data", {}).get(
                "xdt_api__v1__feed__user_timeline_graphql_connection"
            )

            if not feed:
                return

            for edge in feed.get("edges", []):
                node = edge.get("node", {})

                post_id = node.get("id")
                if not post_id or post_id in self.seen:
                    continue

                self.seen.add(post_id)

                self.posts.append({
                    "id": post_id,
                    "shortcode": node.get("code"),
                    "caption": (
                        node.get("caption", {}).get("text", "")
                        if isinstance(node.get("caption"), dict)
                        else ""
                    ),
                    "likes": node.get("like_count", 0)
                })

        except:
            pass

    # =========================
    # 💬 COMMENTS
    # =========================
    async def get_comments(self, page, shortcode, limit=10):

        try:
            url = "https://www.instagram.com/graphql/query"

            params = {
                "query_hash": "bc3296d1ce80a24b1b6e40b1e72903f5",
                "variables": json.dumps({
                    "shortcode": shortcode,
                    "first": limit
                })
            }

            res = await page.request.get(url, params=params)
            data = await res.json()

            edges = data.get("data", {}).get(
                "shortcode_media", {}
            ).get("edge_media_to_parent_comment", {}).get("edges", [])

            return [c["node"]["text"] for c in edges]

        except:
            return []

    # =========================
    # 🚀 MAIN SCRAPER
    # =========================
    async def run(self, username, max_posts=10):

        async with async_playwright() as p:

            browser = await p.chromium.launch(headless=False)

            context = await browser.new_context(
                storage_state=STATE_FILE if os.path.exists(STATE_FILE) else None
            )

            page = await context.new_page()
            await Stealth().apply_stealth_async(page)

            # 📡 escuchar GraphQL
            page.on("response", self.handle_response)

            # =========================
            # PERFIL
            # =========================
            await page.goto(f"https://www.instagram.com/{username}/")
            await page.wait_for_timeout(5000)

            user = await self.get_user_info(page, username)

            # =========================
            # SCROLL (dispara requests)
            # =========================
            for _ in range(8):
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2)

            posts = self.posts[:max_posts]

            # =========================
            # COMMENTS
            # =========================
            for post in posts:
                comments = await self.get_comments(page, post["shortcode"])
                post["comments"] = comments

            result = {
                "scraped_at": datetime.utcnow().isoformat(),
                "profile": user,
                "posts": posts
            }

            # =========================
            # GUARDAR JSON
            # =========================
            output_path = Path("data") / f"{username}.json"

            output_path.parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=4, ensure_ascii=False)

            await browser.close()

            print("\n✅ SCRAPING TERMINADO")
            print(json.dumps(result, indent=2, ensure_ascii=False))

            return result