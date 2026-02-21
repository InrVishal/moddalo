from playwright.sync_api import sync_playwright
import time

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.on("console", lambda msg: print(f"Browser Console [{msg.type}]: {msg.text}"))
        page.on("pageerror", lambda err: print(f"Browser Error: {err}"))
        
        page.goto("http://localhost:5000/checkin.html", wait_until="networkidle")
        print("Page loaded.")
        
        try:
            # Click the checkin button
            page.locator("button:has-text('Save Check-In')").click()
            print("Button clicked.")
            page.wait_for_timeout(2000)
            print("Done waiting.")
        except Exception as e:
            print(f"Playwright error: {e}")
            
        browser.close()

if __name__ == "__main__":
    run()
