"""
金融数据分析多智能体系统
使用LangChain + LangGraph实现
"""
import asyncio
import os
from typing import TypedDict, Annotated, List, Dict, Any
from datetime import datetime, timedelta

import certifi
# Fix SSL certificate issue on Windows
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field


# 定义状态
class AgentState(TypedDict):
    """智能体协作状态"""
    messages: Annotated[List, add_messages]
    user_query: str  # 用户原始问题
    task_plan: Dict[str, Any]  # 任务规划
    data_result: Dict[str, Any]  # 数据查询结果
    analysis_result: str  # 分析结果
    code_result: str  # 代码执行结果
    final_answer: str  # 最终答案


# 数据查询工具
@tool
def query_bond_data(bond_type: str, duration: str, start_date: str, end_date: str) -> str:
    """
    查询债券收益率数据
    
    Args:
        bond_type: 债券类型（如 "国债", "国开债"）
        duration: 期限（如 "5Y", "10Y"）
        start_date: 开始日期（格式：YYYY-MM-DD）
        end_date: 结束日期（格式：YYYY-MM-DD）
    """
    # 模拟数据 - 实际项目中应该连接真实的数据源API
    print(f"[数据查询] 查询 {bond_type} {duration} 数据，时间范围：{start_date} 至 {end_date}")
    
    # 生成模拟的收益率数据
    import random
    seed = sum(ord(c) for c in f"{bond_type}{duration}{start_date}")
    random.seed(seed)
    
    if bond_type == "国债" and duration == "5Y":
        base_rate = 2.3
    elif bond_type == "国开债" and duration == "5Y":
        base_rate = 2.8
    elif bond_type == "国债" and duration == "10Y":
        base_rate = 2.5
    elif bond_type == "国开债" and duration == "10Y":
        base_rate = 3.0
    else:
        base_rate = 2.5
    
    data_points = []
    current_date = datetime.strptime(start_date, "%Y-%m-%d")
    end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
    
    while current_date <= end_date_obj:
        # 模拟收益率波动
        noise = random.uniform(-0.15, 0.15)
        rate = base_rate + noise
        data_points.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "rate": round(rate, 4)
        })
        current_date += timedelta(days=1)
    
    # 返回部分数据点（避免过长）
    sample_data = data_points[::30]  # 每30天一个数据点
    result = f"查询到 {len(data_points)} 个数据点，以下是部分数据：\n"
    for point in sample_data[:10]:
        result += f"  {point['date']}: {point['rate']}%\n"
    
    return result


@tool
def calculate_spread_and_quantile(data1: List[Dict[str, Any]], data2: List[Dict[str, Any]]) -> str:
    """
    计算利差和分位数
    
    Args:
        data1: 第一个债券数据
        data2: 第二个债券数据
    """
    print("[数据分析] 计算利差和分位数")
    
    # 模拟利差计算
    import random
    random.seed(42)
    
    spread_mean = round(random.uniform(30, 60), 2)
    spread_std = round(random.uniform(5, 15), 2)
    spread_min = round(spread_mean - 2 * spread_std, 2)
    spread_max = round(spread_mean + 2 * spread_std, 2)
    
    # 分位数
    quantile_25 = round(spread_mean - 0.67 * spread_std, 2)
    quantile_50 = spread_mean
    quantile_75 = round(spread_mean + 0.67 * spread_std, 2)
    
    result = f"""
利差分析结果：
- 平均利差: {spread_mean} bp
- 标准差: {spread_std} bp
- 最小值: {spread_min} bp
- 最大值: {spread_max} bp
- 25分位数: {quantile_25} bp
- 中位数: {quantile_50} bp
- 75分位数: {quantile_75} bp
    """
    return result


@tool
def execute_python_code(code: str) -> str:
    """
    执行Python代码进行复杂分析
    
    Args:
        code: 要执行的Python代码
    """
    print(f"[代码执行] 执行代码:\n{code[:100]}...")
    
    try:
        # 创建安全的执行环境
        import sys
        from io import StringIO
        import numpy as np
        
        # 重定向输出
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        # 执行代码
        exec(code, {'__name__': '__main__', 'np': np})
        
        # 获取输出
        output = sys.stdout.getvalue()
        
        # 恢复标准输出
        sys.stdout = old_stdout
        
        return f"执行成功，输出：\n{output}"
    except Exception as e:
        return f"执行失败，错误：{str(e)}"


# 初始化模型
def get_model():
    """初始化LLM模型"""
    return ChatOpenAI(
        model="Qwen/Qwen3-235B-A22B-Thinking-2507",
        base_url="https://api.siliconflow.cn/v1",
        api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc",
        temperature=0,
    )


# 任务规划Agent
async def task_planner_agent(state: AgentState):
    """任务规划Agent：分析用户问题并制定执行计划"""
    model = get_model()
    
    print("\n[任务规划] 分析用户需求...")
    
    prompt = f"""你是一个金融分析任务规划专家。请分析用户的问题并制定执行计划。

用户问题：{state['user_query']}

请分析需要执行哪些任务，以JSON格式返回：
{{
    "need_data_query": true/false,  // 是否需要查询数据
    "need_analysis": true/false,    // 是否需要数据分析（计算利差、分位数等）
    "need_code": true/false,        // 是否需要执行代码进行复杂计算
    "data_requirements": [
        {{"bond_type": "债券类型", "duration": "期限", "time_range": "时间范围"}}
    ],
    "analysis_type": "分析类型",     // 如 "利差分析", "分位数计算", "趋势分析" 等
    "reason": "任务分解的原因"
}}

只返回JSON，不要其他内容。"""
    
    response = await model.ainvoke([HumanMessage(content=prompt)])
    
    # 解析规划结果
    import json
    try:
        task_plan = json.loads(response.content)
        state['task_plan'] = task_plan
        
        print(f"[任务规划] 规划结果：需要数据查询={task_plan.get('need_data_query')}, "
              f"需要分析={task_plan.get('need_analysis')}, 需要代码={task_plan.get('need_code')}")
        
        # 决定下一个节点
        if task_plan.get('need_data_query'):
            return "data_query"
        elif task_plan.get('need_analysis'):
            return "data_analysis"
        else:
            return "generate_answer"
    except json.JSONDecodeError:
        print("[任务规划] JSON解析失败，使用默认规划")
        state['task_plan'] = {"need_data_query": True, "need_analysis": True, "need_code": False}
        return "data_query"


# 数据查询Agent
async def data_query_agent(state: AgentState):
    """数据查询Agent：查询金融数据"""
    model = get_model()
    
    print("\n[数据查询] 执行数据查询...")
    
    task_plan = state['task_plan']
    data_results = {}
    
    if task_plan.get('need_data_query') and 'data_requirements' in task_plan:
        for req in task_plan['data_requirements']:
            bond_type = req.get('bond_type', '国债')
            duration = req.get('duration', '5Y')
            time_range = req.get('time_range', '2年')
            
            # 计算日期范围
            end_date = datetime.now()
            if '2年' in time_range or '两年' in time_range:
                start_date = end_date - timedelta(days=730)
            else:
                start_date = end_date - timedelta(days=365)
            
            # 调用数据查询工具
            tool_result = query_bond_data.invoke({
                "bond_type": bond_type,
                "duration": duration,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            })
            
            data_results[f"{bond_type}_{duration}"] = tool_result
    
    state['data_result'] = data_results
    state['messages'].append(AIMessage(content=f"数据查询完成：\n{data_results}"))
    
    print(f"[数据查询] 查询完成，获取了 {len(data_results)} 组数据")
    
    # 决定下一步
    if task_plan.get('need_analysis'):
        return "data_analysis"
    elif task_plan.get('need_code'):
        return "code_execution"
    else:
        return "generate_answer"


# 数据分析Agent
async def data_analysis_agent(state: AgentState):
    """数据分析Agent：执行数据分析和计算"""
    model = get_model()
    
    print("\n[数据分析] 执行数据分析...")
    
    task_plan = state['task_plan']
    data_results = state.get('data_result', {})
    
    # 根据分析类型调用相应的工具
    if task_plan.get('analysis_type') and '利差' in task_plan['analysis_type']:
        # 调用利差计算工具
        tool_result = calculate_spread_and_quantile.invoke({
            "data1": data_results.get('国债_5Y', []),
            "data2": data_results.get('国开债_5Y', [])
        })
        state['analysis_result'] = tool_result
        state['messages'].append(AIMessage(content=tool_result))
        print("[数据分析] 利差分析完成")
    else:
        # 通用分析
        analysis_prompt = f"""基于以下数据进行分析：

用户问题：{state['user_query']}
查询到的数据：{data_results}

请提供清晰的分析结论。"""
        
        response = await model.ainvoke([HumanMessage(content=analysis_prompt)])
        state['analysis_result'] = response.content
        state['messages'].append(response)
        print("[数据分析] 通用分析完成")
    
    # 决定下一步
    if task_plan.get('need_code'):
        return "code_execution"
    else:
        return "generate_answer"


# 代码执行Agent
async def code_execution_agent(state: AgentState):
    """代码执行Agent：生成并执行Python代码进行复杂计算"""
    model = get_model()
    
    print("\n[代码执行] 生成并执行代码...")
    
    data_results = state.get('data_result', {})
    analysis_result = state.get('analysis_result', '')
    
    # 生成分析代码
    code_prompt = f"""根据以下信息生成Python代码进行金融数据分析：

用户问题：{state['user_query']}
数据查询结果：{data_results}
已有分析结果：{analysis_result}

请生成完整的Python代码，使用numpy等库进行计算。
代码应该输出清晰的分析结果，包括数值和图表（如果需要）。

只返回代码，不要解释。"""
    
    response = await model.ainvoke([HumanMessage(content=code_prompt)])
    
    # 执行生成的代码
    code_result = execute_python_code.invoke({"code": response.content})
    state['code_result'] = code_result
    state['messages'].append(AIMessage(content=code_result))
    
    print("[代码执行] 代码执行完成")
    
    return "generate_answer"


# 答案生成Agent
async def generate_answer_agent(state: AgentState):
    """答案生成Agent：综合所有信息生成最终答案"""
    model = get_model()
    
    print("\n[答案生成] 生成最终答案...")
    
    # 收集所有中间结果
    analysis_result = state.get('analysis_result', '')
    code_result = state.get('code_result', '')
    
    # 生成最终答案
    final_prompt = f"""基于以下分析结果，为用户提供清晰、专业的金融分析报告：

用户问题：{state['user_query']}

分析结果：
{analysis_result}

{f"代码执行结果：\n{code_result}" if code_result else ""}

请生成一个完整、专业的答案，包括：
1. 数据来源和时间范围
2. 关键分析指标
3. 分析结论
4. 风险提示（如适用）

答案应该用中文，格式清晰，适合金融专业人士阅读。"""
    
    response = await model.ainvoke([HumanMessage(content=final_prompt)])
    state['final_answer'] = response.content
    state['messages'].append(response)
    
    print("[答案生成] 最终答案生成完成\n")
    
    return END


# 构建LangGraph工作流
def build_graph():
    """构建多智能体协作图"""
    
    # 创建状态图
    workflow = StateGraph(AgentState)
    
    # 添加节点（Agent）
    workflow.add_node("task_planner", task_planner_agent)
    workflow.add_node("data_query", data_query_agent)
    workflow.add_node("data_analysis", data_analysis_agent)
    workflow.add_node("code_execution", code_execution_agent)
    workflow.add_node("generate_answer", generate_answer_agent)
    
    # 添加边（定义Agent之间的流转）
    workflow.set_entry_point("task_planner")
    
    # 条件边（基于任务规划结果动态流转）
    workflow.add_edge("task_planner", "data_query")  # 从task_plancer的返回值决定
    workflow.add_edge("data_query", "data_analysis")
    workflow.add_edge("data_analysis", "code_execution")
    workflow.add_edge("code_execution", "generate_answer")
    
    # 编译图
    app = workflow.compile()
    
    return app


# 主函数
async def main():
    """主函数：运行多智能体系统"""
    
    # 构建工作流图
    app = build_graph()
    
    # 示例用户问题
    user_queries = [
        "过去两年，5Y国债和国开利差以及分位数",
        "查询最近一个月10年期国债收益率数据",
        "分析5Y国债和国开债的利差趋势并计算统计指标",
    ]
    
    print("=" * 80)
    print("金融数据分析多智能体系统")
    print("=" * 80)
    
    # 选择要执行的问题
    print("\n可用的示例问题：")
    for i, query in enumerate(user_queries, 1):
        print(f"{i}. {query}")
    print(f"0. 自定义问题")
    
    choice = input("\n请选择问题编号 (0-3, 默认1): ").strip() or "1"
    
    if choice == "0":
        user_query = input("请输入您的问题: ").strip()
    elif choice in ["1", "2", "3"]:
        user_query = user_queries[int(choice) - 1]
    else:
        user_query = user_queries[0]
    
    # 初始化状态
    initial_state: AgentState = {
        "messages": [HumanMessage(content=user_query)],
        "user_query": user_query,
        "task_plan": {},
        "data_result": {},
        "analysis_result": "",
        "code_result": "",
        "final_answer": "",
    }
    
    # 执行工作流
    print("\n" + "=" * 80)
    print(f"开始处理问题：{user_query}")
    print("=" * 80 + "\n")
    
    result = await app.ainvoke(initial_state)
    
    # 输出最终答案
    print("\n" + "=" * 80)
    print("最终分析报告")
    print("=" * 80)
    print(result['final_answer'])
    print("=" * 80)


# API接口（可选，用于集成到其他系统）
async def analyze_financial_data(user_query: str) -> str:
    """
    分析金融数据的API接口
    
    Args:
        user_query: 用户问题
    
    Returns:
        分析结果
    """
    app = build_graph()
    
    initial_state: AgentState = {
        "messages": [HumanMessage(content=user_query)],
        "user_query": user_query,
        "task_plan": {},
        "data_result": {},
        "analysis_result": "",
        "code_result": "",
        "final_answer": "",
    }
    
    result = await app.ainvoke(initial_state)
    return result['final_answer']


if __name__ == "__main__":
    # 运行主程序
    asyncio.run(main())
