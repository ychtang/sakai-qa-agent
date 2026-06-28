from browser_manager import BrowserManager

def test_basic():
    print("🧪 Testing basic browser functionality...")
    
    try:
        # test 1 - navigation
        manager = BrowserManager(headless=False)
        print("✅ BrowserManager initialized")
        
        # test 2 - navigation
        page = manager.launch("https://demo.testfire.net")
        print("✅ Browser launched")
        
        # test 3 - click
        manager.current_step = "Test click"
        page.click("text=Sign In")
        print("✅ Clicked 'Sign In'")
        
        # test 4 - text
        page.fill("#uid", "admin")
        print("✅ Filled username")
        
        page.fill("#passw", "admin")
        print("✅ Filled password")
        
        page.click("input[name='btnSubmit']")
        print("✅ Clicked login button")
        
        manager.close()
        print("✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_basic()