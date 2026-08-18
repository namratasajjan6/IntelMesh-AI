"""
Retake upload, dashboard, and chat-response screenshots
staying within the same logged-in session.
"""
import asyncio, os, time
from playwright.async_api import async_playwright

SCREENSHOTS_DIR = r'C:\Users\Namrata s\intelMeshAI\screenshots'
BASE = 'http://localhost:4200'

async def run():
    async with async_playwright() as p:
        import os as _os
        chrome_paths = [
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        ]
        chrome_exe = next((c for c in chrome_paths if _os.path.exists(c)), None)
        launch_kwargs = {'headless': True}
        if chrome_exe:
            launch_kwargs['executable_path'] = chrome_exe

        browser = await p.chromium.launch(**launch_kwargs)
        context = await browser.new_context(viewport={'width': 1400, 'height': 900})
        page = await context.new_page()

        # ── Login ─────────────────────────────────────────────────────
        print("Logging in...")
        await page.goto(f'{BASE}/login', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(800)
        await page.fill('input[placeholder="Enter username"]', 'admin')
        await page.fill('input[placeholder="Enter password"]', 'admin123')
        await page.click('button:has-text("Sign In")')
        await page.wait_for_url('**/chat', timeout=10000)
        print(f"  Logged in. URL: {page.url}")

        # ── Chat page with question typed ──────────────────────────────
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/03_chat_empty.png')
        print("  saved 03_chat_empty.png")

        # Type question
        await page.fill('input[placeholder="Ask about your machine..."], textarea', 'How do I reset error code E05?')
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/04_chat_typing.png')
        print("  saved 04_chat_typing.png")

        # Send message
        await page.keyboard.press('Enter')
        print("  Sent question, waiting up to 30s for response...")
        await page.wait_for_timeout(25000)   # Wait for LLM to stream full response
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/05_chat_response.png')
        print("  saved 05_chat_response.png")

        # Try expanding sources
        try:
            sources_btn = page.locator('button:has-text("Source")')
            if await sources_btn.count() > 0:
                await sources_btn.first.click()
                await page.wait_for_timeout(600)
                await page.screenshot(path=f'{SCREENSHOTS_DIR}/06_chat_sources.png')
                print("  saved 06_chat_sources.png")
        except Exception as e:
            print(f"  Sources expand skipped: {e}")

        # ── Navigate to Upload via navbar (stays in session) ───────────
        print("Taking: upload page...")
        upload_link = page.locator('a:has-text("Upload"), [routerlink*="upload"], a[href*="upload"]')
        if await upload_link.count() > 0:
            await upload_link.first.click()
        else:
            await page.goto(f'{BASE}/upload', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(2000)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/07_upload.png')
        print(f"  saved 07_upload.png  (url: {page.url})")

        # ── Navigate to Dashboard via navbar ───────────────────────────
        print("Taking: dashboard page...")
        dash_link = page.locator('a:has-text("Dashboard"), [routerlink*="dashboard"], a[href*="dashboard"]')
        if await dash_link.count() > 0:
            await dash_link.first.click()
        else:
            await page.goto(f'{BASE}/dashboard', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(2500)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/08_dashboard.png')
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/09_dashboard_full.png', full_page=True)
        print(f"  saved 08_dashboard.png  (url: {page.url})")

        await browser.close()

    print("\nDone. Screenshots:")
    for f in sorted(os.listdir(SCREENSHOTS_DIR)):
        kb = os.path.getsize(f'{SCREENSHOTS_DIR}/{f}') // 1024
        print(f"  {f}  ({kb} KB)")

asyncio.run(run())
