import json
import requests
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

class Agent:
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.conversation_history = []
        self.tools = self._initialize_tools()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "name": "智能助手",
            "description": "一个强大的智能体，能够执行多种任务",
            "api_key": "",
            "model": "gpt-4o-mini",
            "max_tokens": 4096
        }
    
    def _initialize_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "web_search",
                "description": "用于在互联网上搜索信息",
                "parameters": {
                    "query": {"type": "string", "description": "搜索关键词", "required": True}
                }
            },
            {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "city": {"type": "string", "description": "城市名称", "required": True}
                }
            },
            {
                "name": "execute_command",
                "description": "在命令行中执行命令",
                "parameters": {
                    "command": {"type": "string", "description": "要执行的命令", "required": True}
                }
            },
            {
                "name": "read_file",
                "description": "读取文件内容",
                "parameters": {
                    "file_path": {"type": "string", "description": "文件路径", "required": True}
                }
            },
            {
                "name": "write_file",
                "description": "写入内容到文件",
                "parameters": {
                    "file_path": {"type": "string", "description": "文件路径", "required": True},
                    "content": {"type": "string", "description": "要写入的内容", "required": True},
                    "append": {"type": "boolean", "description": "是否追加模式", "default": False}
                }
            }
        ]
    
    def web_search(self, query: str) -> str:
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = [r for r in ddgs.text(query, max_results=5)]
                if results:
                    return "\n".join([f"{i+1}. {result['title']}: {result['body']}" for i, result in enumerate(results)])
                return "未找到相关结果"
        except ImportError:
            return "请安装 duckduckgo-search 库来使用搜索功能"
        except Exception as e:
            return f"搜索失败: {str(e)}"
    
    def get_weather(self, city: str) -> str:
        try:
            api_url = f"http://wttr.in/{city}?format=3"
            response = requests.get(api_url)
            if response.status_code == 200:
                return response.text.strip()
            return f"无法获取 {city} 的天气信息"
        except Exception as e:
            return f"获取天气失败: {str(e)}"
    
    def execute_command(self, command: str) -> str:
        try:
            import subprocess
            result = subprocess.run(command, shell=True, capture_output=True, text=True, encoding='utf-8')
            if result.returncode == 0:
                return result.stdout
            return f"命令执行失败: {result.stderr}"
        except Exception as e:
            return f"执行命令时出错: {str(e)}"
    
    def read_file(self, file_path: str) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return f"文件不存在: {file_path}"
        except Exception as e:
            return f"读取文件失败: {str(e)}"
    
    def write_file(self, file_path: str, content: str, append: bool = False) -> str:
        try:
            mode = 'a' if append else 'w'
            with open(file_path, mode, encoding='utf-8') as f:
                f.write(content)
            return f"文件 {'追加' if append else '写入'}成功: {file_path}"
        except Exception as e:
            return f"写入文件失败: {str(e)}"
    
    def call_tool(self, tool_name: str, **kwargs) -> str:
        if hasattr(self, tool_name):
            return getattr(self, tool_name)(**kwargs)
        return f"未知工具: {tool_name}"
    
    def add_to_history(self, role: str, content: str):
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_prompt(self, user_message: str) -> str:
        history = "\n".join([f"{item['role']}: {item['content']}" for item in self.conversation_history])
        tools_info = json.dumps(self.tools, ensure_ascii=False, indent=2)
        
        prompt = f"""
你是一个智能助手，你可以使用以下工具：

工具列表：
{tools_info}

使用工具的格式：<tool_name>[参数=值]

例如：
<web_search>[query=人工智能最新进展]
<get_weather>[city=北京]
<execute_command>[command=dir]
<read_file>[file_path=README.md]
<write_file>[file_path=output.txt][content=Hello World][append=false]

对话历史：
{history}

用户问题：{user_message}

请决定是否需要调用工具。如果需要，输出工具调用格式；如果不需要，直接回答用户问题。
"""
        return prompt.strip()
    
    def parse_tool_call(self, response: str) -> Optional[Dict[str, Any]]:
        import re
        match = re.search(r'<(\w+)>\[(.*?)\]', response)
        if match:
            tool_name = match.group(1)
            params_str = match.group(2)
            params = {}
            for param in params_str.split(']['):
                if '=' in param:
                    key, value = param.split('=', 1)
                    params[key.strip()] = value.strip()
            return {"tool_name": tool_name, "params": params}
        return None
    
    def run(self, user_message: str) -> str:
        self.add_to_history("用户", user_message)
        
        prompt = self.get_prompt(user_message)
        
        tool_call = self.parse_tool_call(prompt)
        
        if tool_call:
            tool_name = tool_call["tool_name"]
            params = tool_call["params"]
            result = self.call_tool(tool_name, **params)
            self.add_to_history("工具", f"{tool_name}: {result}")
            return result
        else:
            return self._generate_response(user_message)
    
    def _generate_response(self, user_message: str) -> str:
        if self.config.get('api_key'):
            return self._call_external_api(user_message)
        else:
            return self._simple_response(user_message)
    
    def _call_external_api(self, user_message: str) -> str:
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config['api_key']}"
            }
            data = {
                "model": self.config['model'],
                "messages": [
                    {"role": "system", "content": "你是一个友好的助手"},
                    *[{"role": item['role'], "content": item['content']} for item in self.conversation_history]
                ],
                "max_tokens": self.config['max_tokens']
            }
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data
            )
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            return f"API调用失败: {response.status_code}"
        except Exception as e:
            return f"调用API时出错: {str(e)}"
    
    def _simple_response(self, user_message: str) -> str:
        greetings = ["你好", "您好", "hi", "hello", "哈喽"]
        if any(g in user_message.lower() for g in greetings):
            return f"你好！我是{self.config['name']}，很高兴为您服务！"
        
        help_requests = ["帮助", "功能", "能做什么", "what can you do"]
        if any(h in user_message for h in help_requests):
            tools_desc = "\n".join([f"- {tool['name']}: {tool['description']}" for tool in self.tools])
            return f"我可以执行以下任务：\n{tools_desc}\n\n例如：\n- 搜索信息：<web_search>[query=人工智能]\n- 查询天气：<get_weather>[city=上海]\n- 执行命令：<execute_command>[command=dir]\n- 读取文件：<read_file>[file_path=test.txt]\n- 写入文件：<write_file>[file_path=output.txt][content=Hello]"
        
        return f"收到您的消息：{user_message}\n\n提示：如果需要使用工具，请使用<工具名>[参数=值]格式，例如<web_search>[query=关键词]"


if __name__ == "__main__":
    agent = Agent()
    print(f"欢迎使用 {agent.config['name']}！")
    print("输入 '退出' 或 'quit' 结束对话")
    print("输入 '帮助' 查看可用功能\n")
    
    while True:
        user_input = input("您：")
        if user_input.lower() in ['退出', 'quit', 'exit']:
            print("再见！")
            break
        
        response = agent.run(user_input)
        print(f"助手：{response}\n")