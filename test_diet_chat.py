from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on('console', lambda msg: print(f'Console: {msg.text}'))
        page.on('pageerror', lambda e: print('Page Error:', e))
        
        page.goto('http://localhost:8000/diet.html', wait_until='networkidle')
        print('Page loaded')
        
        # Click sidebar diet to open screen if needed
        # Or just evaluate go('diet-ai')
        page.evaluate("go('diet-ai')")
        
        # Fill in chat box
        input_box = page.locator('#chatInDiet')
        input_box.fill('Hello this is a test from PW')
        print('Filled input')
        
        # Click send
        btn = page.locator('button[onclick="sendDietChat()"]')
        btn.click()
        print('Clicked send')
        
        page.wait_for_timeout(3000)
        
        # Get all text in chat wrap to see if bubble appeared
        wrap = page.locator('#chatWrapDiet')
        print('Chat text:')
        print(wrap.inner_text())
        
        browser.close()

if __name__ == "__main__":
    run()
