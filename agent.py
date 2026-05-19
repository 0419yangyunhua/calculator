#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
智能助手 - 一个功能强大的AI智能体系统

功能特性：
- 自然语言对话
- 互联网搜索
- 天气查询
- 文件操作
- 命令执行
- 计算器功能
- 多轮对话记忆
"""

import json
import requests
import subprocess
import os
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Union


class ToolRegistry:
    """工具注册中心"""
    
    def __init__(self):
        self.tools = {}
    
    def register(self, name: str, description: str, parameters: Dict):
        """注册工具"""
        self.tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters
        }
    
    def get_tool(self, name: str) -> Optional[Dict]:
        """获取工具信息"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict]:
        """获取所有工具列表"""
        return list(self.tools.values())
    
    def get_tool_descriptions(self) -> str:
        """获取工具描述字符串"""
        descriptions = []
        for tool in self.tools.values():
            params = ", ".join([f"{k}: {v['description']}" for k, v in tool['parameters'].items()])
            descriptions.append(f"- {tool['name']}: {tool['description']} (参数: {params})")
        return "\n".join(descriptions)


class Agent:
    """智能体主类"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.conversation_history = []
        self.tool_registry = ToolRegistry()
        self._register_tools()
        self.session_id = self._generate_session_id()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "name": "智能助手",
            "description": "一个强大的AI智能体",
            "api_key": "",
            "model": "gpt-4o-mini",
            "max_tokens": 4096,
            "temperature": 0.7,
            "memory_limit": 50
        }
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    return {**default_config, **user_config}
            except Exception:
                return default_config
        return default_config
    
    def _generate_session_id(self) -> str:
        """生成会话ID"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def _register_tools(self):
        """注册所有工具"""
        self.tool_registry.register(
            "web_search",
            "在互联网上搜索信息",
            {"query": {"type": "string", "description": "搜索关键词", "required": True}}
        )
        
        self.tool_registry.register(
            "get_weather",
            "获取指定城市的天气信息",
            {"city": {"type": "string", "description": "城市名称", "required": True}}
        )
        
        self.tool_registry.register(
            "execute_command",
            "在命令行中执行命令",
            {"command": {"type": "string", "description": "要执行的命令", "required": True}}
        )
        
        self.tool_registry.register(
            "read_file",
            "读取文件内容",
            {"file_path": {"type": "string", "description": "文件路径", "required": True}}
        )
        
        self.tool_registry.register(
            "write_file",
            "写入内容到文件",
            {
                "file_path": {"type": "string", "description": "文件路径", "required": True},
                "content": {"type": "string", "description": "要写入的内容", "required": True},
                "append": {"type": "boolean", "description": "是否追加模式", "default": False}
            }
        )
        
        self.tool_registry.register(
            "calculate",
            "进行数学计算",
            {"expression": {"type": "string", "description": "数学表达式", "required": True}}
        )
        
        self.tool_registry.register(
            "list_files",
            "列出目录中的文件",
            {"path": {"type": "string", "description": "目录路径", "default": "."}}
        )
    
    def _call_web_search(self, query: str) -> str:
        """执行网页搜索"""
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = [r for r in ddgs.text(query, max_results=5)]
                if results:
                    formatted = "\n\n".join([
                        f"【{i+1}】{result['title']}\n{result['body']}\n来源: {result.get('href', '')}"
                        for i, result in enumerate(results)
                    ])
                    return f"搜索结果:\n{formatted}"
                return "未找到相关结果"
        except ImportError:
            return "请安装 duckduckgo-search: pip install duckduckgo-search"
        except Exception as e:
            return f"搜索失败: {str(e)}"
    
    def _call_get_weather(self, city: str) -> str:
        """获取天气信息"""
        try:
            api_url = f"http://wttr.in/{city}?format=4"
            response = requests.get(api_url, timeout=10)
            if response.status_code == 200:
                return response.text.strip()
            return f"无法获取 {city} 的天气信息"
        except Exception as e:
            return f"获取天气失败: {str(e)}"
    
    def _call_execute_command(self, command: str) -> str:
        """执行命令"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=30
            )
            if result.returncode == 0:
                return result.stdout.strip()
            return f"命令执行失败 (代码: {result.returncode}):\n{result.stderr.strip()}"
        except subprocess.TimeoutExpired:
            return "命令执行超时"
        except Exception as e:
            return f"执行命令时出错: {str(e)}"
    
    def _call_read_file(self, file_path: str) -> str:
        """读取文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if len(content) > 2000:
                    return f"文件内容（前2000字符）:\n{content[:2000]}...\n[内容已截断]"
                return f"文件内容:\n{content}"
        except FileNotFoundError:
            return f"文件不存在: {file_path}"
        except Exception as e:
            return f"读取文件失败: {str(e)}"
    
    def _call_write_file(self, file_path: str, content: str, append: bool = False) -> str:
        """写入文件"""
        try:
            mode = 'a' if append else 'w'
            with open(file_path, mode, encoding='utf-8') as f:
                f.write(content)
            return f"文件{'追加' if append else '写入'}成功: {file_path}"
        except Exception as e:
            return f"写入文件失败: {str(e)}"
    
    def _call_calculate(self, expression: str) -> str:
        """执行数学计算"""
        try:
            expression = expression.replace('×', '*').replace('÷', '/')
            result = eval(expression, {"__builtins__": None}, {
                "abs": abs, "pow": pow, "round": round,
                "sin": __import__('math').sin,
                "cos": __import__('math').cos,
                "tan": __import__('math').tan,
                "sqrt": __import__('math').sqrt,
                "log": __import__('math').log,
                "pi": __import__('math').pi,
                "e": __import__('math').e
            })
            return f"计算结果: {expression} = {result}"
        except Exception as e:
            return f"计算错误: {str(e)}"
    
    def _call_list_files(self, path: str = ".") -> str:
        """列出目录文件"""
        try:
            files = os.listdir(path)
            files.sort()
            formatted = "\n".join([f"📄 {f}" for f in files])
            return f"目录 {path} 中的文件:\n{formatted}"
        except Exception as e:
            return f"列出文件失败: {str(e)}"
    
    def call_tool(self, tool_name: str, **kwargs) -> str:
        """调用工具"""
        tool_map = {
            "web_search": self._call_web_search,
            "get_weather": self._call_get_weather,
            "execute_command": self._call_execute_command,
            "read_file": self._call_read_file,
            "write_file": self._call_write_file,
            "calculate": self._call_calculate,
            "list_files": self._call_list_files
        }
        
        if tool_name in tool_map:
            return tool_map[tool_name](**kwargs)
        return f"未知工具: {tool_name}"
    
    def add_to_history(self, role: str, content: str):
        """添加对话历史"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # 限制历史记录数量
        if len(self.conversation_history) > self.config["memory_limit"]:
            self.conversation_history = self.conversation_history[-self.config["memory_limit"]:]
    
    def get_prompt(self, user_message: str) -> str:
        """生成提示词"""
        history_text = "\n".join([
            f"{item['role']}: {item['content']}"
            for item in self.conversation_history[-10:]
        ])
        
        tools_text = self.tool_registry.get_tool_descriptions()
        
        prompt = f"""
你是一个智能助手，名为{self.config['name']}。
你可以使用以下工具来完成任务：

可用工具：
{tools_text}

使用工具的格式：<tool_name>[参数=值]

例如：
<web_search>[query=人工智能最新进展]
<get_weather>[city=北京]
<calculate>[expression=2+3*4]
<write_file>[file_path=output.txt][content=Hello World]

对话历史：
{history_text}

用户问题：{user_message}

请决定是否需要调用工具。如果需要，严格按照格式输出工具调用；如果不需要，直接回答用户问题。
"""
        return prompt.strip()
    
    def parse_tool_call(self, response: str) -> Optional[Dict[str, Any]]:
        """解析工具调用"""
        match = re.search(r'<(\w+)>\[(.*?)\]', response)
        if match:
            tool_name = match.group(1)
            params_str = match.group(2)
            params = {}
            
            for param in params_str.split(']['):
                if '=' in param:
                    key, value = param.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # 尝试转换类型
                    if value.lower() == 'true':
                        params[key] = True
                    elif value.lower() == 'false':
                        params[key] = False
                    elif value.isdigit():
                        params[key] = int(value)
                    elif '.' in value and value.replace('.', '').isdigit():
                        params[key] = float(value)
                    else:
                        params[key] = value
            
            return {"tool_name": tool_name, "params": params}
        return None
    
    def generate_response(self, user_message: str) -> str:
        """生成响应"""
        if self.config.get('api_key'):
            return self._call_external_api(user_message)
        else:
            return self._simple_response(user_message)
    
    def _call_external_api(self, user_message: str) -> str:
        """调用外部API"""
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config['api_key']}"
            }
            
            messages = [
                {"role": "system", "content": f"你是{self.config['name']}，一个友好的AI助手。"},
                *[{"role": item['role'], "content": item['content']} 
                  for item in self.conversation_history[-10:]]
            ]
            
            data = {
                "model": self.config['model'],
                "messages": messages,
                "max_tokens": self.config['max_tokens'],
                "temperature": self.config['temperature']
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            return f"API调用失败 (状态码: {response.status_code})"
        except Exception as e:
            return f"调用API时出错: {str(e)}"
    
    def _simple_response(self, user_message: str) -> str:
        """简单响应"""
        user_lower = user_message.lower()
        
        greetings = ["你好", "您好", "hi", "hello", "哈喽", "嗨"]
        if any(g in user_lower for g in greetings):
            return f"你好！我是{self.config['name']}，很高兴为您服务！\n输入'帮助'查看可用功能。"
        
        help_requests = ["帮助", "功能", "能做什么", "what can you do", "菜单"]
        if any(h in user_lower for h in help_requests):
            tools = self.tool_registry.list_tools()
            tools_desc = "\n".join([
                f"  • <{tool['name']}>: {tool['description']}"
                for tool in tools
            ])
            return f"""我可以执行以下任务：

{tools_desc}

使用方法：<工具名>[参数=值]
例如：
  <get_weather>[city=上海]
  <web_search>[query=人工智能]
  <calculate>[expression=2+3*4]
  <list_files>[path=.]"""
        
        if any(c in user_lower for c in ["计算", "计算器", "math", "calculate"]):
            return "请使用<calculate>[expression=数学表达式]格式进行计算，例如：<calculate>[expression=2+3*4]"
        
        return f"收到您的消息：{user_message}\n\n提示：输入'帮助'查看可用功能，或使用<工具名>[参数=值]格式调用工具。"
    
    def run(self, user_message: str) -> str:
        """运行智能体"""
        self.add_to_history("用户", user_message)
        
        # 检查是否是直接工具调用
        tool_call = self.parse_tool_call(user_message)
        
        if tool_call:
            tool_name = tool_call["tool_name"]
            params = tool_call["params"]
            
            # 验证参数
            tool_info = self.tool_registry.get_tool(tool_name)
            if tool_info:
                for param_name, param_info in tool_info['parameters'].items():
                    if param_info.get('required') and param_name not in params:
                        return f"缺少必需参数: {param_name}"
            
            result = self.call_tool(tool_name, **params)
            self.add_to_history("工具", f"{tool_name}: {result}")
            return result
        
        # 否则生成响应
        return self.generate_response(user_message)
    
    def start_conversation(self):
        """启动对话"""
        print(f"🎉 欢迎使用 {self.config['name']}！")
        print("📖 输入'帮助'查看可用功能")
        print("🚪 输入'退出'或'quit'结束对话")
        print("=" * 50)
        
        while True:
            try:
                user_input = input("\n您: ")
                if user_input.lower() in ['退出', 'quit', 'exit', 'bye']:
                    print("👋 再见！")
                    break
                
                if not user_input.strip():
                    continue
                
                response = self.run(user_input)
                print(f"🤖 {self.config['name']}: {response}")
                
            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except Exception as e:
                print(f"❌ 发生错误: {str(e)}")


if __name__ == "__main__":
    agent = Agent()
    agent.start_conversation()
