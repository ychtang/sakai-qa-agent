# Save as debug_main.py in backend directory
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import traceback
import sys

app = FastAPI(title="AI Web Tester Debug")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class TestRequest(BaseModel):
    steps: str
    url: str = "https://www.baidu.com"

@app.post("/start-test")
def start_test(request: TestRequest):
    print("🔍 DEBUG: Received request")
    print(f"URL: {request.url}")
    print(f"Steps: {request.steps}")
    
    try:
        # 1. Test imports
        print("1. Testing module imports...")
        from agent import TestAgent
        from browser_manager import BrowserManager
        print("✅ Imports successful")
        
        # 2. Create Agent
        print("2. Creating Agent...")
        agent = TestAgent()
        print("✅ Agent created successfully")
        
        # 3. Create Browser
        print("3. Creating BrowserManager...")
        browser_manager = BrowserManager(headless=False)
        print("✅ BrowserManager created successfully")
        
        # 4. Launch browser
        print(f"4. Launching browser to {request.url}...")
        page = browser_manager.launch(request.url)
        print("✅ Browser launched successfully")
        
        # 5. Parse steps
        print("5. Parsing test steps...")
        page_content = browser_manager.get_page_content()
        actions = agent.parse_test_steps(request.steps, page_content)
        print(f"✅ Parsed {len(actions)} actions: {actions}")
        
        # 6. Execute
        print("6. Executing actions...")
        for i, (action, selector, text) in enumerate(actions):
            print(f"   Step {i+1}: {action} -> '{selector}'")
            success, error = browser_manager.execute_action(action, selector, text)
            if not success:
                print(f"❌ Step {i+1} failed: {error}")
                return {"success": False, "error": f"Step {i+1}: {error}"}
        
        browser_manager.close()
        return {"success": True, "message": "Test completed"}
        
    except Exception as e:
        print(f"🔥 Fatal error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting debug server...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")