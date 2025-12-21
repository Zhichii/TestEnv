"""
Model selection UI component
"""

import getch
from rich.console import Console
from rich.text import Text


class ModelSelector:
    """Handles the model selection UI"""
    
    def __init__(self, console: Console, config: dict):
        self.console = console
        self.config = config
    
    def select_model(self, current_provider: int = None, current_model: int = None) -> tuple:
        """
        Interactive model selection UI
        
        Args:
            current_provider: Current selected provider index
            current_model: Current selected model index
            
        Returns:
            Tuple of (selected_provider_index, selected_model_index) or (None, None) if cancelled
        """
        # Calculate initial selection index
        models_count = 0
        selected = 0
        selected_provider = None
        selected_model = None
        
        for provider_idx in range(len(self.config["providers"])):
            # Set default selections if current ones exist
            if provider_idx == current_provider:
                selected_provider = provider_idx
                selected = models_count
                selected_model = None  # Will be updated if we find a matching model
            
            # Count provider itself (in case it has no models)
            if self.config["providers"][provider_idx]["models"] == []:
                models_count += 1
            
            # Count models within this provider
            for model_idx in range(len(self.config["providers"][provider_idx]["models"])):
                if provider_idx == current_provider and model_idx == current_model:
                    selected = models_count
                    selected_model = model_idx
                models_count += 1
        
        while True:
            lines = []
            i = 0
            
            for provider_idx in range(len(self.config["providers"])):
                lines.append(self.config["providers"][provider_idx]["name"].upper())
                
                # Handle providers with no models
                if self.config["providers"][provider_idx]["models"] == []:
                    prefix = "   "
                    if i == selected:
                        prefix = " * "
                        selected_provider = provider_idx
                        selected_model = None
                    i += 1
                    lines.append(prefix + "(Empty)")
                
                # Handle models within the provider
                for model_idx in range(len(self.config["providers"][provider_idx]["models"])):
                    prefix = "   "
                    if i == selected:
                        prefix = " * "
                        selected_provider = provider_idx
                        selected_model = model_idx
                    i += 1
                    lines.append(prefix + self.config["providers"][provider_idx]["models"][model_idx]["name"])
            
            # Display the menu
            if lines:
                cache = "\n".join(lines)
            else:
                cache = "(EMPTY)"
            
            print("\033c", end=cache + "\n" + self._get_help_text())
            print()
            
            # Get user input
            k = getch.getkey()
            
            # Confirm selection (Z, X, Ctrl+D, Space, Enter)
            if k in ['z', 'x', 'Z', 'X', '\x04', ' ', '\r']:
                return selected_provider, selected_model
            
            # Exit selection (Ctrl+C)
            if k == '\x03':
                return None, None
            
            # Move up (W, Up arrow)
            if k in ['w', 'W', 'UP']:
                if selected > 0:
                    selected -= 1
            
            # Move down (S, Down arrow)
            if k in ['s', 'S', 'DOWN']:
                if selected + 1 < models_count:
                    selected += 1
            
            # Add new provider (O)
            if k in ['o', 'O']:
                try:
                    self.console.print("请输入提供商名称（直接按下回车则取消）：")
                    name = input().strip()
                    if not name:
                        continue
                    self.console.print("请输入提供商API地址（直接按下回车则取消；需符合[bold red]https://[/]api.openai.com/v1[bold red]/[/]格式）：")
                    url = input().strip()
                    if not url:
                        continue
                    self.console.print("请输入密钥（直接按下回车则取消）：")
                    key = input().strip()
                    if not key:
                        continue
                except KeyboardInterrupt:
                    continue
                
                self.config["providers"].append({
                    "name": name,
                    "url": url,
                    "key": key,
                    "models": []
                })
                models_count += 1
                if selected_provider is None:
                    selected_provider = 0
                if self.config["default_model"][0] is None:
                    self.config["default_model"][0] = 0
            
            # List available models (L)
            if k in ['l', 'L']:
                if selected_provider is None:
                    self.console.print("[bold red]错误：请选择一个提供商。[/]")
                    input()
                    continue
                
                import openai
                openai.base_url = self.config["providers"][selected_provider]["url"]
                openai.api_key = self.config["providers"][selected_provider]["key"]
                
                # Special handling for DeepSeek
                if openai.base_url.startswith(("https://api.deepseek.com/", "http://api.deepseek.com/")):
                    openai.base_url = "https://api.deepseek.com/"
                
                self.console.print("[italic #808080]加载中……[/]")
                
                try:
                    models = openai.models.list()
                    print("\n".join([i.id for i in models]))
                except Exception as e:
                    self.console.print("[bold red]错误：未成功获取模型，请检查网络连接或地址是否符合[bold blue]https://[/]api.openai.com/v1[bold blue]/[/]格式）[/]")
                    self.console.print(Text(str(e), style="bold red"))
                
                self.console.print("[italic #808080]按任意键以继续……[/]")
                getch.getkey()
            
            # Add new model (M)
            if k in ['m', 'M']:
                if selected_provider is None:
                    self.console.print("[bold red]错误：请选择一个提供商。[/]")
                    input()
                    continue
                
                try:
                    self.console.print("请输入模型ID（直接按下回车则取消）：")
                    model_id = input().strip()
                    if not model_id:
                        continue
                    self.console.print("请输入模型名字（直接按下回车则取消）：")
                    name = input().strip()
                    if not name:
                        continue
                except KeyboardInterrupt:
                    continue
                
                if selected_model is None:
                    selected_model = 0
                if self.config["default_model"][1] is None:
                    self.config["default_model"][1] = 0
                    if self.config["providers"][selected_provider]["models"] != []:
                        models_count += 1
                
                self.config["providers"][selected_provider]["models"].append({
                    "name": name,
                    "id": model_id
                })
        
        # Clear screen when exiting
        print("\033c", end="")
    
    def _get_help_text(self) -> str:
        """Get help text for model selection"""
        return """
用法：
    W键/上方向键 - 向上选择一个模型。
    S键/下方向键 - 向下选择一个模型。
    Z键/X键/Ctrl+D - 选择该模型并退出
    O键 - 添加一个提供商。
    L键 - 列出当前提供商的可用模型（需要网络）。
    M键 - 在当前提供商下添加一个模型。
    U键 - 修改当前模型所属的提供商。
    E键 - 修改当前模型的配置。
"""