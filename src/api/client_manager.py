"""
Client manager for handling OpenAI-compatible API clients
"""

import openai
from typing import Optional, Dict, Any
from ..models.message_models import Msg, AssistantMsg, ReasonAssistantMsg


class ClientManager:
    """Manages OpenAI-compatible API clients"""
    
    def __init__(self):
        self.client: Optional[openai.OpenAI] = None
        self.current_provider: Optional[int] = None
        self.current_model: Optional[int] = None
    
    def setup_client(self, base_url: str, api_key: str) -> bool:
        """Set up the OpenAI client with the given URL and API key"""
        try:
            self.client = openai.OpenAI(base_url=base_url, api_key=api_key)
            return True
        except Exception as e:
            print(f"Failed to create client: {e}")
            return False
    
    def post_sync(self, messages: list, model: str, config: dict) -> Optional[str]:
        """Send a synchronous request to the API"""
        if not self.client:
            return None
        
        try:
            kwargs = {**config, "stream": False, "model": model, "messages": messages}
            completion = self.client.chat.completions.create(**kwargs)
            return completion.choices[0].message.content
        except Exception as e:
            print(f"Error during sync request: {e}")
            return None
    
    def post_stream(self, messages: list, model: str, config: dict, console) -> Optional[Msg]:
        """Send a streaming request to the API"""
        if not self.client:
            return None
        
        try:
            kwargs = {**config, "stream": True, "model": model, "messages": messages}
            stream = self.client.chat.completions.create(**kwargs)
            
            incomplete = False
            reasoning_list = []
            content_list = []
            last_event = None
            state = None
            
            # Handle the case where the last message is an incomplete assistant response
            if (messages and messages[-1]["role"] == "assistant" and 
                messages[-1].get("prefix", False)):
                content_list.append(messages[-1]["content"])
            
            import sys
            
            try:
                for event in stream:
                    last_event = event
                    if len(event.choices) == 0:
                        continue
                    
                    delta = event.choices[0].delta
                    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                        if state is None:
                            console.print("[bold #a0a0a0]Thinking...[/]")
                        state = "reasoning_content"
                        reasoning_list.append(delta.reasoning_content)
                        console.print(f"[#a0a0a0]{delta.reasoning_content}[/]", end='')
                    
                    if delta.content:
                        if state == "reasoning_content":
                            console.print("[bold #a0a0a0]\n... done thinking[/]")
                            print()
                        state = "content"
                        content_list.append(delta.content)
                        print(delta.content, end='')
                    sys.stdout.flush()
            except KeyboardInterrupt:
                incomplete = True
            finally:
                stream.close()
                print()
                
                content = "".join(content_list)
                reasoning = "".join(reasoning_list)
                
                if not content:
                    return None
                
                if reasoning:
                    return ReasonAssistantMsg(reasoning, content, incomplete)
                else:
                    return AssistantMsg(content, incomplete)
                    
        except Exception as e:
            print(f"Error during streaming request: {e}")
            return None