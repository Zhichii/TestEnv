"""
Message models for the chat application
"""

from typing import Dict, List, Any


class Msg:
    """Base message class"""
    def __init__(self, role: str = "", content: str = ""):
        self.role = role
        self.content = content
    
    def json(self) -> dict:
        """Convert message to JSON format for API calls"""
        return {"role": self.role, "content": self.content}
    
    def serialize(self) -> dict:
        """Serialize message to dictionary format for storage"""
        return {"role": self.role, "content": self.content}
    
    def deserialize(self, data: dict):
        """Deserialize message from dictionary format"""
        self.role = data["role"]
        self.content = data["content"]
    
    def __repr__(self):
        return str(self.serialize())


class UserMsg(Msg):
    """User message class with file support"""
    def __init__(self, content: str = "", files: dict = None):
        super().__init__("user", content)
        self.files = dict(files) if files else {}  # Copy files dict
    
    def json(self) -> dict:
        """Convert user message to JSON format, including file content"""
        result = []
        for filename, content in self.files.items():
            result.append(f"[file name]: {filename}\n[file content begin]\n{content}\n[file content end]\n\n")
        result.append(self.content)
        return {"role": self.role, "content": "".join(result)}
    
    def serialize(self) -> dict:
        """Serialize user message with file information"""
        serialized = super().serialize()
        serialized["files"] = dict(self.files)
        return serialized
    
    def deserialize(self, data: dict):
        """Deserialize user message with file information"""
        super().deserialize(data)
        self.files = dict(data.get("files", {}))


class AssistantMsg(Msg):
    """Assistant message class with completion status"""
    def __init__(self, content: str = "", incomplete: bool = False):
        super().__init__("assistant", content)
        self.status = "incomplete" if incomplete else "complete"
    
    def json(self) -> dict:
        """Convert assistant message to JSON format"""
        result = super().json()
        if self.status == "incomplete":
            result["prefix"] = True
            result["partial"] = True
        return result
    
    def serialize(self) -> dict:
        """Serialize assistant message with status"""
        serialized = super().serialize()
        serialized["status"] = self.status
        return serialized
    
    def deserialize(self, data: dict):
        """Deserialize assistant message with status"""
        super().deserialize(data)
        self.status = data.get("status", "complete")


class ReasonAssistantMsg(AssistantMsg):
    """Assistant message with reasoning content"""
    def __init__(self, reasoning: str = "", content: str = "", incomplete: bool = False):
        super().__init__(content, incomplete)
        self.reasoning = reasoning
    
    def json(self, with_reasoning: bool = True) -> dict:
        """Convert reason assistant message to JSON format"""
        result = super().json()
        if with_reasoning:
            result["reasoning_content"] = self.reasoning
        return result
    
    def serialize(self) -> dict:
        """Serialize reason assistant message with reasoning"""
        serialized = super().serialize()
        serialized["reasoning"] = self.reasoning
        return serialized
    
    def deserialize(self, data: dict):
        """Deserialize reason assistant message with reasoning"""
        super().deserialize(data)
        self.reasoning = data.get("reasoning", "")


class Conversation:
    """Conversation manager with branching support"""
    
    class PositionedMessage:
        """Wrapper for messages with positioning information"""
        def __init__(self, msg: Msg, parent_idx: int):
            self.msg = msg
            self.parent = parent_idx
            self.children = []  # List of child indices
            self.child_index = -1  # Currently selected child index
        
        def json(self) -> dict:
            """Get JSON representation of the message"""
            return self.msg.json()
        
        def type(self) -> str:
            """Get the type of the wrapped message"""
            return type(self.msg).__name__
        
        def serialize(self) -> dict:
            """Serialize positioned message"""
            return {
                "type": self.type(),
                "msg": self.msg.serialize(),
                "parent": self.parent,
                "children": self.children[:],  # Create a copy
                "child_index": self.child_index
            }
        
        def deserialize(self, data: dict):
            """Deserialize positioned message"""
            msg_type = data["type"]
            if msg_type == "Msg":
                self.msg = Msg()
            elif msg_type == "UserMsg":
                self.msg = UserMsg()
            elif msg_type == "AssistantMsg":
                self.msg = AssistantMsg()
            elif msg_type == "ReasonAssistantMsg":
                self.msg = ReasonAssistantMsg()
            else:
                raise ValueError(f"Unknown message type: {msg_type}")
            
            self.msg.deserialize(data["msg"])
            self.parent = data["parent"]
            self.children = list(data["children"])
            self.child_index = data["child_index"]
        
        def __repr__(self):
            return str(self.serialize())
    
    def __init__(self):
        # Start with a system message
        self.messages = [Conversation.PositionedMessage(
            Msg("system", content="你是一个有帮助的助手。"), 
            -1
        )]
    
    def get_last_message_idx(self) -> int:
        """Get the index of the last message in the current conversation path"""
        idx = 0
        while self.messages[idx].child_index != -1:
            current_msg = self.messages[idx]
            idx = current_msg.children[current_msg.child_index]
        return idx
    
    def ends_with_user(self) -> bool:
        """Check if the conversation ends with a user message"""
        last_idx = self.get_last_message_idx()
        last_msg = self.messages[last_idx]
        return last_msg.type() == "UserMsg"
    
    def ends_incompletely(self) -> bool:
        """Check if the conversation ends with an incomplete assistant message"""
        last_idx = self.get_last_message_idx()
        last_msg = self.messages[last_idx]
        if last_msg.type() in ("AssistantMsg", "ReasonAssistantMsg"):
            return last_msg.msg.status == "incomplete"
        return False
    
    def append(self, message: Msg):
        """Append a new message to the conversation"""
        last_idx = self.get_last_message_idx()
        new_idx = len(self.messages)
        
        self.messages.append(Conversation.PositionedMessage(message, last_idx))
        self.messages[last_idx].children.append(new_idx)
        self.messages[last_idx].child_index = len(self.messages[last_idx].children) - 1
    
    def replace_last(self, message: Msg) -> bool:
        """Replace the last message if it was incomplete"""
        if not self.ends_incompletely():
            return False
        
        last_idx = self.get_last_message_idx()
        self.messages[last_idx].msg = message
        return True
    
    def switch_to(self, idx: int):
        """Switch the conversation path to a specific message index"""
        self.messages[idx].child_index = -1
    
    def to_json(self, system_prompt: str = "你是一个有帮助的助手。") -> List[dict]:
        """Convert the conversation to JSON format for API calls"""
        result = [{"role": "system", "content": system_prompt}]
        
        idx = 0
        while self.messages[idx].child_index != -1:
            current_msg = self.messages[idx]
            idx = current_msg.children[current_msg.child_index]
            result.append(self.messages[idx].json())
        
        return result
    
    def serialize(self) -> List[dict]:
        """Serialize the entire conversation"""
        return [msg.serialize() for msg in self.messages]
    
    def deserialize(self, data: List[dict]):
        """Deserialize a conversation from serialized data"""
        self.messages = []
        for item in data:
            pos_msg = Conversation.PositionedMessage(Msg(), -1)
            pos_msg.deserialize(item)
            self.messages.append(pos_msg)
    
    def __repr__(self):
        return str(self.serialize())