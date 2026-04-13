# 金融智能体项目总览

## 📁 项目文件说明

### 核心实现文件

| 文件 | 说明 | 复杂度 | 推荐度 |
|------|------|--------|--------|
| **easy_financial_agent.py** | ⭐ 推荐 - 单智能体+多工具 | 简单 | ⭐⭐⭐⭐⭐ |
| **multi_agent_financial.py** | 多智能体协作 | 中等 | ⭐⭐⭐⭐ |
| **financial_agent_system.py** | LangGraph状态机 | 复杂 | ⭐⭐⭐ |
| **simple_financial_agent.py** | LangGraph简化版 | 中等 | ⭐⭐⭐⭐ |

### 测试和示例文件

| 文件 | 说明 |
|------|------|
| **test_financial_agent.py** | 自动化测试脚本 |
| **langchain_demo.py** | LangChain基础示例 |
| **autogen_demo.py** | AutoGen示例（参考） |

### 文档文件

| 文件 | 说明 |
|------|------|
| **README.md** | 📖 本文件 - 项目总览 |
| **快速入门.md** | 📚 快速开始指南 |
| **版本对比.md** | 📊 三个版本详细对比 |
| **README_金融智能体.md** | 📖 完整技术文档 |

### 配置文件

| 文件 | 说明 |
|------|------|
| **requirements.txt** | 依赖列表 |

---

## 🚀 快速开始（3步）

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行推荐版本

```bash
python easy_financial_agent.py
```

### 3. 选择示例问题

```
1. 过去两年，5Y国债和国开利差以及分位数
2. 查询最近一个月10年期国债收益率数据
3. 分析5Y国债和国开债的利差趋势并计算统计指标
```

---

## 📋 版本选择建议

### 首次使用？选这个 👇

```bash
python easy_financial_agent.py
```

**理由：**
- ✅ 代码最简单
- ✅ 自动选择工具
- ✅ 满足大部分需求
- ✅ 易于理解和修改

### 需要明确分工？选这个 👇

```bash
python multi_agent_financial.py
```

**适用场景：**
- 需要多个专业智能体
- 每个智能体负责特定领域
- 需要清晰的职责划分

### 学习LangGraph？选这个 👇

```bash
python simple_financial_agent.py
```

**适用场景：**
- 学习LangGraph状态机
- 需要精细控制流程
- 高度定制化需求

---

## 💡 核心功能对比

| 功能 | Easy | Multi | LangGraph |
|------|------|-------|-----------|
| 查询债券数据 | ✅ | ✅ | ✅ |
| 计算利差 | ✅ | ✅ | ✅ |
| 计算分位数 | ✅ | ✅ | ✅ |
| 趋势分析 | ✅ | ✅ | ✅ |
| Python代码执行 | ✅ | ✅ | ✅ |
| 自动任务拆分 | ✅ | ✅ | ✅ |
| 多智能体协作 | ❌ | ✅ | ✅ |
| 状态机控制 | ❌ | ❌ | ✅ |
| 代码量 | ~300行 | ~350行 | ~600行 |

---

## 📚 学习路径

### 初学者路径

```
1. 阅读：快速入门.md
   ↓
2. 运行：python easy_financial_agent.py
   ↓
3. 理解：easy_financial_agent.py 代码
   ↓
4. 修改：添加自己的工具
   ↓
5. 实践：处理真实需求
```

### 进阶者路径

```
1. 对比：版本对比.md
   ↓
2. 学习：multi_agent_financial.py
   ↓
3. 理解：多智能体协作机制
   ↓
4. 扩展：添加新的智能体
   ↓
5. 优化：改进协作流程
```

### 高级用户路径

```
1. 学习：LangGraph官方文档
   ↓
2. 研究：financial_agent_system.py
   ↓
3. 掌握：状态机设计
   ↓
4. 定制：构建专属工作流
   ↓
5. 创新：开发新功能
```

---

## 🔧 常见问题

### Q1: 哪个版本最推荐？

**A: `easy_financial_agent.py`**

这是最简单、最实用的版本，能满足80%的需求。除非你有特殊需求，否则不用考虑其他版本。

### Q2: 如何扩展功能？

**Easy版本：**
```python
@tool
def my_custom_tool(param: str) -> str:
    """自定义工具"""
    return "结果"

# 添加到工具列表
agent = create_agent(
    model,
    tools=[..., my_custom_tool],
    ...
)
```

**Multi版本：**
```python
# 创建新的智能体
def create_my_agent():
    ...
    return AgentExecutor(...)

# 在协调器中调用
```

**LangGraph版本：**
```python
# 添加新节点
workflow.add_node("my_agent", my_agent_function)

# 添加流转规则
workflow.add_edge("my_agent", "next_agent")
```

### Q3: 如何连接真实数据？

修改工具函数，例如：

```python
@tool
def query_bond_data(bond_type: str, duration: str) -> str:
    """查询债券收益率数据"""
    # 连接真实API
    from windpy import w
    data = w.wsd("国债5Y", "close", "2022-01-01", "2024-01-01")
    return process_data(data)
```

### Q4: 性能如何优化？

- 使用异步执行（已实现）
- 缓存查询结果
- 批量处理数据
- 使用更快的模型

### Q5: 如何部署为API？

```python
from fastapi import FastAPI
from easy_financial_agent import analyze_financial_query

app = FastAPI()

@app.post("/analyze")
async def analyze(query: str):
    result = await analyze_financial_query(query)
    return {"result": result}
```

---

## 📊 示例场景

### 场景1：简单的数据查询

**问题：** "查询最近一个月10年期国债收益率数据"

**执行：**
- Easy: 自动选择 query_bond_data 工具
- 返回: 收益率数据和统计指标

### 场景2：利差分析

**问题：** "过去两年，5Y国债和国开利差以及分位数"

**执行：**
1. 查询 5Y 国债数据
2. 查询 5Y 国开债数据
3. 计算利差
4. 计算分位数
5. 生成报告

### 场景3：复杂趋势分析

**问题：** "分析5Y国债和国开债的利差趋势并计算统计指标"

**执行：**
1. 查询数据
2. 计算利差序列
3. 分析趋势
4. 计算统计指标
5. 执行Python代码生成图表（可选）

---

## 🎯 根据需求选择

| 你的需求 | 推荐版本 |
|----------|----------|
| 快速原型 | Easy |
| 学习LangChain | Easy → Multi |
| 生产环境 | Multi |
| 高度定制 | LangGraph |
| 团队协作 | Easy 或 Multi |
| 个人项目 | Easy |

---

## 📞 获取帮助

1. **查看文档：**
   - 快速入门.md - 快速开始
   - 版本对比.md - 版本对比
   - README_金融智能体.md - 详细文档

2. **运行测试：**
   ```bash
   python test_financial_agent.py
   ```

3. **查看代码注释：**
   - 每个文件都有详细注释

4. **官方资源：**
   - [LangChain文档](https://python.langchain.com/)
   - [LangGraph文档](https://langchain-ai.github.io/langgraph/)

---

## 🎓 核心概念

### LangChain Agent

```
用户输入 → LLM → 决策 → 选择工具 → 执行工具 → 返回结果
```

### 工具（Tool）

```python
@tool
def my_tool(param: str) -> str:
    """工具描述，LLM会据此选择"""
    return "结果"
```

### 多智能体协作

```
协调Agent → 任务分析 → 调用子Agent → 整合结果 → 最终答案
```

### LangGraph状态机

```
状态A → 条件判断 → 状态B → 条件判断 → 状态C → 结束
```

---

## 🔮 未来计划

- [ ] 接入真实金融数据API
- [ ] 添加数据可视化
- [ ] 支持更多金融产品
- [ ] 实现批量分析
- [ ] 添加用户认证
- [ ] Web UI界面

---

## 📝 版本历史

### v2.0 (当前)
- ✅ 添加 Easy 版本
- ✅ 添加 Multi 版本
- ✅ 优化 LangGraph 版本
- ✅ 完善文档

### v1.0
- ✅ 基础功能实现
- ✅ LangGraph 版本

---

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

## 📄 许可

MIT License

---

## 🎉 开始使用

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行推荐版本
python easy_financial_agent.py

# 3. 享受金融智能分析！
```

**祝使用愉快！** 🚀
