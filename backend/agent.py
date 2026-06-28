import os
import json
import base64
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class TestAgent:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), timeout=30.0)
    
    def parse_test_steps(self, test_steps, page_content="", current_url="", screenshot_path=None):
        print(f"🤖 Parsing steps...")
        
        # 1. Try HTML parsing first
        html_actions = self._parse_with_html(test_steps, page_content, current_url)
        if html_actions and len(html_actions) > 0:
            print(f"✅ HTML parsing successful: {len(html_actions)} actions")
            return html_actions
        
        # 2. If HTML fails, use visual analysis
        if screenshot_path:
            print("⚠️ Switching to visual analysis...")
            return self._parse_with_vision(test_steps, screenshot_path, current_url)
        
        return self._simple_parser(test_steps)
    
    def _parse_with_vision(self, test_steps, screenshot_path, current_url):
        try:
            with open(screenshot_path, "rb") as f:
                base64_image = base64.b64encode(f.read()).decode('utf-8')
            
            # Revised prompt, clearly specifying specific actions
            vision_prompt = f"""Analyze the webpage screenshot, user wants to: {test_steps}
Current URL: {current_url}

Generate Playwright action JSON, actions must be one of: click, type, wait
Format: {{"actions": [{{"action": "click/type/wait", "selector": "...", "text": "..."}}]}}

Sakai registration form:
- User ID field: input[name='eid'], #eid
- Password field: input[type='password']
- Create Account button: button:has-text('Create Account')
"""
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": vision_prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                    ]
                }],
                max_tokens=500,
                temperature=0.1
            )
            
            result_text = response.choices[0].message.content
            print(f"📦 Vision response: {result_text[:200]}...")
            
            if "{" in result_text:
                start = result_text.find("{")
                end = result_text.rfind("}") + 1
                result_json = json.loads(result_text[start:end])
                actions = result_json.get("actions", [])
                
                formatted = []
                for item in actions:
                    if isinstance(item, dict):
                        action = item.get("action", "").strip().lower()
                        selector = item.get("selector", "").strip()
                        text = item.get("text", "").strip()
                        
                        # Split combined actions like "click/type/wait"
                        if "/" in action:
                            if ":has-text(" in selector or "button" in selector or "a" in selector:
                                action = "click"
                            elif "input" in selector:
                                action = "type"
                            elif text.isdigit():
                                action = "wait"
                                selector = text
                                text = ""
                            else:
                                action = "wait"
                        
                        validated = self._validate_action(action, selector, text)
                        if validated:
                            formatted.append(validated)
                
                if formatted:
                    print(f"✅ Visual analysis successful: {len(formatted)} actions")
                    return formatted
        
        except Exception as e:
            print(f"Visual analysis failed: {e}")
        
        return self._simple_parser(test_steps)
    
    def _parse_with_html(self, test_steps, page_content, current_url):
        try:
            system_prompt = "Generate Playwright action JSON: {'actions': [{'action':'click/type/wait','selector':'...','text':'...'}]}"
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Steps:{test_steps}\nPage:{page_content[:1000]}\nURL:{current_url}"}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            actions = result.get("actions", [])
            
            formatted = []
            for item in actions:
                if isinstance(item, dict):
                    action = item.get("action", "").strip().lower()
                    selector = item.get("selector", "").strip()
                    text = item.get("text", "").strip()
                    
                    validated = self._validate_action(action, selector, text)
                    if validated:
                        formatted.append(validated)
            
            return formatted if formatted else None
            
        except:
            return None
    
    def _validate_action(self, action, selector, text):
        # Handle combined actions
        if "/" in action:
            if ":has-text(" in selector or "button" in selector or "a" in selector:
                action = "click"
            elif "input" in selector:
                action = "type"
            elif text and text.isdigit():
                action = "wait"
                selector = text
                text = ""
            else:
                action = "wait"
        
        # Action mapping
        if action in ["fill", "enter", "input"]:
            action = "type"
        elif action in ["sleep", "pause"]:
            action = "wait"
        elif action == "press":
            action = "click"
        
        # Valid action check
        if action not in ["click", "type", "wait", "goto", "scroll"]:
            action = "wait"
            selector = "2"
        
        # Fix selector
        if selector:
            if ":contains(" in selector:
                selector = selector.replace(":contains(", ":has-text(")
        
        # Clean up based on action type
        if action == "wait":
            if selector and selector.isdigit():
                selector = str(min(int(selector), 10))
            elif text and text.isdigit():
                selector = str(min(int(text), 10))
                text = ""
            else:
                selector = "2"
                text = ""
        
        elif action == "click":
            if not selector:
                selector = "button,a"
        
        elif action == "type":
            if not selector:
                selector = "input"
        
        elif action == "scroll":
            selector = "body"
            if not text:
                text = "down"
        
        return [action, selector, text]
    
    def _simple_parser(self, test_steps):
        print("⚠️ Using simple parser")
        test_lower = test_steps.lower()
        actions = []
        
        if "click" in test_lower:
            actions.append(["click", "button,a", ""])
        if "type" in test_lower or "fill" in test_lower:
            actions.append(["type", "input", "test"])
        if "wait" in test_lower:
            actions.append(["wait", "2", ""])
        if "scroll" in test_lower:
            actions.append(["scroll", "body", "down"])
        
        if not actions:
            actions.append(["wait", "2", ""])
        
        return actions

if __name__ == "__main__":
    agent = TestAgent()
    result = agent.parse_test_steps("click login", current_url="https://example.com")
    print(f"Test result: {result}")