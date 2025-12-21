import msgs
import json
import openai
import os
import rich
import sys
import translations
import getch
translation = translations.zh_s

def translate(key: str):
    a = translation.get(key)
    if a: return a
    else: return key

console = rich.console.Console(highlight=False)

# 处理一下，不然会出现莫名其妙的问题。
for name in os.environ.keys():
    if len(name) > 5 and name[-6] == "_" and name[-5:].lower() == "proxy":
        del os.environ[name]

def post_simple(messages: list, client: openai.OpenAI, model: str, config: dict):

    kwargs = {**config, "stream": False, "model": model, "messages": messages}
    completion = client.chat.completions.create(**kwargs)

    if (messages[-1]["role"] == "assistant" and messages[-1]["prefix"]):
        content_list.append(messages[-1]["content"])

    return completion.choices[0].message.content

def post(messages: list, client: openai.OpenAI, model: str, config: dict):

    kwargs = {**config, "stream": True, "model": model, "messages": messages}
    stream = client.chat.completions.create(**kwargs)

    incomplete = False
    reasoning_list = []
    content_list = []
    if (messages[-1]["role"] == "assistant" and messages[-1]["prefix"]):
        content_list.append(messages[-1]["content"])
    last_event = None
    state = None

    try:
        for event in stream:
            last_event = event
            if len(event.choices) == 0: continue
            delta = event.choices[0].delta
            if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                if state is None:
                    console.print("[bold #a0a0a0]Thinking...[/]")
                state = "reasoning_content"
                reasoning_list.append(delta.reasoning_content)
                console.print("[#a0a0a0]"+delta.reasoning_content+"[/]", end='')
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
        if (not content): return None
        if (reasoning): return msgs.ReasonAssistantMsg(reasoning, content, incomplete)
        elif (content): return msgs.AssistantMsg(content, incomplete)

def show(messages: msgs.Msgs):
    def out(cur):
        if cur == 0: return # 隐藏系统指令（其实是Placeholder）
        if messages.msgs[cur].child_index != -1:
            if len(messages.msgs[cur].children) == 1:
                text = ""
            else:
                cho = messages.msgs[cur].child_index + 1
                if cho % 10 == 1:
                    chotext = f"{cho}st"
                elif cho % 10 == 2:
                    chotext = f"{cho}nd"
                elif cho % 10 == 3:
                    chotext = f"{cho}rd"
                else:
                    chotext = f"{cho}th"
                text = f", with {len(messages.msgs[cur].children)} children, now the {chotext} one"
        else:
            text = ""
        if messages.msgs[cur].type() == "UserMsg":
            console.print(">>> ", end="")
        if messages.msgs[cur].type() == "ReasonAssistantMsg":
            console.print(f"[bold #a0a0a0]Thinking...\n[/][#a0a0a0]{messages.msgs[cur].msg.reasoning}\n[/][bold #a0a0a0]... done thinking\n\n[/]", end = "")
        if messages.msgs[cur].msg.content:
            print(messages.msgs[cur].msg.content, end="")
        console.print(f" [italic #808080](No.{cur}{text})[/]")
    cur = 0
    while messages.msgs[cur].child_index != -1:
        out(cur)
        cur = messages.msgs[cur].children[messages.msgs[cur].child_index]
    out(cur)

def load_file(name: str):
    var = None
    if (os.path.exists(name)):
        try:
            with open(name, "r", encoding="utf8") as fp:
                var = json.load(fp)
        except:
            with open(name+".broken", "w", encoding="utf8") as fp:
                with open(name, "r", encoding="utf8") as fp2:
                    fp.write(fp2.read())
    return var

config = load_file("config.json")
if (config is None):
    config = {"last_chat": None, "default_model": [None, None], "providers": []}
    console.print(translate("welcome"))
else:
    console.print(translate("enter"))

chats = load_file("chats.json")
if (chats is None): chats = []

new_chat = False
client = None
current_msgs = msgs.Msgs()
current_provider = None
current_model = None
current_files = {}
in_chat = True
chat_id = None

try:
    current_provider, current_model = config["default_model"]
    url = config["providers"][current_provider]["url"]
    key = config["providers"][current_provider]["key"]
    client = openai.OpenAI(base_url=url, api_key=key)
except:
    console.print(translate("error.no_model"))

if (config.get("last_chat") is None):
    new_chat = True
    console.print(translate("chat.name.new"))
else:
    chat_id = config["last_chat"]
    try:
        current_msgs.deserialize(chats[chat_id]["msgs"])
        current_provider, current_model = chats[chat_id]["model"]
        url = config["providers"][current_provider]["url"]
        key = config["providers"][current_provider]["key"]
        client = openai.OpenAI(base_url=url, api_key=key)
        show(current_msgs)
        console.print(translate("chat.name").replace("NAME", chats[chat_id]["name"]))
    except:
        print(translate("error.failed.chat"))
        current_msgs = msgs.Msgs()
        chat_id = None
    
def choose_model():
    global config, current_provider, current_model, client
    models_cnt = 0
    selected = 0
    selected_provider = None
    selected_model = None
    for provideri in range(len(config["providers"])):
        selected_provider = 0 # 万一后面没有，可以保底；万一后面有，可以被覆盖。
        if (provideri == current_provider):
            selected_provider = provideri
            selected = models_cnt # 同上
            selected_model = None # 同上
        if (config["providers"][provideri]["models"] == []):
            models_cnt += 1
        for modeli in range(len(config["providers"][provideri]["models"])):
            if (provideri == current_provider):
                selected_model = 0 # 同上
                if (modeli == current_model):
                    selected = models_cnt
                    selected_model = modeli
            models_cnt += 1
    while True:
        lines = []
        i = 0
        for provideri in range(len(config["providers"])):
            lines.append(config['providers'][provideri]['name'].upper())
            if (config["providers"][provideri]["models"] == []):
                prefix = "   "
                if (i == selected):
                    prefix = " * "
                    selected_provider = provideri
                    selected_model = None
                i += 1
                lines.append(prefix + "(Empty)")
            for modeli in range(len(config["providers"][provideri]["models"])):
                prefix = "   "
                if (i == selected):
                    prefix = " * "
                    selected_provider = provideri
                    selected_model = modeli
                i += 1
                lines.append(prefix + config["providers"][provideri]["models"][modeli]["name"])
        if lines: cache = "\n".join(lines)
        else: cache = "(EMPTY)"
        print("\033c", end=cache+"\n"+translate("help.models"))
        print()
        k = getch.getkey()
        if k in ['z','x','Z','X','\x04', ' ', '\r']:
            url = config["providers"][selected_provider]["url"]
            key = config["providers"][selected_provider]["key"]
            client = openai.OpenAI(base_url=url, api_key=key)
            current_provider = selected_provider
            current_model = selected_model
            break
        if k in ['\x03']: break
        if k in ['w','W','UP']:
           if selected > 0: selected -= 1
        if k in ['s','S','DOWN']:
           if selected+1 < models_cnt: selected += 1
        if k in ['o','O']:
            try:
                console.print(translate("provider.name.ask"))
                name = input().strip()
                if not name: continue
                console.print(translate("provider.url.ask"))
                url = input().strip()
                if not url: continue
                console.print(translate("provider.key.ask"))
                key = input().strip()
                if not key: continue
            except KeyboardInterrupt:
                continue
            config["providers"].append({"name": name, "url":url, "key":key, "models":[]})
            models_cnt += 1
            if (selected_provider is None):
                selected_provider = 0
            if (config["default_model"][0] is None):
                config["default_model"][0] = 0
                current_provider = 0
                client = openai.OpenAI(base_url=url, api_key=key)
        if k in ['l','L']:
            if (selected_provider is None):
                console.print(translate("error.no_client"))
                input()
                continue
            openai.base_url = config["providers"][selected_provider]["url"]
            openai.api_key = config["providers"][selected_provider]["key"]
            if (openai.base_url.startswith(("https://api.deepseek.com/","http://api.deepseek.com/"))): # 特殊处理一下深度求索的模型地址
                openai.base_url = "https://api.deepseek.com/"
            console.print(translate("loading"))
            try:
                models = openai.models.list()
                print("\n".join([i.id for i in models]))
            except Exception as e:
                console.print(translate("error.failed_models"))
                console.print(rich.text.Text(e, style="bold red"))
            console.print(translate("press"))
            getch.getkey()
        if k in ['m','M']:
            if (selected_provider is None):
                console.print(translate("error.no_client"))
                input()
                continue
            try:
                console.print(translate("model.id.ask"))
                id = input().strip()
                if not id: continue
                console.print(translate("model.name.ask"))
                name = input().strip()
                if not name: continue
            except KeyboardInterrupt:
                continue
            if (selected_model is None):
                selected_model = 0
            if (config["default_model"][1] is None):
                config["default_model"][1] = 0
                current_model = 0
            if (config["providers"][selected_provider]["models"] != []): models_cnt += 1
            config["providers"][selected_provider]["models"].append({"name": name, "id": id})
    print("\033c", end="")

while True:
    if in_chat:
        provider_name = "None"
        model_name = "None"
        try:
            provider_name = config["providers"][current_provider]["name"]
            model_name = config["providers"][current_provider]["models"][current_model]["name"]
        except:
            pass
        try:
            user = input(f"[{model_name} | {provider_name}] >>> ").strip()
        except EOFError:
            print("^D")
            user = "/exit"
        except KeyboardInterrupt:
            print()
            user = "/exit"

        # 补全消息。
        if (not user) and current_msgs.ends_incompletely():
            model = None
            if (client is None):
                console.print(translate("error.no_client"))
                continue
            if (current_model is None):
                console.print(translate("error.no_model"))
                continue
            model = config["providers"][current_provider]["models"][current_model]
            assistant = post(current_msgs.json(f"该助手为{model['name']}。"), client, model["id"], {})
            if assistant:
                current_msgs.replace_last(assistant)
                chats[chat_id]["msgs"] = current_msgs.serialize()

        # 以用户结尾，可能是上次发送失败。
        if (not user) and current_msgs.ends_with_user():
            model = None
            if (client is None):
                console.print(translate("error.no_client"))
                continue
            if (current_model is None):
                console.print(translate("error.no_model"))
                continue
            model = config["providers"][current_provider]["models"][current_model]
            assistant = post(current_msgs.json(f"该助手为{model['name']}。"), client, model["id"], {})
            if assistant:
                current_msgs.append(assistant)
                chats[chat_id]["msgs"] = current_msgs.serialize()
            continue

        # 正常发送。
        if bool(user) and (not user.startswith("/")):
            model = None
            if (client is None):
                console.print(translate("error.no_client"))
                continue
            if (current_model is None):
                console.print(translate("error.no_model"))
                continue
            model = config["providers"][current_provider]["models"][current_model]
            current_msgs.append(msgs.UserMsg(user, current_files))
            if new_chat:
                chats.append({"name":"_", "model":[current_provider,current_model], "msgs":current_msgs.serialize()})
                chat_id = len(chats)-1
                new_chat = False
            current_files = {}
            assistant = post(current_msgs.json(f"该助手为{model['name']}。"), client, model["id"], {})
            if assistant:
                current_msgs.append(assistant)
                chats[chat_id]["msgs"] = current_msgs.serialize()
            console.print(translate("generating_title"))
            temp = msgs.Msgs()
            temp.deserialize(current_msgs.serialize())
            temp.append(msgs.UserMsg(translate("prompt.generate_title"))) # \n【输出】JSON格式：{ \"title\": \"your concise title here\" }
            name = post(temp.json(f"该助手为{model['name']}。"), client, model["id"], {})
            chats[chat_id]["name"] = name.content.strip()

        # 处理命令。
        if user.startswith("/"):
            if user.startswith("/exit"):
                break
            elif user.startswith("/model"):
                choose_model()
                if new_chat:
                    config["default_model"] = [current_provider, current_model]
                else:
                    chats[chat_id]["model"] = [current_provider, current_model]
                show(current_msgs)
            elif user.startswith("/delete"):
                console.print(translate("delete.ask"))
                yes = False
                while True:
                    cache = []
                    if yes: cache.append(f"[{translate('yes')}]")
                    else: cache.append(f" {translate('yes')} ")
                    if not yes: cache.append(f"[{translate('no')}]")
                    else: cache.append(f" {translate('no')} ")
                    cache.append("\n")
                    cache = "".join(cache)
                    print("\033c", end=cache)
                    k = getch.getkey()
                    if k in ['z','x','Z','X','\x04','\x03']:
                        break
                    if k in [' ','\r']:
                        break
                    if k in ['d','D','a','A','RIGHT','LEFT']:
                        yes = not yes
                print("\033c", end="")
                show(current_msgs)
            elif user.startswith("/new"):
                client = None
                current_msgs = msgs.Msgs()
                current_provider = None
                current_model = None
                current_files = {}
                in_chat = True
                chat_id = None
                new_chat = True
                if config["default_model"][0] is not None:
                    try:
                        current_provider, current_model = config["default_model"]
                        url = config["providers"][current_provider]["url"]
                        key = config["providers"][current_provider]["key"]
                        client = openai.OpenAI(base_url=url, api_key=key)
                    except:
                        pass
                console.print("\033c"+translate("chat.name.new"))
            elif user.startswith("/file"):
                try:
                    console.print(translate("file.ask"))
                    file_name = input().strip()
                    if (not os.path.isfile(file_name)):
                        console.print(translate("error.no.file"))
                    try:
                        with open(file_name,"r") as fp:
                            current_files[file_name] = fp.read()
                    except Exception as e:
                        console.print(translate("error.failed.file"))
                        console.print(rich.text.Text(str(e), style="bold red"))
                except KeyboardInterrupt:
                    continue
            else:
                print(translate("help"))
config["last_chat"] = chat_id

console.print(translate("exit"))
with open("config.json", "w", encoding="utf8") as fp:
    json.dump(config, fp, ensure_ascii=False, indent=4)
with open("chats.json", "w", encoding="utf8") as fp:
    json.dump(chats, fp, ensure_ascii=False, indent=4)
