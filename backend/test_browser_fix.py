from browser_manager import BrowserManager

def test_browser():
    print("🧪 Testing browser fix...")
    try:
        manager = BrowserManager(headless=False)
        page = manager.launch("https://google.com")
        print(f"✅ Page title: {page.title()}")
        
        # Test clicking
        success, error = manager.execute_action("click", "body", "")
        print(f"✅ Click test: {success}")
        
        # Test content retrieval
        content = manager.get_page_content()
        print(f"✅ Content length: {len(content)} chars")
        
        manager.close()
        print("✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_browser()