"""
Main application class for the chat bot
"""

import os
import sys
import rich
from rich.console import Console

from .models.message_models import Conversation, UserMsg
from .api.client_manager import ClientManager
from .ui.chat_display import ChatDisplay
from .ui.model_selector import ModelSelector
from .utils.file_utils import load_json_file, save_json_file
import translations


class ChatApplication:
    """Main application class for the chat bot"""
    
    def __init__(self):
        # Initialize components
        self.console = Console(highlight=False)
        self.translation = translations.zh_s
        self.client_manager = ClientManager()
        self.chat_display = ChatDisplay(self.console)
        self.model_selector = ModelSelector(self.console, {})
        
        # Configuration and state
        self.config = {}
        self.chats = []
        self.current_conversation = Conversation()
        self.current_provider = None
        self.current_model = None
        self.current_files = {}
        self.in_chat = True
        self.chat_id = None
        self.is_new_chat = False
        
        # Clean up proxy settings that might cause issues
        self._cleanup_proxy_env()
    
    def _cleanup_proxy_env(self):
        """Clean up proxy environment variables that might cause issues"""
        for name in os.environ.keys():
            if len(name) > 5 and name[-6] == "_" and name[-5:].lower() == "proxy":
                del os.environ[name]
    
    def translate(self, key: str) -> str:
        """Translate a key using the current language pack"""
        translation_result = self.translation.get(key)
        return translation_result if translation_result else key
    
    def load_config(self):
        """Load configuration from config.json"""
        loaded_config = load_json_file("config.json")
        if loaded_config is None:
            self.config = {
                "last_chat": None, 
                "default_model": [None, None], 
                "providers": []
            }
            self.console.print(self.translate("welcome"))
        else:
            self.config = loaded_config
            self.console.print(self.translate("enter"))
        
        # Update model selector with new config
        self.model_selector.config = self.config
    
    def load_chats(self):
        """Load saved chats from chats.json"""
        loaded_chats = load_json_file("chats.json")
        self.chats = loaded_chats if loaded_chats is not None else []
    
    def setup_initial_state(self):
        """Set up the initial application state"""
        # Try to set up the default provider/model
        try:
            self.current_provider, self.current_model = self.config["default_model"]
            url = self.config["providers"][self.current_provider]["url"]
            key = self.config["providers"][self.current_provider]["key"]
            self.client_manager.setup_client(url, key)
        except Exception:
            self.console.print(self.translate("error.no_model"))
        
        # Try to load the last chat or start a new one
        if self.config.get("last_chat") is None:
            self.is_new_chat = True
            self.console.print(self.translate("chat.name.new"))
        else:
            self.chat_id = self.config["last_chat"]
            try:
                self.current_conversation.deserialize(self.chats[self.chat_id]["msgs"])
                provider, model = self.chats[self.chat_id]["model"]
                self.current_provider = provider
                self.current_model = model
                
                # Reinitialize client with loaded provider settings
                url = self.config["providers"][self.current_provider]["url"]
                key = self.config["providers"][self.current_provider]["key"]
                self.client_manager.setup_client(url, key)
                
                # Display the loaded conversation
                self.chat_display.show_conversation(self.current_conversation)
                self.console.print(
                    self.translate("chat.name").replace(
                        "NAME", self.chats[self.chat_id]["name"]
                    )
                )
            except Exception:
                self.console.print(self.translate("error.failed.chat"))
                self.current_conversation = Conversation()
                self.chat_id = None
    
    def generate_title(self):
        """Generate a title for the current conversation"""
        self.console.print(self.translate("generating_title"))
        
        # Create a temporary conversation to ask for title generation
        temp_conversation = Conversation()
        temp_conversation.deserialize(self.current_conversation.serialize())
        temp_conversation.append(UserMsg(self.translate("prompt.generate_title")))
        
        # Get the model info
        model_info = self.config["providers"][self.current_provider]["models"][self.current_model]
        
        # Generate the title
        title_response = self.client_manager.post_stream(
            temp_conversation.to_json(f"该助手为{model_info['name']}。"),
            model_info["id"],
            {},
            self.console
        )
        
        if title_response:
            # Extract the title from the response (it should be in JSON format)
            import json
            try:
                title_data = json.loads(title_response.content)
                title = title_data.get("title", "Untitled")
            except:
                # If parsing fails, use the raw content as the title
                title = title_response.content.strip()
            
            if self.chat_id is not None:
                self.chats[self.chat_id]["name"] = title
    
    def handle_command(self, command: str):
        """Handle special commands"""
        if command.startswith("/exit"):
            self.save_and_exit()
            return True
        elif command.startswith("/model"):
            # Let the user select a new model
            selected_provider, selected_model = self.model_selector.select_model(
                self.current_provider, 
                self.current_model
            )
            
            if selected_provider is not None and selected_model is not None:
                self.current_provider = selected_provider
                self.current_model = selected_model
                
                # Update client with new provider settings
                url = self.config["providers"][self.current_provider]["url"]
                key = self.config["providers"][self.current_provider]["key"]
                self.client_manager.setup_client(url, key)
                
                if self.is_new_chat:
                    self.config["default_model"] = [self.current_provider, self.current_model]
                else:
                    if self.chat_id is not None:
                        self.chats[self.chat_id]["model"] = [self.current_provider, self.current_model]
                
                # Redisplay the conversation after model change
                self.chat_display.show_conversation(self.current_conversation)
        elif command.startswith("/new"):
            # Start a new chat
            self.client_manager.client = None
            self.current_conversation = Conversation()
            self.current_provider = None
            self.current_model = None
            self.current_files = {}
            self.in_chat = True
            self.chat_id = None
            self.is_new_chat = True
        elif command.startswith("/help"):
            self.console.print(self.translate("help"))
        
        return False  # Don't exit the application
    
    def run(self):
        """Run the main application loop"""
        self.load_config()
        self.load_chats()
        self.setup_initial_state()
        
        while True:
            # Get provider and model names for the prompt
            provider_name = "None"
            model_name = "None"
            try:
                provider_name = self.config["providers"][self.current_provider]["name"]
                model_name = self.config["providers"][self.current_provider]["models"][self.current_model]["name"]
            except:
                pass
            
            # Get user input
            try:
                user_input = input(f"[{model_name} | {provider_name}] >>> ").strip()
            except EOFError:
                print("^D")
                user_input = "/exit"
            except KeyboardInterrupt:
                print()
                user_input = "/exit"
            
            # Handle empty input (try to complete an incomplete message)
            if not user_input and self.current_conversation.ends_incompletely():
                if self.client_manager.client is None:
                    self.console.print(self.translate("error.no_client"))
                    continue
                
                if self.current_model is None:
                    self.console.print(self.translate("error.no_model"))
                    continue
                
                model_info = self.config["providers"][self.current_provider]["models"][self.current_model]
                assistant_response = self.client_manager.post_stream(
                    self.current_conversation.to_json(f"该助手为{model_info['name']}。"),
                    model_info["id"],
                    {},
                    self.console
                )
                
                if assistant_response:
                    self.current_conversation.replace_last(assistant_response)
                    if self.chat_id is not None:
                        self.chats[self.chat_id]["msgs"] = self.current_conversation.serialize()
            
            # Handle empty input when conversation ends with user message
            elif not user_input and self.current_conversation.ends_with_user():
                if self.client_manager.client is None:
                    self.console.print(self.translate("error.no_client"))
                    continue
                
                if self.current_model is None:
                    self.console.print(self.translate("error.no_model"))
                    continue
                
                model_info = self.config["providers"][self.current_provider]["models"][self.current_model]
                assistant_response = self.client_manager.post_stream(
                    self.current_conversation.to_json(f"该助手为{model_info['name']}。"),
                    model_info["id"],
                    {},
                    self.console
                )
                
                if assistant_response:
                    self.current_conversation.append(assistant_response)
                    if self.chat_id is not None:
                        self.chats[self.chat_id]["msgs"] = self.current_conversation.serialize()
                continue
            
            # Handle regular user input (not starting with /)
            elif user_input and not user_input.startswith("/"):
                if self.client_manager.client is None:
                    self.console.print(self.translate("error.no_client"))
                    continue
                
                if self.current_model is None:
                    self.console.print(self.translate("error.no_model"))
                    continue
                
                model_info = self.config["providers"][self.current_provider]["models"][self.current_model]
                
                # Add user message to conversation
                self.current_conversation.append(UserMsg(user_input, self.current_files))
                
                # Create new chat if this is the first message
                if self.is_new_chat:
                    self.chats.append({
                        "name": "_", 
                        "model": [self.current_provider, self.current_model], 
                        "msgs": self.current_conversation.serialize()
                    })
                    self.chat_id = len(self.chats) - 1
                    self.is_new_chat = False
                
                self.current_files = {}  # Clear files after sending
                
                # Get response from AI
                assistant_response = self.client_manager.post_stream(
                    self.current_conversation.to_json(f"该助手为{model_info['name']}。"),
                    model_info["id"],
                    {},
                    self.console
                )
                
                if assistant_response:
                    self.current_conversation.append(assistant_response)
                    if self.chat_id is not None:
                        self.chats[self.chat_id]["msgs"] = self.current_conversation.serialize()
                
                # Generate title for the conversation
                self.generate_title()
            
            # Handle commands
            elif user_input.startswith("/"):
                if self.handle_command(user_input):
                    break  # Exit if command indicates to exit
    
    def save_and_exit(self):
        """Save current state and exit the application"""
        # Update config with last chat
        if self.chat_id is not None:
            self.config["last_chat"] = self.chat_id
        
        # Save config and chats
        save_json_file("config.json", self.config)
        save_json_file("chats.json", self.chats)
        
        self.console.print(self.translate("exit"))