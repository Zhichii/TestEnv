from openai.types.chat.chat_completion_chunk import ChoiceDeltaToolCall

class Msg:
    def __init__(self, role: str = "", content: str = ""):
        self.role = role
        self.content = content
    def json(self) -> dict:
        ret = {"role":self.role,"content":self.content}
        return ret
    def serialize(self) -> dict:
        return {"role": self.role,
                "content": self.content}
    def deserialize(self, s: dict):
        self.role = s["role"]
        self.content = s["content"]
    def __repr__(self):
        return str(self.serialize())
class UserMsg(Msg):
    def __init__(self, content: str = "", files: dict = {}):
        super().__init__("user", content)
        self.files = dict(files) # 复制一份
    def json(self) -> dict:
        result = []
        for file in self.files:
            result.append(f"[file name]: {file}\n[file content begin]\n{self.files[file]}\n[file content end]\n\n")
        result.append(self.content)
        ret = {"role": self.role,"content": "".join(result)}
        return ret
    def serialize(self) -> dict:
        sup = super().serialize()
        sup["files"] = {}
        for file in self.files:
            sup["files"][file] = self.files[file]
        return sup
    def deserialize(self, s: dict):
        super().deserialize(s)
        self.files = {}
        for file in s["files"]:
            self.files[file] = s["files"][file]
class AssistantMsg(Msg):
    def __init__(self, content: str = "", incomplete: bool = False):
        super().__init__("assistant", content)
        self.status = "complete" if not incomplete else "incomplete"
    def json(self) -> dict:
        sup = super().json()
        if self.status == "incomplete":
            sup["prefix"] = True
            sup["partial"] = True
        return sup
    def serialize(self) -> dict:
        sup = super().serialize()
        sup["status"] = self.status
        return sup
    def deserialize(self, s: dict):
        super().deserialize(s)
        self.status = s["status"]
class ReasonAssistantMsg(AssistantMsg):
    def __init__(self, reasoning: str = "", content: str = "", incomplete: bool = False):
        super().__init__(content, incomplete)
        self.reasoning = reasoning
    def json(self, with_reasoning: bool = True) -> dict:
        sup = super().json()
        if with_reasoning: data["reasoning_content"] = self.reasoning
        return sup
    def serialize(self) -> dict:
        sup = super().serialize()
        sup["reasoning"] = self.reasoning
        return sup
    def deserialize(self, s: dict):
        super().deserialize(s)
        self.reasoning = s["reasoning"]

class Msgs:
    class PosMsg: # Message with position tags
        def __init__(self, msg: Msg, parent: int):
            self.msg = msg
            self.parent = parent
            self.children = []
            self.child_index = -1 # The child selected
        def json(self):
            return self.msg.json()
        def type(self):
            return type(self.msg).__name__
        def serialize(self):
            return {"type": self.type(),
                    "msg": self.msg.serialize(),
                    "parent": self.parent,
                    "children": self.children,
                    "child_index": self.child_index}
        def deserialize(self, s: dict):
            if (s["type"] == "Msg"): self.msg = Msg()
            if (s["type"] == "UserMsg"): self.msg = UserMsg()
            if (s["type"] == "AssistantMsg"): self.msg = AssistantMsg()
            if (s["type"] == "ReasonAssistantMsg"): self.msg = ReasonAssistantMsg()
            self.msg.deserialize(s["msg"])
            self.parent = s["parent"]
            self.children = list(s["children"])
            self.child_index = s["child_index"]
        def __repr__(self):
            return str(self.serialize())
    msgs: list[PosMsg]
    def __init__(self):
        self.msgs = [Msgs.PosMsg(Msg("system", content="你是一个有帮助的助手。"), -1)]
    def get_last(self):
        idx = 0
        while self.msgs[idx].child_index != -1:
            new = self.msgs[idx]
            idx = new.children[new.child_index]
        return idx
    def ends_with_user(self) -> bool:
        latest = self.msgs[self.get_last()]
        if (latest.type() == "UserMsg"): return True
        return False
    def ends_incompletely(self) -> bool:
        latest = self.msgs[self.get_last()]
        if (latest.type() in ("AssistantMsg","ReasonAssistantMsg")):
            if (latest.msg.status == "incomplete"): return True
        return False
    def append(self, message: Msg):
        last = self.get_last()
        self.msgs.append(Msgs.PosMsg(message, last))
        self.msgs[last].children.append(len(self.msgs)-1)
        self.msgs[last].child_index = len(self.msgs[last].children)-1
    def replace_last(self, message: Msg):
        if (not self.ends_incompletely()): return False
        last = self.get_last()
        self.msgs[last].msg = message
    def switch_to(self, idx: int):
        self.msgs[idx].child_index = -1
    def json(self, system: str = "你是一个有帮助的助手。"):
        li = []
        idx = 0
        li.append({"role": "system", "content": system})
        while self.msgs[idx].child_index != -1:
            new = self.msgs[idx]
            idx = new.children[new.child_index]
            li.append(self.msgs[idx].json())
        return li
    def serialize(self):
        return [i.serialize() for i in self.msgs]
    def deserialize(self, s: list):
        self.msgs = []
        for i in s:
            self.msgs.append(Msgs.PosMsg(Msg(), -1))
            self.msgs[-1].deserialize(i)
    def __repr__(self):
        return str(self.serialize())
