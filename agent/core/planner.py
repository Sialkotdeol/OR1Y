import asyncio
import json
import re
from tools.os_control import OSController
from tools.browser import BrowserTool
from core.llm_client import OllamaClient

class Or1yPlanner:
    def __init__(self):
        self.os_controller = OSController()
        self.browser_tool = BrowserTool()
        self.llm = OllamaClient(model="mistral")

    async def execute_task(self, user_command: str, emit_status_callback):
        """
        Executes a task using the ReAct loop with Ollama.
        """
        await emit_status_callback(
            {"type": "status", "status": "thinking", "message": f"Analyzing task: {user_command}"}
        )
        
        system_prompt = (
            "You are or1y, an autonomous OS agent. You must output exactly ONE JSON object for your next step.\n"
            "You have access to the following tools:\n"
            "- open_app: Opens a desktop application. Parameter: 'app_name'\n"
            "- search_web: Opens the browser to a URL. Parameter: 'url'\n"
            "Respond strictly in this format, with ONLY ONE action:\n"
            "{\"thought\": \"<your thought>\", \"action\": \"<tool_name>\", \"parameter\": \"<value>\"}\n"
            "If no action is needed, use action: 'none'."
        )

        prompt = f"User Command: {user_command}\nDecide on the first step."
        
        full_response = ""
        
        async for chunk in self.llm.generate_stream(prompt, system_prompt):
            full_response += chunk
            await emit_status_callback({
                "type": "action", 
                "status": "thinking", 
                "message": chunk,
                "is_stream": True
            })
            
        await emit_status_callback({
            "type": "action", 
            "status": "acting", 
            "message": "\n",
            "is_stream": True
        })

        try:
            # Extract the first JSON object using regex
            match = re.search(r'\{.*?\}', full_response, re.DOTALL)
            if not match:
                raise ValueError("No JSON object found in response.")
                
            parsed = json.loads(match.group(0))
            action = parsed.get("action")
            parameter = parsed.get("parameter") or parsed.get("app_name") or parsed.get("url")
            
            if action == "open_app":
                await emit_status_callback({"type": "action", "status": "acting", "message": f"Opening {parameter}..."})
                result = self.os_controller.open_application(parameter)
                await emit_status_callback({"type": "status", "status": "idle", "message": f"Result: {result}"})
                
            elif action == "search_web":
                await emit_status_callback({"type": "action", "status": "acting", "message": f"Browsing to {parameter}..."})
                result = await self.browser_tool.open_url(parameter)
                await emit_status_callback({"type": "status", "status": "idle", "message": f"Result: {result}"})
                
            else:
                await emit_status_callback({"type": "status", "status": "idle", "message": f"Completed. Thought: {parsed.get('thought')}"})

        except Exception as e:
            await emit_status_callback({"type": "status", "status": "idle", "message": f"Error parsing action: {str(e)}"})
            print(f"Raw Response: {full_response}")
