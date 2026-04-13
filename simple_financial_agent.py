"""
简化版金融智能体示例
演示核心功能：任务规划、动态Agent调用
"""
import asyncio
import os
from typing import TypedDict, Annotated, List, Dict, Any
from datetime import datetime, timedelta

import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages


# ============ 定义状态 ============
class AgentState(TypedDict):
    messages: Annotated[List, add_messages]
    user_query: str
    task_plan: Dict[str, Any]
    results: List[str]


# ============ 定义工具 ============
@tool
def query_bond_data(bond_type: str, duration: str) -> str:
    """查询债券收益率数据"""
    print(f"  → [数据Agent] 查询 {bond_type} {duration} 数据")
    
    # 模拟数据
    import random
    random.seed(42)
    
    if bond_type == "国债" and duration == "5Y":
        data = [2.3 + random.uniform(-0.1, 0.1) for _ in range(10)]
    elif bond_type == "国开债" and duration == "5Y":
        data = [2.8 + random.uniform(-0.1, 0.1) for _ in range(10)]
    else:
        data = [2.5 + random.uniform(-0.1, 0.1) for _ in range(10)]
    
    result = f"{bond_type}{duration} 平均收益率: {sum(data)/len(data):.4f}%"
    return result


@tool
def calculate_spread(rate1: float, rate2: float) -> str:
    """计算利差"""
    print(f"  → [分析Agent] 计算利差: {rate2:.2f}% - {rate1:.2f}%")
    spread = rate2 - rate1
    return f"利差: {spread:.4f}% ({spread*100:.2f} bp)"


@tool
def calculate_quantile(values: List[float]) -> str:
    """计算分位数"""
    print(f"  → [分析Agent] 计算 {len(values)} 个值的分位数")
    import numpy as np
    q25, q50, q75 = np.percentile(values, [25, 50, 75])
    return f"25分位: {q25:.4f}%, 50分位: {q50:.4f}%, 75分位: {q75:.4f}%"


# ============ 定义Agent ============
def get_model():
    return ChatOpenAI(
        model="Qwen/Qwen3-235B-A22B-Thinking-2507",
        base_url="https://api.siliconflow.cn/v1",
        api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc",
        temperature=0,
    )


async def task_planner(state: AgentState):
    """任务规划Agent：分析问题，决定需要哪些Agent"""
    print("\n【步骤1】任务规划Agent - 分析用户需求")
    
    query = state['user_query']
    model = get_model()
    
    prompt = f"""分析用户问题，判断需要执行哪些任务。

用户问题：{query}

以JSON格式返回，只包含以下字段：
{{
    "need_data": true/false,      // 是否需要查询数据
    "need_analysis": true/false,   // 是否需要计算分析
    "tasks": ["任务1", "任务2"]    // 具体任务列表
}}

只返回JSON，不要其他内容。"""
    
    response = await model.ainvoke([HumanMessage(content=prompt)])
    
    import json
    try:
        task_plan = json.loads(response.content)
        state['task_plan'] = task_plan
        
        print(f"  → 规划结果: 数据查询={task_plan.get('need_data')}, "
              f"分析计算={task_plan.get('need_analysis')}")
        
        # 决定下一个节点
        if task_plan.get('need_data'):
            return "data_agent"
        elif task_plan.get('need_analysis'):
            return "analysis_agent"
        else:
            return "generate_answer"
            
    except json.JSONDecodeError:
        print("  → JSON解析失败，使用默认规划")
        state['task_plan'] = {"need_data": True, "need_analysis": True}
        return "data_agent"


async def data_agent(state: AgentState):
    """数据查询Agent：获取金融数据"""
    print("\n【步骤2】数据查询Agent - 获取数据")
    
    query = state['user_query']
    results = state.get('results', [])
    
    # 根据问题类型查询不同数据
    if "国债" in query and "国开" in query:
        # 需要查询两种债券
        result1 = query_bond_data.invoke({"bond_type": "国债", "duration": "5Y"})
        result2 = query_bond_data.invoke({"bond_type": "国开债", "duration": "5Y"})
        results.extend([result1, result2])
    elif "国债" in query:
        result = query_bond_data.invoke({"bond_type": "国债", "duration": "10Y"})
        results.append(result)
    else:
        result = query_bond_data.invoke({"bond_type": "国债", "duration": "5Y"})
        results.append(result)
    
    state['results'] = results
    state['messages'].append(AIMessage(content=f"数据查询完成：\n" + "\n".join(results)))
    
    # 决定下一步
    task_plan = state['task_plan']
    if task_plan.get('need_analysis'):
        return "analysis_agent"
    else:
        return "generate_answer"


async def analysis_agent(state: AgentState):
    """数据分析Agent：执行计算"""
    print("\n【步骤3】数据分析Agent - 执行计算")
    
    results = state.get('results', [])
    query = state['user_query']
    
    if "利差" in query:
        # 计算利差
        # 从数据中提取收益率（简化处理）
        import random
        random.seed(42)
        rate1 = 2.3
        rate2 = 2.8
        
        result = calculate_spread.invoke({"rate1": rate1, "rate2": rate2})
        results.append(result)
    
    if "分位数" in query:
        # 计算分位数
        import numpy as np
        np.random.seed(42)
        values = list(np.random.normal(50, 10, 100))
        
        result = calculate_quantile.invoke({"values": values})
        results.append(result)
    
    state['results'] = results
    state['messages'].append(AIMessage(content=f"数据分析完成：\n" + "\n".join(results)))
    
    return "generate_answer"


async def generate_answer(state: AgentState):
    """答案生成Agent：生成最终答案"""
    print("\n【步骤4】答案生成Agent - 生成报告")
    
    query = state['user_query']
    results = state.get('results', [])
    
    model = get_model()
    
    prompt = f"""基于以下信息，生成专业的金融分析报告：

用户问题：{query}

分析结果：
{chr(10).join(results)}

要求：
1. 用中文，格式清晰
2. 包含关键数据和结论
3. 简洁明了，适合专业阅读"""
    
    response = await model.ainvoke([HumanMessage(content=prompt)])
    state['messages'].append(response)
    
    return END


# ============ 构建工作流图 ============
def build_graph():
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("task_planner", task_planner)
    workflow.add_node("data_agent", data_agent)
    workflow.add_node("analysis_agent", analysis_agent)
    workflow.add_node("generate_answer", generate_answer)
    
    # 设置入口
    workflow.set_entry_point("task_planner")
    
    # 添加边
    workflow.add_edge("task_planner", "data_agent")
    workflow.add_edge("data_agent", "analysis_agent")
    workflow.add_edge("analysis_agent", "generate_answer")
    workflow.add_edge("generate_answer", END)
    
    return workflow.compile()


# ============ 主函数 ============
async def main():
    print("=" * 70)
    print("简化版金融智能体系统 - LangChain + LangGraph")
    print("=" * 70)
    
    # 示例问题
    examples = [
        "1. 过去两年，5Y国债和国开利差以及分位数",
        "2. 查询最近一个月10年期国债收益率数据",
        "3. 自定义问题"
    ]
    
    print("\n请选择：")
    for ex in examples:
        print(f"  {ex}")
    
    choice = input("\n输入编号（默认1）: ").strip() or "1"
    
    if choice == "1":
        user_query = "过去两年，5Y国债和国开利差以及分位数"
    elif choice == "2":
        user_query = "查询最近一个月10年期国债收益率数据"
    else:
        user_query = input("请输入您的问题: ").strip()
    
    print(f"\n您的问题是：{user_query}")
    print("=" * 70)
    
    # 初始化状态
    initial_state: AgentState = {
        "messages": [HumanMessage(content=user_query)],
        "user_query": user_query,
        "task_plan": {},
        "results": [],
    }
    
    # 构建并执行工作流
    app = build_graph()
    result = await app.ainvoke(initial_state)
    
    # 输出最终答案
    print("\n" + "=" * 70)
    print("【最终分析报告】")
    print("=" * 70)
    print(result['messages'][-1].content)
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
