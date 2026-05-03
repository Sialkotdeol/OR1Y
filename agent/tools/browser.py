from playwright.async_api import async_playwright
import platform

class BrowserTool:
    async def open_url(self, url: str):
        """Opens a URL using Playwright."""
        # Make sure url has scheme
        if not url.startswith("http"):
            url = "https://" + url

        try:
            # We must launch playwright in an async context
            # For simplicity in this tool, we just run a quick script to open it
            # In a full app, we'd keep the browser instance alive.
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                page = await browser.new_page()
                await page.goto(url)
                # Just keeping it open for a few seconds to prove it worked
                await page.wait_for_timeout(3000)
                await browser.close()
            return f"Successfully opened {url} in browser."
        except Exception as e:
            return f"Failed to open browser: {str(e)}"
