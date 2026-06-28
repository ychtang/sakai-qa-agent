from playwright.sync_api import sync_playwright

def test_fresh_browser():
    print("🧪 Fresh browser test...")
    
    playwright = None
    browser = None
    
    try:
        playwright = sync_playwright().start()
        print("✅ Playwright started")
        
        browser = playwright.chromium.launch(headless=False)
        print("✅ Browser launched")
        
        context = browser.new_context()
        print("✅ Context created")
        
        page = context.new_page()
        print("✅ Page created")
        
        page.goto("https://google.com")
        print(f"✅ Navigated to: {page.title()}")
        
        page.click("body")
        print("✅ Clicked body")
        
        content = page.content()
        print(f"✅ Got content: {len(content)} chars")
        
        print("✅ All tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        return False
    finally:
        if browser:
            browser.close()
        if playwright:
            playwright.stop()

if __name__ == "__main__":
    success = test_fresh_browser()
    exit(0 if success else 1)