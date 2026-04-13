# 金融数据分析多智能体系统

基于 LangChain + LangGraph 实现的智能金融数据分析系统，支持多智能体协作完成复杂的金融分析任务。

## 功能特点

### 1. 智能任务规划
- 自动分析用户问题
- 动态生成执行计划
- 根据问题类型决定需要调用的Agent

### 2. 多Agent协作
- **任务规划Agent**: 分析需求，拆分任务
- **数据查询Agent**: 查询债券收益率等金融数据
- **数据分析Agent**: 计算利差、分位数等指标
- **代码执行Agent**: 生成并执行Python代码进行复杂计算
- **答案生成Agent**: 综合所有信息生成专业报告

### 3. 灵活的执行流程
- 不是每次都调用所有Agent
- 根据任务需求动态选择Agent
- 支持简单查询（仅数据）和复杂分析（数据+分析+代码）

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 命令行交互

```bash
python financial_agent_system.py
```

程序会提供示例问题，您也可以输入自定义问题。

### 示例问题

1. "过去两年，5Y国债和国开利差以及分位数"
   - 需要数据查询 + 数据分析
   
2. "查询最近一个月10年期国债收益率数据"
   - 仅需要数据查询
   
3. "分析5Y国债和国开债的利差趋势并计算统计指标"
   - 需要数据查询 + 数据分析 + 代码执行

### API调用

```python
import asyncio
from financial_agent_system import analyze_financial_data

async def main():
    result = await analyze_financial_data("过去两年，5Y国债和国开利差以及分位数")
    print(result)

asyncio.run(main())
```

## 系统架构

```
用户问题
    ↓
任务规划Agent (分析需求，拆分任务)
    ↓
┌─────────────┬─────────────┬─────────────┐
│ 数据查询     │ 数据分析     │ 代码执行     │
│ (如果需要)   │ (如果需要)   │ (如果需要)   │
└─────────────┴─────────────┴─────────────┘
    ↓
答案生成Agent
    ↓
最终分析报告
```

## 可扩展性

### 添加新的数据源

在`query_bond_data`工具中集成真实的金融数据API，如：
- Wind API
- Bloomberg API
- Choice金融终端API
- 自建数据库

### 添加新的分析Agent

```python
async def custom_analysis_agent(state: AgentState):
    """自定义分析Agent"""
    # 实现你的分析逻辑
    return "generate_answer"

# 在build_graph中添加节点
workflow.add_node("custom_analysis", custom_analysis_agent)
```

### 添加新的工具

```python
@tool
def custom_tool(param: str) -> str:
    """自定义工具"""
    # 实现工具逻辑
    return "result"
```

## 当前版本说明

- 使用LangGraph 0.2.0+
- 支持异步执行
- 模拟数据（实际使用需替换为真实数据源）
- 支持动态任务规划

## 注意事项

1. 当前使用模拟数据，生产环境需要连接真实的数据源API
2. LLM API密钥已配置，建议在生产环境中使用环境变量
3. 代码执行在安全环境中运行，但仍需谨慎处理用户输入

## 未来改进

- [ ] 集成真实的金融数据API
- [ ] 添加数据可视化功能
- [ ] 支持更多金融产品（股票、期货、期权等）
- [ ] 添加历史查询记录
- [ ] 实现批量分析功能
- [ ] 添加用户认证和权限管理

## 技术栈

- **LangChain**: LLM应用框架
- **LangGraph**: 多智能体协作工作流
- **Pydantic**: 数据验证
- **OpenAI Compatible API**: 使用Qwen模型

## 联系方式

如有问题或建议，请联系开发团队。
