"""
多智能体金融分析系统 - 使用 LangChain 1.0 create_agent
基于官方文档最新 API，将子智能体作为工具实现多智能体协作
"""
import asyncio
import os
from typing import Dict, List

import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI


# ============ 模型配置 ============

def get_model():
    """获取模型"""
    return ChatOpenAI(
        model="Qwen/Qwen3-235B-A22B-Thinking-2507",
        base_url="https://api.siliconflow.cn/v1",
        api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc",
        temperature=0,
    )


# ============ 基础工具 ============

@tool
def query_bond_data(bond_type: str, duration: str, time_range: str = "2年") -> str:
    """查询债券收益率数据

    Args:
        bond_type: 债券类型，如"国债"、"国开债"
        duration: 期限，如"5Y"、"10Y"
        time_range: 时间范围，如"2年"、"1个月"
    """
    print(f"  [数据工具] 查询 {bond_type} {duration} 数据（{time_range}）")

    from datetime import datetime, timedelta
    import random

    end_date = datetime.now()
    if "2年" in time_range or "两年" in time_range:
        start_date = end_date - timedelta(days=730)
    elif "1个月" in time_range or "一个月" in time_range:
        start_date = end_date - timedelta(days=30)
    else:
        start_date = end_date - timedelta(days=365)

    random.seed(hash(f"{bond_type}{duration}"))
    base_rate = 2.3 if "国债" in bond_type else 2.8
    data = [base_rate + random.uniform(-0.1, 0.1) for _ in range(30)]
    avg = sum(data) / len(data)

    return (
        f"{bond_type}{duration} 数据:\n"
        f"时间范围: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}\n"
        f"平均收益率: {avg:.4f}%\n"
        f"数据点数: {len(data)}\n"
        f"收益率序列: {[round(d, 4) for d in data[:5]]}... (显示前5个)"
    )


@tool
def calculate_spread(rate1: float, rate2: float) -> str:
    """计算利差

    Args:
        rate1: 第一个收益率(%)
        rate2: 第二一个收益率(%)
    """
    print(f"  [分析工具] 计算利差: {rate2:.2f}% - {rate1:.2f}%")
    spread = rate2 - rate1
    return f"利差: {spread:.4f}% ({spread*100:.2f} bp)"


@tool
def calculate_quantiles(values: List[float]) -> str:
    """计算分位数

    Args:
        values: 数值列表
    """
    print(f"  [分析工具] 计算分位数（{len(values)}个数据点）")
    import numpy as np
    q25, q50, q75 = np.percentile(values, [25, 50, 75])
    return f"25分位: {q25:.4f}%, 中位数: {q50:.4f}%, 75分位: {q75:.4f}%"


@tool
def execute_analysis_code(code: str) -> str:
    """执行Python代码进行复杂计算

    Args:
        code: Python代码
    """
    print(f"  [代码工具] 执行代码（{len(code)}字符）")
    import sys
    from io import StringIO
    import numpy as np

    old_stdout = sys.stdout
    sys.stdout = StringIO()
    try:
        exec(code, {"__name__": "__main__", "np": np})
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        return f"执行成功:\n{output}"
    except Exception as e:
        sys.stdout = old_stdout
        return f"执行失败: {str(e)}"


# ============ 创建子智能体 ============

def create_data_query_agent():
    """创建数据查询子智能体"""
    return create_agent(
        get_model(),
        tools=[query_bond_data],
        system_prompt=(
            "你是数据查询专家。只负责查询债券收益率数据。\n"
            "根据用户需求使用 query_bond_data 工具查询数据，将结果清晰返回。\n"
            "查询时需要明确债券类型和期限，如果用户没指定则使用合理默认值。\n"
            "只查数据，不做深入分析。用中文回答。"
        ),
        name="data_query_agent",
    )


def create_data_analysis_agent():
    """创建数据分析子智能体"""
    return create_agent(
        get_model(),
        tools=[calculate_spread, calculate_quantiles, execute_analysis_code],
        system_prompt=(
            "你是数据分析专家。负责计算和分析金融数据。\n"
            "可以使用 calculate_spread 计算利差，calculate_quantiles 计算分位数，execute_analysis_code 执行Python代码。\n"
            "利差要说明单位（% 或 bp），分位数包括25%、50%、75%。\n"
            "用中文回答。"
        ),
        name="data_analysis_agent",
    )


# ============ 将子智能体包装为工具 ============

@tool
async def data_query_tool(query: str) -> str:
    """数据查询Agent - 负责查询债券、利率等金融数据。
    当用户需要查询金融数据时调用此工具，它会自动完成数据查询工作。

    Args:
        query: 数据查询需求描述，如"查询5Y国债和国开债过去两年的收益率数据"
    """
    print("[数据Agent] 启动数据查询子智能体...")
    agent = create_data_query_agent()
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": query}]}
    )
    # 提取最终回复
    final_msg = result["messages"][-1]
    return final_msg.content


@tool
async def data_analysis_tool(query: str) -> str:
    """数据分析Agent - 负责计算利差、分位数等金融分析。
    当用户需要进行数据计算和分析时调用此工具，它会自动完成分析计算工作。

    Args:
        query: 分析需求描述，如"计算5Y国债和国开债的利差及分位数"
    """
    print("[分析Agent] 启动数据分析子智能体...")
    agent = create_data_analysis_agent()
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": query}]}
    )
    final_msg = result["messages"][-1]
    return final_msg.content


# ============ 创建主智能体（协调器） ============

def create_financial_orchestrator():
    """创建金融分析主智能体 - 自动协调子智能体"""

    return create_agent(
        get_model(),
        tools=[data_query_tool, data_analysis_tool],
        system_prompt=(
            "你是一个专业的金融数据分析协调员。\n\n"
            "你可以调度以下子智能体：\n"
            "1. data_query_tool - 数据查询Agent：负责查询债券收益率等金融数据\n"
            "2. data_analysis_tool - 数据分析Agent：负责计算利差、分位数等分析\n\n"
            "工作原则：\n"
            "- 根据用户问题判断需要调用哪些子智能体\n"
            "- 简单查询只需调用 data_query_tool\n"
            "- 需要计算分析则先查询数据，再调用 data_analysis_tool\n"
            "- 不一定每次都要调用所有子智能体\n"
            "- 将子智能体返回的结果整合，生成专业、清晰的中文分析报告\n\n"
            "报告要求：\n"
            "- 包含数据来源和时间范围\n"
            "- 列出关键指标\n"
            "- 给出分析结论\n"
            "- 格式清晰，适合金融专业人士阅读"
        ),
        name="financial_orchestrator",
    )


# ============ 主函数 ============

async def main():
    """主函数"""

    print("=" * 70)
    print("金融数据分析系统 - LangChain 1.0 create_agent 多智能体版")
    print("=" * 70)

    # 创建主智能体
    print("\n初始化智能体...")
    orchestrator = create_financial_orchestrator()
    print("[OK] 智能体创建成功")

    # 示例问题
    examples = [
        ("1", "过去两年，5Y国债和国开利差以及分位数", "数据+分析"),
        ("2", "查询最近一个月10年期国债收益率数据", "仅查询"),
        ("3", "分析5Y国债和国开债的利差趋势并计算统计指标", "查询+分析+代码"),
        ("4", "自定义问题", ""),
    ]

    print("\n请选择示例问题：")
    for idx, (num, desc, tag) in enumerate(examples):
        tag_str = f"  [{tag}]" if tag else ""
        print(f"  {num}. {desc}{tag_str}")

    choice = input("\n输入编号（默认1）: ").strip() or "1"

    query_map = {e[0]: e[1] for e in examples}
    if choice == "4":
        query = input("请输入您的问题: ").strip()
    else:
        query = query_map.get(choice, query_map["1"])

    print(f"\n{'=' * 70}")
    print(f"问题: {query}")
    print("=" * 70)

    # 执行分析
    print("\n开始分析...\n")

    try:
        async for step in orchestrator.astream(
            {"messages": [{"role": "user", "content": query}]},
            stream_mode="values",
        ):
            if step["messages"]:
                step["messages"][-1].pretty_print()

    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 70)
    print("分析完成!")
    print("=" * 70)


# ============ API 接口 ============

async def analyze_financial_data(query: str) -> str:
    """
    金融分析 API 接口

    Args:
        query: 用户问题

    Returns:
        分析结果文本
    """
    orchestrator = create_financial_orchestrator()
    result = await orchestrator.ainvoke(
        {"messages": [{"role": "user", "content": query}]}
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    asyncio.run(main())
