# 智能助手项目

一个功能强大的智能体系统，包含智能计算器和多功能助手。

## 🖼️ 计算器预览

![智能计算器](https://api.microlink.io/?url=https://raw.githubusercontent.com/0419yangyunhua/calculator/master/calculator.html&screenshot=true&meta=false)

## �� 项目结构

```
zhinenti/
├── agent.py          # 智能体主程序
├── calculator.html   # 智能计算器网页
├── config.json       # 智能体配置文件
├── requirements.txt  # 依赖清单
└── README.md         # 项目说明文档
```

## 🧮 智能计算器

### 功能特性

**基础运算**
- 加、减、乘、除四则运算
- 百分比计算
- 正负切换
- 括号支持

**高级数学函数**
- 三角函数：sin, cos, tan, asin, acos
- 双曲函数：sinh, cosh, tanh
- 对数函数：log（常用对数）, ln（自然对数）
- 幂函数：x², x³, x^y
- 开方函数：√（平方根）, ∛（立方根）
- 其他函数：|x|（绝对值）, x!（阶乘）

**数学常数**
- π（圆周率）
- e（自然常数）

**交互方式**
- 点击按钮输入
- 支持键盘输入

**历史记录**
- 自动保存计算历史
- 支持清空历史

### 使用方法

直接用浏览器打开 `calculator.html` 即可使用。

## 🤖 智能体

### 功能模块

| 工具 | 说明 | 使用方式 |
|------|------|----------|
| `web_search` | 互联网搜索 | `<web_search>[query=关键词]` |
| `get_weather` | 获取天气 | `<get_weather>[city=城市名]` |
| `execute_command` | 执行命令 | `<execute_command>[command=命令]` |
| `read_file` | 读取文件 | `<read_file>[file_path=路径]` |
| `write_file` | 写入文件 | `<write_file>[file_path=路径][content=内容]` |

### 配置说明

编辑 `config.json` 文件配置智能体：

```json
{
    "name": "智能助手",
    "description": "一个强大的智能体",
    "api_key": "your_openai_api_key",
    "model": "gpt-4o-mini",
    "max_tokens": 4096
}
```

### 运行方式

```bash
# 安装依赖
pip install -r requirements.txt

# 运行智能体
python agent.py
```

## 🚀 快速开始

```bash
# 克隆或下载项目
cd zhinenti

# 安装依赖（可选，仅智能体需要）
pip install -r requirements.txt

# 运行智能体
python agent.py

# 或打开计算器
start calculator.html
```

## 📝 示例

### 计算器使用示例

```
输入: 30 → 点击 sin → 结果: 0.5
输入: 16 → 点击 √ → 结果: 4
输入: 2 → 点击 x³ → 结果: 8
```

### 智能体使用示例

```
您：<get_weather>[city=北京]
助手：Beijing: 🌤️  Sunny 26°C

您：<execute_command>[command=dir]
助手：列出当前目录文件...
```

## 🛠️ 技术栈

- **前端**: HTML5, CSS3, JavaScript (ES6+)
- **后端**: Python 3.x
- **搜索**: DuckDuckGo Search API
- **天气**: wttr.in API

## 📄 许可证

MIT License

---

欢迎使用智能助手项目！如有问题或建议，欢迎反馈。