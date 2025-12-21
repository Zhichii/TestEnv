"""
Translations module for the chat application
"""

zh_s = {
    "help": """
用法：
    /exit - 保存并退出。
    /models - 修改提供商或选择模型。
关于：
    名称 - TwT。
    版本 - 2.0.0 开发中。
    作者 - 山邱HillQiu: 
        腾讯QQ号 - 858345934。
        腾讯微信号 - HillQiu2025。
""",
    "help.models": """
用法：
    W键/上方向键 - 向上选择一个模型。
    S键/下方向键 - 向下选择一个模型。
    Z键/X键/Ctrl+D - 选择该模型并退出
    O键 - 添加一个提供商。
    L键 - 列出当前提供商的可用模型（需要网络）。
    M键 - 在当前提供商下添加一个模型。
    U键 - 修改当前模型所属的提供商。
    E键 - 修改当前模型的配置。
""",
    "yes": "是的",
    "no": "并非",
    "chat.name.new": "[italic #808080]（新对话）[/]",
    "chat.name": "[italic #808080]（NAME）[/]",
    "welcome": "[bold]欢迎来到TwT！[/]",
    "enter": "[italic #808080]欢迎来到TwT……[/]",
    "exit": "[italic #808080]正在退出TwT……[/]",
    "working": "[italic #808080]抱歉，正在完善中……[/]",
    "loading": "[italic #808080]加载中……[/]",
    "generating_title": "[italic #808080]自动生成标题中……[/]",
    "press": "[italic #808080]按任意键以继续……[/]",
    "error.no_client": "[bold red]错误：请输入/model添加一个提供商，添加一个模型并选择它。[/]",
    "error.no_model": "[bold red]错误：请输入/model添加一个模型并选择它。[/]",
    "error.failed_models": "[bold red]错误：未成功获取模型，请检查网络连接或地址是否符合[bold blue]https://[/]api.openai.com/v1[bold blue]/[/]格式）[/]",
    "error.no.file": "[bold red]错误：文件不存在或者是目录。[/]",
    "error.failed.file": "[bold red]错误：文件读取失败。请检查路径、权限、文件类型和编码。[/]",
    "error.failed.chat": "[bold red]错误：对话加载失败。[/]",
    "provider.name.ask": "请输入提供商名称（直接按下回车则取消）：",
    "provider.url.ask": "请输入提供商API地址（直接按下回车则取消；需符合[bold red]https://[/]api.openai.com/v1[bold red]/[/]格式）：",
    "provider.key.ask": "请输入密钥（直接按下回车则取消）：",
    "model.id.ask": "请输入模型ID（直接按下回车则取消）：",
    "model.name.ask": "请输入模型名字（直接按下回车则取消）：",
    "file.ask": "请输入文件地址（不需要加引号）：",
    "delete.ask": "真的要删除对话NAME吗？（永久消失）",
    "prompt.generate_title": "【任务】\n概括当前全部对话，生成一个短语（大概不要超过7字就行，无需过于纠结字数）作为标题，便于检索与分类，不要刻意使用冒号等标点符号。直接给出。"
}

en = {
    "help": """
Usage: 
    /exit - Save and exit. 
    /models - Change the provider or select a model. 
About:
    Name - TwT.
    Version - 2.0.0 Dev.
    Author - HillQiu:
        Tencent QQ ID - 858345934.
        Tencent WeChat ID - HillQiu2025.
""",
    "help.models": """
Usage:
    W key/Up arrow key - Select a model upward.
    S key/Down arrow key - Select a model downward.
    Z key/X key/Ctrl+D - Select this model and exit.
    O key - Add a provider.
    M key - Activate a model under the current provider.
    U key - Modify the provider of the current model.
    E key - Modify the configuration of the current model.
""",
    "welcome": "[bold]Welcome to TwT![/]",
    "exit": "[italic #808080]Exiting TwT……[/]",
    "working": "[italic #808080]Sorry, working on completion...[/]",
    "error.no_client": "[bold red]Error: Please enter /models to add a provider, activate a model, and select it.[/]",
    "error.no_model": "[bold red]Error: Please enter /models to activate a model and select it.[/]",
    "prompt.generate_title": "【任务】\n概括当前全部对话，生成一个短语（大概不要超过7字就行，无需过于纠结字数）作为标题，便于检索与分类，不要刻意使用冒号等标点符号。直接给出。"
}

zh_t = {
    "help": """
用法：
    /exit - 儲存並退出。
    /models - 修改提供商或選擇模型。
關於：
    名稱 - TwT。
    版本 - 2.0.0 開發中。
    作者 - 山邱HillQiu:
        騰訊QQ號 - 858345934。
        騰訊微信號 - HillQiu2025。
""",
    "help.models": """
用法：
    W鍵/上方向鍵 - 向上選擇一個模型。
    S鍵/下方向鍵 - 向下選擇一個模型。
    Z鍵/X鍵/Ctrl+D - 選擇該模型並退出
    O鍵 - 新增一個提供商。
    M鍵 - 在當前提供商下啟動模型。
    U鍵 - 修改當前模型所屬的提供商。
    E鍵 - 修改當前模型的配置。
""",
    "welcome": "[bold]歡迎來到TwT！[/]",
    "exit": "[italic #808080]正在退出TwT……[/]",
    "working": "[italic #808080]抱歉，正在完善中……[/]",
    "error.no_client": "[bold red]錯誤：請輸入/models新增一個提供商，啟動一個模型並選擇它。[/]",
    "error.no_model": "[bold red]錯誤：請輸入/models啟動一個模型並選擇它。[/]",
    "prompt.generate_title": "【任务】\n概括当前全部对话，生成一个短语（大概不要超过7字就行，无需过于纠结字数）作为标题，便于检索与分类，不要刻意使用冒号等标点符号。直接给出。"
}

# 我不懂日语所以无法检验……
ja = {
    "help": """
使い方：
    /exit - 保存して終了します。
    /models - プロバイダーを変更するか、モデルを選択します。
このソフトウェアについて：
    名称 - TwT。
    バージョン - 2.0.0 開発中。
    著者 - 山邱HillQiu:
        Tencent QQ ID - 858345934。
        Tencent WeChat ID - HillQiu2025。
""",
    "help.models": """
使い方：
    Wキー/上矢印キー - モデルを上に選択します。
    Sキー/下矢印キー - モデルを下に選択します。
    Zキー/Xキー/Ctrl+D - そのモデルを選択して終了します。
    Oキー - プロバイダーを追加します。
    Mキー - 現在のプロバイダーで有効なモデルを選択します。
    Uキー - 現在のモデルのプロバイダーを変更します。
    Eキー - 現在のモデルの設定を変更します。
""",
    "welcome": "[bold]TwTへようこそ！[/]",
    "exit": "[italic #808080]TwTを終了しています……[/]",
    "working": "[italic #808080]申し訳ありません、まだ未完了です……[/]",
    "error.no_client": "[bold red]エラー：/models と入力してプロバイダーを追加し、モデルを有効化して選択してください。[/]",
    "error.no_model": "[bold red]エラー：/models と入力してモデルを有効化し、選択してください。[/]",
    "prompt.generate_title": "【任务】\n概括当前全部对话，生成一个短语（大概不要超过7字就行，无需过于纠结字数）作为标题，便于检索与分类，不要刻意使用冒号等标点符号。直接给出。"
}
