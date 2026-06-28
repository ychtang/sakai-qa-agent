from playwright.sync_api import sync_playwright
import time

class BrowserManager:
    def __init__(self, headless=False):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.headless = headless
        self.error_log = []
        self.current_step = ""
        self.is_closed = False
        self.current_url = ""
        print(f"🌐 BrowserManager initialized (headless={headless})")
    
    def launch(self, url, timeout=30000):
        if self.is_closed:
            raise Exception("BrowserManager has been closed. Create a new instance.")
        
        try:
            self.playwright = sync_playwright().start()
            
            # Launch with --start-maximized flag for full window
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--start-maximized',  # This maximizes the window
                    '--disable-infobars',  
                    '--no-sandbox'
                ]
            )
            
            # Create context with no_viewport to allow full maximization
            self.context = self.browser.new_context(
                no_viewport=True  # Let browser decide viewport based on window size
            )
            
            self.page = self.context.new_page()
            self.page.set_default_timeout(timeout)
            
            self._setup_monitoring()
            
            print(f"🌐 Navigating to {url}")
            self.current_url = url
            
            # Navigate to URL
            self.page.goto(url, wait_until='load', timeout=timeout)
            
            # Maximize window explicitly using JavaScript
            self.page.evaluate("window.moveTo(0, 0); window.resizeTo(screen.width, screen.height);")
            
            print(f"✅ Page loaded: {self.page.title()}")
            self.is_closed = False
            
            time.sleep(1)
            
            return self.page
            
        except Exception as e:
            print(f"❌ Failed to launch browser: {e}")
            self._safe_close()
            raise
    
    def _setup_monitoring(self):
        if not self.page:
            return
        
        self.page.on("console", lambda msg: self._handle_console(msg))
        self.page.on("pageerror", lambda error: self._handle_page_error(error))
    
    def _handle_console(self, msg):
        if msg.type in ['error', 'warning']:
            error_info = {
                'type': 'console',
                'level': msg.type,
                'text': msg.text,
                'step': self.current_step,
                'time': time.time(),
                'url': self.current_url
            }
            self.error_log.append(error_info)
            
            if msg.type == 'error':
                print(f"⚠️ Console {msg.type}: {msg.text[:200]}")
    
    def _handle_page_error(self, error):
        error_info = {
            'type': 'pageerror',
            'message': str(error),
            'step': self.current_step,
            'time': time.time(),
            'url': self.current_url
        }
        self.error_log.append(error_info)
        print(f"⚠️ Page error: {error}")
    
    def execute_action(self, action, selector=None, text=None):
        """Execute a single Playwright action with selector fixes"""
        if self.is_closed or not self.page:
            return False, "Browser is closed"
        
        # Fix selector issues before execution
        fixed_selector = self._fix_selector(selector) if selector else selector
        original_selector = selector
        selector = fixed_selector
        
        self.current_step = f"{action}: {selector}"
        print(f"▶ Executing: {action}('{selector}', '{text}')")
        
        try:
            if action == "click":
                self._execute_click(selector)
                
            elif action == "type":
                self._execute_type(selector, text)
                
            elif action == "goto":
                success = self._execute_goto(selector)
                if not success:
                    return False, f"Failed to navigate to {selector}"
                
            elif action == "wait":
                self._execute_wait(selector)
                
            elif action == "press":
                self._execute_press(selector, text)
                
            elif action == "scroll":
                self._execute_scroll(selector, text)
                
            else:
                return False, f"Unknown action: {action}"
            
            time.sleep(0.5)
            
            if self.error_log and self.error_log[-1].get('step') == self.current_step:
                last_error = self.error_log[-1]
                return False, f"{last_error.get('type')}: {last_error.get('text', last_error.get('message', 'Unknown error'))}"
            
            return True, None
            
        except Exception as e:
            error_msg = f"{action} failed: {str(e)}"
            print(f"❌ {error_msg}")
            return False, error_msg
    
    def _fix_selector(self, selector):
        """Fix common selector issues"""
        if not selector:
            return selector
        
        # Fix :contains() to :has-text()
        if ":contains(" in selector:
            selector = selector.replace(":contains(", ":has-text(")
            print(f"🔄 Fixed selector in execution: {selector}")
        
        # Ensure XPath has proper prefix
        if selector.startswith("//") and not selector.startswith("xpath="):
            selector = f"xpath={selector}"
            print(f"🔄 Added xpath= prefix to selector")
        
        return selector
    
    def _execute_click(self, selector):
        """Execute click action"""
        # If selector contains commas, try each one
        if "," in selector:
            selectors = [s.strip() for s in selector.split(",")]
            clicked = False
            
            for sel in selectors:
                try:
                    self.page.wait_for_selector(sel, state="visible", timeout=2000)
                    self.page.click(sel, timeout=2000)
                    clicked = True
                    print(f"✅ Clicked with selector: {sel}")
                    break
                except:
                    continue
            
            if not clicked:
                raise Exception(f"All selectors failed: {selector}")
        else:
            self.page.wait_for_selector(selector, state="visible", timeout=5000)
            self.page.click(selector, timeout=5000)
    
    def _execute_type(self, selector, text):
        if not text:
            return
        self.page.fill(selector, text)
    
    def _execute_goto(self, url):
        if not url or not url.startswith(("http://", "https://")):
            return False
        
        print(f"🌐 Navigating to: {url}")
        self.current_url = url
        
        try:
            self.page.goto(url, wait_until='load', timeout=30000)
            return True
        except Exception as e:
            print(f"❌ Navigation failed: {e}")
            return False
    
    def _execute_wait(self, seconds_str):
        try:
            seconds = int(seconds_str) if seconds_str else 2
            seconds = min(seconds, 10)
            print(f"⏳ Waiting {seconds} seconds...")
            time.sleep(seconds)
        except ValueError:
            time.sleep(2)
    
    def _execute_press(self, selector, key):
        if not key:
            return
        self.page.press(selector, key)
    
    def _execute_scroll(self, selector, direction):
        if direction == "bottom":
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            print("⬇️ Scrolled to bottom")
        elif direction == "top":
            self.page.evaluate("window.scrollTo(0, 0)")
            print("⬆️ Scrolled to top")
        else:
            self.page.evaluate("window.scrollBy(0, 500)")
            print("⬇️ Scrolled down 500px")
    
    def get_page_content(self):
        if self.is_closed or not self.page:
            return ""
        
        try:
            return self.page.content()
        except:
            return ""
    
    def get_current_url(self):
        if self.is_closed or not self.page:
            return self.current_url
        
        try:
            self.current_url = self.page.url
            return self.current_url
        except:
            return self.current_url
    
    def capture_screenshot(self, path):
        """Capture full page screenshot"""
        if self.page and not self.is_closed:
            self.page.screenshot(path=path, full_page=True)
            return True
        return False
    
    def _safe_close(self):
        try:
            if hasattr(self, 'page') and self.page:
                self.page.close()
            if hasattr(self, 'context') and self.context:
                self.context.close()
            if hasattr(self, 'browser') and self.browser:
                self.browser.close()
            if hasattr(self, 'playwright') and self.playwright:
                self.playwright.stop()
        except:
            pass
        finally:
            self.is_closed = True
    
    def close(self):
        print("🛑 Closing browser...")
        self._safe_close()
        print("✅ Browser closed")

# Test function
if __name__ == "__main__":
    def test_browser():
        print("🧪 Testing BrowserManager...")
        manager = None
        try:
            manager = BrowserManager(headless=False)
            page = manager.launch("https://example.com")
            print(f"✅ Launched: {page.title()}")
            print("✅ Browser should be opened in full window size")
            
            success, error = manager.execute_action("click", "body")
            print(f"✅ Click test: {success}")
            
            manager.close()
            print("✅ All tests passed!")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
            if manager:
                manager.close()
    
    test_browser()