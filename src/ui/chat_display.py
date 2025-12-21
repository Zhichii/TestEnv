"""
UI components for displaying chat conversations
"""

from rich.console import Console
from rich.text import Text
from ..models.message_models import Conversation


class ChatDisplay:
    """Handles the display of chat conversations"""
    
    def __init__(self, console: Console):
        self.console = console
    
    def show_conversation(self, conversation: Conversation):
        """Display the current conversation path"""
        def output_message(msg_idx):
            # Hide system instructions (actually Placeholder)
            if msg_idx == 0:
                return
            
            # Determine child selection text
            msg_obj = conversation.messages[msg_idx]
            if msg_obj.child_index != -1:
                if len(msg_obj.children) == 1:
                    child_text = ""
                else:
                    choice_num = msg_obj.child_index + 1
                    if choice_num % 10 == 1 and choice_num != 11:
                        choice_text = f"{choice_num}st"
                    elif choice_num % 10 == 2 and choice_num != 12:
                        choice_text = f"{choice_num}nd"
                    elif choice_num % 10 == 3 and choice_num != 13:
                        choice_text = f"{choice_num}rd"
                    else:
                        choice_text = f"{choice_num}th"
                    child_text = f", with {len(msg_obj.children)} children, now the {choice_text} one"
            else:
                child_text = ""
            
            # Display message based on type
            current_msg = conversation.messages[msg_idx]
            if current_msg.type() == "UserMsg":
                self.console.print(">>> ", end="")
            
            if current_msg.type() == "ReasonAssistantMsg":
                self.console.print(
                    f"[bold #a0a0a0]Thinking...\n[/][#a0a0a0]{current_msg.msg.reasoning}\n[/][bold #a0a0a0]... done thinking\n\n[/]", 
                    end=""
                )
            
            if current_msg.msg.content:
                print(current_msg.msg.content, end="")
            
            self.console.print(f" [italic #808080](No.{msg_idx}{child_text})[/]")
        
        # Traverse the conversation path and display messages
        current_idx = 0
        while conversation.messages[current_idx].child_index != -1:
            output_message(current_idx)
            current_msg = conversation.messages[current_idx]
            current_idx = current_msg.children[current_msg.child_index]
        
        output_message(current_idx)