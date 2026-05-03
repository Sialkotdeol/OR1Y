import httpx
import json

class OllamaClient:
    def __init__(self, base_url="http://localhost:11434", model="llama3"):
        self.base_url = base_url
        self.model = model

    async def generate_stream(self, prompt: str, system_prompt: str = ""):
        """
        Streams responses from the local Ollama API.
        Yields chunks of text as they are generated.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": True
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                async with client.stream("POST", f"{self.base_url}/api/generate", json=payload) as response:
                    if response.status_code != 200:
                        yield f"[Error: Ollama returned status {response.status_code}. Is the model downloaded?]"
                        return

                    async for line in response.aiter_lines():
                        if line:
                            try:
                                chunk = json.loads(line)
                                yield chunk.get("response", "")
                                if chunk.get("done"):
                                    break
                            except json.JSONDecodeError:
                                pass
            except httpx.ConnectError:
                yield "[Error: Could not connect to Ollama. Make sure Ollama is running on localhost:11434]"
