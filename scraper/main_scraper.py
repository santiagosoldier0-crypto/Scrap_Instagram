import asyncio
from instagram_session import CookiesManager
from instagram_scraper import InstagramScraper


async def main():
    
    manager = CookiesManager()

    # 🔹 asegurar login
    await manager.ensure_login()

    # 🔹 ejecutar scraper
    scraper = InstagramScraper()
    await scraper.run("dilanesalvaje")


if __name__ == "__main__":
    asyncio.run(main())