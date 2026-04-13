"""
多智能体金融分析系统 - 使用 Deep Agents (create_deep_agent)
基于 LangChain Deep Agents 框架，内置任务规划 + 子智能体调度
"""
import asyncio
import os
from typing import List

import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from deepagents import create_deep_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from datetime import datetime


# ============ 工具定义 ============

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


# ============ 模型配置 ============

def get_model():
    """获取模型"""
    return ChatOpenAI(
        model="Qwen/Qwen3-235B-A22B-Thinking-2507",
        base_url="https://api.siliconflow.cn/v1",
        api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc",
        temperature=0,
    )


# ============ 创建 Deep Agent ============

def create_financial_deep_agent():
    """
    创建金融分析 Deep Agent

    核心特性：
    - 内置 write_todos 规划工具（自动任务分解）
    - 内置 task 子智能体调度工具
    - 子智能体有独立的上下文窗口，避免上下文污染
    """

    today = datetime.now().strftime("%Y-%m-%d")

    agent = create_deep_agent(
        model=get_model(),
        # 主智能体的自定义工具（用于直接查询数据的简单场景）
        tools=[query_bond_data],
        # 子智能体定义 - 通过 task 工具调度
        subagents=[
            {
                "name": "data_query_agent",
                "description": (
                    "数据查询Agent - 负责查询债券收益率等金融数据。"
                    "当用户需要查询一种或多种债券的数据时，调用此子智能体。"
                    "例如：查询5Y国债收益率、查询国开债数据等。"
                ),
                "system_prompt": (
                    "你是专业的金融数据查询助手。\n"
                    "使用 query_bond_data 工具查询债券收益率数据。\n"
                    "查询时需明确债券类型和期限，如果用户未指定则使用合理默认值。\n"
                    "将查询结果清晰、完整地返回，用中文回答。"
                ),
                "tools": [query_bond_data],
            },
            {
                "name": "data_analysis_agent",
                "description": (
                    "数据分析Agent - 负责计算利差、分位数等金融分析指标。"
                    "当用户需要进行数值计算和统计分析时，调用此子智能体。"
                    "例如：计算国债和国开债利差、计算分位数、趋势分析等。"
                ),
                "system_prompt": (
                    "你是专业的金融数据分析助手。\n"
                    "你可以使用以下工具：\n"
                    "- calculate_spread: 计算两个收益率之间的利差\n"
                    "- calculate_quantiles: 计算分位数（25%、50%、75%）\n"
                    "- execute_analysis_code: 执行Python代码进行复杂计算\n"
                    "\n"
                    "注意事项：\n"
                    "- 利差要说明单位（% 或 bp），1bp = 0.01%\n"
                    "- 分位数包括25分位、中位数、75分位\n"
                    "- 将分析结果清晰返回，用中文回答。"
                ),
                "tools": [calculate_spread, calculate_quantiles, execute_analysis_code],
            },
        ],
        # 主智能体系统提示
        system_prompt=(
            f"今天是{today}\n你是一个专业的金融数据分析协调员。\n\n"
            "## 你的能力\n"
            "- 可以直接使用 query_bond_data 查询简单数据\n"
            "- 可以通过 task 工具调度专业子智能体处理复杂任务\n"
            "- 内置 write_todos 工具用于任务规划和进度跟踪\n\n"
            "## 子智能体\n"
            "1. **data_query_agent** - 数据查询Agent\n"
            "   - 用于查询债券收益率等金融数据\n"
            "   - 支持同时查询多种债券\n"
            "\n"
            "2. **data_analysis_agent** - 数据分析Agent\n"
            "   - 用于计算利差、分位数等分析指标\n"
            "   - 支持执行Python代码进行复杂计算\n"
            "\n"
            "## 工作原则\n"
            "- 简单查询（只查一种数据）：直接使用 query_bond_data\n"
            "- 复杂查询（多种数据或需后续分析）：调度 data_query_agent\n"
            "- 需要计算分析：调度 data_analysis_agent\n"
            "- 不一定每次都调用所有子智能体，按需调度\n"
            "- 使用 write_todos 规划复杂任务\n"
            "- 最终整合结果，生成专业的中文金融分析报告\n\n"
            "## 报告要求\n"
            "- 包含数据来源和时间范围\n"
            "- 列出关键指标\n"
            "- 给出分析结论\n"
            "- 格式清晰，适合金融专业人士阅读"
        ),
    )

    return agent


# ============ 主函数 ============

async def main():
    """主函数"""

    print("=" * 70)
    print("金融分析系统 - Deep Agents 版 (create_deep_agent)")
    print("  内置: 任务规划(write_todos) + 子智能体调度(task)")
    print("=" * 70)

    # 创建 Deep Agent
    print("\n初始化 Deep Agent...")
    agent = create_financial_deep_agent()
    print("[OK] Deep Agent 创建成功")
    print("  - 内置工具: write_todos, task, 文件系统操作")
    print("  - 子智能体: data_query_agent, data_analysis_agent")

    # 示例问题
    examples = [
        ("1", "过去两年，5Y国债和国开利差以及分位数", "查询+分析"),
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
        async for step in agent.astream(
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
    agent = create_financial_deep_agent()
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": query}]}
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    asyncio.run(main())
