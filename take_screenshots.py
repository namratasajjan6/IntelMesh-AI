"""
Take screenshots of IntelMesh AI pages using Playwright
"""
import asyncio
import os
from playwright.async_api import async_playwright

SCREENSHOTS_DIR = r'C:\Users\Namrata s\intelMeshAI\screenshots'
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

BASE = 'http://localhost:4200'
API  = 'http://localhost:8000'

# First get a JWT token via API
import urllib.request, json

def get_token():
    data = json.dumps({"username": "admin", "password": "admin123"}).encode()
    req = urllib.request.Request(
        f'{API}/api/auth/login',
        data=data,
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())['access_token']

async def take_screenshots():
    token = get_token()
    print(f"Got token: {token[:20]}...")

    async with async_playwright() as p:
        # Use system Chrome
        import subprocess, shutil
        chrome_paths = [
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        ]
        chrome_exe = next((c for c in chrome_paths if os.path.exists(c)), None)
        launch_kwargs = {'headless': True}
        if chrome_exe:
            launch_kwargs['executable_path'] = chrome_exe
        browser = await p.chromium.launch(**launch_kwargs)
        context = await browser.new_context(
            viewport={'width': 1400, 'height': 900},
            device_scale_factor=1,
        )
        page = await context.new_page()

        # ── 1. Landing Page ────────────────────────────────────────────
        print("Taking: landing page...")
        await page.goto(BASE, wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/01_landing.png', full_page=False)
        print("  saved 01_landing.png")

        # ── 2. Login Page ─────────────────────────────────────────────
        print("Taking: login page...")
        await page.goto(f'{BASE}/login', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/02_login.png', full_page=False)
        print("  saved 02_login.png")

        # ── Log in through the UI ─────────────────────────────────────
        print("Logging in through UI...")
        await page.goto(f'{BASE}/login', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(1000)

        # Find and fill username field
        await page.fill('input[type="text"], input[name="username"], input[placeholder*="sername"], input[formcontrolname="username"]', 'admin')
        await page.fill('input[type="password"], input[name="password"], input[placeholder*="assword"], input[formcontrolname="password"]', 'admin123')
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/02b_login_filled.png', full_page=False)

        # Click the login/submit button
        await page.locator('button[type="submit"], button:has-text("Login"), button:has-text("Sign in"), button:has-text("login")').first.click()
        await page.wait_for_timeout(3000)
        print(f"  After login URL: {page.url}")

        # ── 3. Chat Page (empty) ───────────────────────────────────────
        print("Taking: chat page (loading)...")
        if '/chat' not in page.url:
            await page.goto(f'{BASE}/chat', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(2000)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/03_chat_empty.png', full_page=False)
        print("  saved 03_chat_empty.png")

        # ── 4. Send a chat message ─────────────────────────────────────
        print("Taking: chat with message...")
        try:
            # Try to find input box by common selectors
            input_sel = 'textarea, input[type="text"], [placeholder*="question"], [placeholder*="ask"], [placeholder*="message"], [placeholder*="type"]'
            await page.wait_for_selector(input_sel, timeout=5000)
            await page.fill(input_sel, 'How do I reset error code E05?')
            # Take screenshot showing typed message before send
            await page.screenshot(path=f'{SCREENSHOTS_DIR}/04_chat_typing.png', full_page=False)

            # Click send button
            send_sel = 'button[type="submit"], button:has-text("Send"), button:has-text("Ask"), [aria-label*="send"]'
            send_btn = page.locator(send_sel).first
            await send_btn.click()
            print("  Sent message, waiting for response...")
            # Wait up to 20s for a response to appear
            await page.wait_for_timeout(15000)
            await page.screenshot(path=f'{SCREENSHOTS_DIR}/05_chat_response.png', full_page=False)
            print("  saved 05_chat_response.png")

            # Try to expand sources
            try:
                sources_btn = page.locator('button:has-text("Source"), button:has-text("source")')
                if await sources_btn.count() > 0:
                    await sources_btn.first.click()
                    await page.wait_for_timeout(800)
                    await page.screenshot(path=f'{SCREENSHOTS_DIR}/06_chat_sources.png', full_page=False)
                    print("  saved 06_chat_sources.png")
            except:
                pass
        except Exception as e:
            print(f"  Chat interaction skipped: {e}")
            await page.screenshot(path=f'{SCREENSHOTS_DIR}/04_chat_typing.png', full_page=False)

        # ── 5. Upload Page ────────────────────────────────────────────
        print("Taking: upload page...")
        await page.goto(f'{BASE}/upload', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(2000)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/07_upload.png', full_page=False)
        print("  saved 07_upload.png")

        # ── 6. Dashboard Page ─────────────────────────────────────────
        print("Taking: dashboard page...")
        await page.goto(f'{BASE}/dashboard', wait_until='networkidle', timeout=15000)
        await page.wait_for_timeout(2000)
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/08_dashboard.png', full_page=False)
        print("  saved 08_dashboard.png")

        # ── 7. Full-page dashboard ───────────────────────────────────
        await page.screenshot(path=f'{SCREENSHOTS_DIR}/09_dashboard_full.png', full_page=True)
        print("  saved 09_dashboard_full.png")

        await browser.close()

    print(f"\nAll screenshots saved to: {SCREENSHOTS_DIR}")
    files = os.listdir(SCREENSHOTS_DIR)
    for f in sorted(files):
        size = os.path.getsize(f'{SCREENSHOTS_DIR}/{f}')
        print(f"  {f}  ({size//1024} KB)")

asyncio.run(take_screenshots())
