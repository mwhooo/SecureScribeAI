"""
LLM Connector - Handles communication with local LLM servers
Supports both Ollama and LMStudio
"""

import urllib.request
import urllib.error
import json


class LLMConnector:
    """Connector for local LLM services"""
    
    def __init__(self, api_type="ollama", base_url=None, model="llama3.2"):
        """
        Initialize LLM connector
        
        Args:
            api_type: Either "ollama" or "lmstudio"
            base_url: Base URL for the API (optional)
            model: Model name to use
        """
        self.api_type = api_type
        self.model = model
        
        # Set default URLs based on API type
        if base_url is None:
            if api_type == "ollama":
                self.base_url = "http://localhost:11434"
            elif api_type == "lmstudio":
                self.base_url = "http://localhost:1234"
            else:
                raise ValueError(f"Unknown API type: {api_type}")
        else:
            self.base_url = base_url
    
    def generate(self, prompt, stream=False):
        """
        Generate text completion
        
        Args:
            prompt: Text prompt for the model
            stream: Whether to stream the response
            
        Returns:
            Generated text or generator for streaming
        """
        if self.api_type == "ollama":
            return self._generate_ollama(prompt, stream)
        elif self.api_type == "lmstudio":
            return self._generate_lmstudio(prompt)
    
    def _generate_ollama(self, prompt, stream=False):
        """Generate using Ollama API"""
        url = f"{self.base_url}/api/generate"
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                if stream:
                    # Return generator for streaming
                    def stream_generator():
                        for line in response:
                            if line:
                                chunk = json.loads(line.decode('utf-8'))
                                if 'response' in chunk:
                                    yield chunk['response']
                                if chunk.get('done', False):
                                    break
                    return stream_generator()
                else:
                    # Return complete response
                    result = json.loads(response.read().decode('utf-8'))
                    return result.get('response', '')
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid response from Ollama: {e}")
    
    def _generate_lmstudio(self, prompt):
        """Generate using LMStudio API (OpenAI-compatible)"""
        url = f"{self.base_url}/v1/chat/completions"
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": -1
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['choices'][0]['message']['content']
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to LMStudio: {e}")
        except (json.JSONDecodeError, KeyError) as e:
            raise ValueError(f"Invalid response from LMStudio: {e}")
    
    def chat(self, messages):
        """
        Have a chat conversation
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            
        Returns:
            Response text
        """
        if self.api_type == "ollama":
            return self._chat_ollama(messages)
        elif self.api_type == "lmstudio":
            return self._chat_lmstudio(messages)
    
    def _chat_ollama(self, messages):
        """Chat using Ollama API"""
        url = f"{self.base_url}/api/chat"
        data = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['message']['content']
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid response from Ollama: {e}")
    
    def _chat_lmstudio(self, messages):
        """Chat using LMStudio API"""
        return self._generate_lmstudio(messages[-1]['content'])
    
    def test_connection(self):
        """Test if the LLM server is reachable"""
        try:
            if self.api_type == "ollama":
                # Test Ollama connection
                url = f"{self.base_url}/api/tags"
                with urllib.request.urlopen(url, timeout=5) as response:
                    return True
            elif self.api_type == "lmstudio":
                # Test LMStudio connection
                url = f"{self.base_url}/v1/models"
                with urllib.request.urlopen(url, timeout=5) as response:
                    return True
        except:
            return False


# Example usage
if __name__ == "__main__":
    # Test Ollama
    connector = LLMConnector(api_type="ollama", model="llama3.2")
    
    if connector.test_connection():
        print("Connected to Ollama!")
        response = connector.generate("Why is the sky blue?")
        print("Response:", response)
    else:
        print("Failed to connect to Ollama")
