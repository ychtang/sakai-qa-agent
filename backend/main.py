from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import TestAgent
from browser_manager import BrowserManager
import threading
import tempfile
import os

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class TestRequest(BaseModel):
    steps: str
    url: str = "https://example.com"

class TestResult(BaseModel):
    success: bool
    message: str
    error_step: str = ""
    error_log: str = ""

def is_sakai(url):
    return any(k in url.lower() for k in ["sakai", "trunk-maria"])

@app.post("/start-test")
def start_test(request: TestRequest):
    browser = None
    screenshot = None
    
    try:
        print(f"Starting test: {request.url}")
        
        agent = TestAgent()
        browser = BrowserManager(headless=False)
        
        page = browser.launch(request.url)
        current_url = browser.get_current_url()
        page_content = browser.get_page_content()
        
        # Capture screenshot
        screenshot = os.path.join(tempfile.gettempdir(), f"screenshot_{threading.get_ident()}.png")
        page.screenshot(path=screenshot, full_page=True)
        
        # Parse steps
        if is_sakai(request.url):
            print("🎓 Sakai detected, using visual analysis")
            actions = agent._parse_with_vision(request.steps, screenshot, current_url)
        else:
            actions = agent.parse_test_steps(request.steps, page_content, current_url, screenshot)
        
        if not actions:
            raise Exception("No valid actions generated")
        
        print(f"Generated {len(actions)} actions")
        
        # Action
        for i, (action, selector, text) in enumerate(actions):
            step = i + 1
            print(f"Step {step}/{len(actions)}: {action}('{selector[:30]}...', '{text}')")
            
            success, error = browser.execute_action(action, selector, text)
            if not success:
                return TestResult(
                    success=False,
                    message="Test failed",
                    error_step=f"Step{step}: {action}",
                    error_log=error
                )
        
        return TestResult(success=True, message=f"Completed {len(actions)} Steps")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        if browser:
            browser.close()
        if screenshot and os.path.exists(screenshot):
            os.remove(screenshot)

@app.get("/health")
def health():
    return {"status": "OK"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


