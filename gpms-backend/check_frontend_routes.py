import asyncio
from playwright.async_api import async_playwright

async def check_routes():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        page = await browser.new_page()
        await page.goto("http://localhost:5174/login", wait_until="networkidle")
        
        page.on("request", lambda req: print(f"REQ: {req.method} {req.url}"))
        page.on("response", lambda res: print(f"RES: {res.status} {res.url}"))
        page.on("console", lambda msg: print(f"CONSOLE: {msg.type} {msg.text}"))
        
        # Fill login
        print("Filling login form...")
        await page.fill('#userid', 'coordinator')
        await page.fill('#password', 'Admin@123456')
        await page.click('button.submit-btn')
        print("Clicked login, waiting for navigation away from /login...")
        try:
            await page.wait_for_url(lambda u: "/login" not in u, timeout=20000)
            print(f"Navigated to: {page.url}")
        except Exception as e:
            print(f"Wait for url error: {e}, current: {page.url}")
            
        await page.wait_for_timeout(5000)
        print(f"Current page after full wait: {page.url}")
        
        # Now get all registered routes from window.__VUE_APP__ or router
        routes_info = await page.evaluate('''() => {
            // Find router instance from vue app
            const app = document.querySelector('#app')?.__vue_app__;
            if (app && app.config.globalProperties.$router) {
                const router = app.config.globalProperties.$router;
                return router.getRoutes().map(r => ({
                    name: r.name,
                    path: r.path,
                    componentName: r.components?.default?.name || r.component?.name || 'CustomRouter'
                }));
            }
            return [];
        }''')
        
        print(f"Total registered routes: {len(routes_info)}")
        for r in routes_info:
            print(f"  Name: {r.get('name', 'N/A'):<25} | Path: {r.get('path', 'N/A')}")
        current_url = page.url
        print(f"Current page URL: {current_url}")
        content = await page.content()
        print(f"Page title or heading: {await page.title()}")

            
        await browser.close()

asyncio.run(check_routes())