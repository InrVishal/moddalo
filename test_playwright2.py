from playwright.sync_api import sync_playwright
import time

def run():
    with sync_playwright() as p:
        # Launch Chrome locally if possible, or use the built-in playwright chromium
        browser = p.chromium.launch()
        page = browser.new_page()
        
        # We want to catch the network request
        requests = []
        page.on("request", lambda request: requests.append(request.url))
        page.on("console", lambda msg: print(f"Browser Console [{msg.type}]: {msg.text}"))
        
        page.goto("http://localhost:8000/checkin.html", wait_until="networkidle")
        print("Page loaded.")
        
        # Click the "Save Check-In ✓" button
        try:
            btn = page.locator("button", has_text="Save Check-In")
            btn.scroll_into_view_if_needed()
            btn.click()
            print("Clicked 'Save Check-In'")
            
            # Wait a little for the network request and the modal
            page.wait_for_timeout(2000)
            
            # Check if modal is visible
            modal = page.locator("text='Risk Assessment'")
            if modal.is_visible():
                print("SUCCESS: Modal 'Risk Assessment' is visible!")
            else:
                print("FAILURE: Modal not visible.")
                
        except Exception as e:
            print("Error clicking:", e)

        print("Network requests made:")
        for r in requests:
            if "predict-risk" in r:
                print(" ->", r)
                
        browser.close()

if __name__ == "__main__":
    run()
