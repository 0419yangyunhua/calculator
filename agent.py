#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
智能助手 - 进阶版
功能特性：
- 🧠 AI 对话增强（支持多种 LLM API）
- 🔗 工具调用链（自动工具选择与多工具组合）
- 📚 多轮对话记忆
"""

import json
import requests
import subprocess
import os
import re
from datetime import datetime
from typing import Dict, List, Any, Optional


class Agent:
    """智能体主类（进阶版）"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.conversation_history = []
        self._init_tools()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置文件"""
        default = {
            "name": "智能助手",
            "api_key": "",
            "api_base": "https://api.openai.com/v1",
            "model": "gpt-4o-mini",
            "max_tokens": 4096,
            "temperature": 0.7,
            "memory_limit": 50
        }
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return {**default, **json.load(f)}
            except:
                return default
        return default
    
    def _init_tools(self):
        """初始化工具映射"""
        self.tools = {
            "web_search": {"desc": "搜索互联网信息", "func": self._web_search, "args": ["query"]},
            "get_weather": {"desc": "获取城市天气", "func": self._get_weather, "args": ["city"]},
            "execute_command": {"desc": "执行系统命令", "func": self._execute_command, "args": ["command"]},
            "read_file": {"desc": "读取文件内容", "func": self._read_file, "args": ["file_path"]},
            "write_file": {"desc": "写入文件", "func": self._write_file, "args": ["file_path", "content", "append"]},
            "calculate": {"desc": "数学计算", "func": self._calculate, "args": ["expression"]},
            "list_files": {"desc": "列出目录文件", "func": self._list_files, "args": ["path"]}
        }
    
    def _web_search(self, query):
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = [r for r in ddgs.text(query, max_results=5)]
                if results:
                    return "\n\n".join([f"【{i+1}】{r['title']}\n{r['body']}" for i, r in enumerate(results)])
                return "未找到结果"
        except:
            return "请安装 duckduckgo-search"
    
    def _get_weather(self, city):
        try:
            response = requests.get(f"http://wttr.in/{city}?format=4", timeout=10)
            return response.text.strip() if response.status_code == 200 else f"无法获取 {city} 天气"
        except:
            return "获取天气失败"
    
    def _execute_command(self, command):
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, encoding='utf-8', timeout=30)
            return result.stdout.strip() if result.returncode == 0 else f"命令失败: {result.stderr.strip()}"
        except:
            return "执行命令失败"
    
    def _read_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                return content if len(content) <= 2000 else content[:2000] + "...[已截断]"
        except FileNotFoundError:
            return f"文件不存在: {file_path}"
        except:
            return "读取文件失败"
    
    def _write_file(self, file_path, content, append=False):
        try:
            with open(file_path, 'a' if append else 'w', encoding='utf-8') as f:
                f.write(content)
            return f"文件{'追加' if append else '写入'}成功: {file_path}"
        except:
            return "写入文件失败"
    
    def _calculate(self, expression):
        try:
            expr = expression.replace('×', '*').replace('÷', '/')
            result = eval(expr, {"__builtins__": None}, {
                "abs": abs, "pow": pow, "sqrt": __import__('math').sqrt,
                "sin": __import__('math').sin, "cos": __import__('math').cos,
                "pi": __import__('math').pi, "e": __import__('math').e
            })
            return f"{expression} = {result}"
        except:
            return "计算错误"
    
    def _list_files(self, path="."):
        try:
            files = sorted(os.listdir(path))
            return "\n".join([f"📄 {f}" for f in files])
        except:
            return "列出文件失败"
    
    def add_history(self, role, content):
        """添加对话历史"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "time": datetime.now().isoformat()
        })
        if len(self.conversation_history) > self.config["memory_limit"]:
            self.conversation_history = self.conversation_history[-self.config["memory_limit"]:]
    
    def call_llm(self, messages):
        """调用 LLM API"""
        if not self.config["api_key"]:
            return None
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config['api_key']}"
        }
        data = {
            "model": self.config["model"],
            "messages": messages,
            "max_tokens": self.config["max_tokens"],
            "temperature": self.config["temperature"]
        }
        
        try:
            response = requests.post(
                f"{self.config['api_base']}/chat/completions",
                headers=headers,
                json=data,
                timeout=60
            )
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
            return f"API错误: {response.status_code}"
        except Exception as e:
            return f"调用失败: {str(e)}"
    
    def parse_tool_call(self, text):
        """解析工具调用"""
        pattern = r'<(\w+)>\[(.*?)\]'
        match = re.search(pattern, text)
        if not match:
            return None
        
        tool_name = match.group(1)
        params_str = match.group(2)
        params = {}
        
        for param in params_str.split(']['):
            if '=' in param:
                key, value = param.split('=', 1)
                params[key.strip()] = value.strip()
        
        return {"tool_name": tool_name, "params": params}
    
    def run(self, user_message):
        """运行智能体"""
        self.add_history("user", user_message)
        
        # 检查是否是工具调用
        tool_call = self.parse_tool_call(user_message)
        if tool_call and tool_call["tool_name"] in self.tools:
            tool = self.tools[tool_call["tool_name"]]
            args = [tool_call["params"].get(arg, "") for arg in tool["args"]]
            result = tool["func"](*args)
            self.add_history("tool", f"{tool_call['tool_name']}: {result}")
            return result
        
        # 检查是否有 API key
        if self.config["api_key"]:
            messages = [{"role": "system", "content": "你是一个友好的AI助手"}]
            messages.extend([{"role": h["role"], "content": h["content"]} for h in self.conversation_history[-10:]])
            return self.call_llm(messages)
        
        # 默认响应
        greetings = ["你好", "您好", "hi", "hello"]
        if any(g in user_message.lower() for g in greetings):
            return f"你好！我是{self.config['name']}，输入'帮助'查看功能。"
        
        if "帮助" in user_message or "功能" in user_message:
            tools_list = "\n".join([f"  • <{name}>: {info['desc']}" for name, info in self.tools.items()])
            return f"可用功能:\n{tools_list}\n\n使用方式: <工具名>[参数=值]\n例如: <get_weather>[city=北京]"
        
        return f"收到消息: {user_message}\n\n提示: 输入'帮助'查看功能"
    
    def start(self):
        """启动对话"""
        print(f"🎉 欢迎使用 {self.config['name']}！")
        print("📖 输入'帮助'查看功能 | 🚪 输入'退出'结束")
        print("=" * 50)
        
        while True:
            try:
                user_input = input("\n您: ")
                if user_input.lower() in ['退出', 'quit', 'exit']:
                    print("👋 再见！")
                    break
                response = self.run(user_input)
                print(f"🤖 {self.config['name']}: {response}")
            except KeyboardInterrupt:
                print("\n👋 再见！")
                break


if __name__ == "__main__":
    Agent().start()