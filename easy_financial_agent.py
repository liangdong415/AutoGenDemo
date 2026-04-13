"""
简化版金融智能体 - 使用 LangChain create_agent
不需要 LangGraph，更简单直接
"""
import asyncio
import os
from typing import Dict, List, Any
from datetime import datetime, timedelta

import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI


# ============ 定义工具 ============

@tool
def query_bond_data(bond_type: str, duration: str, time_range: str = "2年") -> str:
    """
    查询债券收益率数据

    Args:
        bond_type: 债券类型，如"国债"、"国开债"
        duration: 期限，如"5Y"、"10Y"
        time_range: 时间范围，如"2年"、"1个月"
    """
    print(f"[工具] 查询 {bond_type} {duration} 数据（时间范围: {time_range}）")

    # 计算日期范围
    end_date = datetime.now()
    if "2年" in time_range or "两年" in time_range:
        start_date = end_date - timedelta(days=730)
    elif "1个月" in time_range or "一个月" in time_range:
        start_date = end_date - timedelta(days=30)
    else:
        start_date = end_date - timedelta(days=365)

    # 模拟数据
    import random
    seed = sum(ord(c) for c in f"{bond_type}{duration}")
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

    # 生成时间序列数据
    data_points = []
    current_date = start_date
    while current_date <= end_date:
        noise = random.uniform(-0.15, 0.15)
        rate = base_rate + noise
        data_points.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "rate": round(rate, 4)
        })
        current_date += timedelta(days=1)

    # 计算统计指标
    rates = [p["rate"] for p in data_points]
    avg_rate = sum(rates) / len(rates)
    min_rate = min(rates)
    max_rate = max(rates)

    result = f"""
{bond_type}{duration} 收益率数据（{time_range}）:
时间范围: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}
数据点数: {len(data_points)} 个
平均收益率: {avg_rate:.4f}%
最低收益率: {min_rate:.4f}%
最高收益率: {max_rate:.4f}%

最新收益率: {data_points[-1]['rate']:.4f}%
"""
    return result


@tool
def calculate_spread(rate1: float, rate2: float, spread_name: str = "利差") -> str:
    """
    计算两个收益率之间的利差

    Args:
        rate1: 第一个收益率（%）
        rate2: 第二个收益率（%）
        spread_name: 利差名称
    """
    print(f"[工具] 计算利差: {rate2:.2f}% - {rate1:.2f}%")

    spread = rate2 - rate1
    spread_bp = spread * 100  # 转换为基点

    result = f"""
{spread_name}:
- 利差: {spread:.4f}%
- 利差: {spread_bp:.2f} bp (基点)
"""
    return result


@tool
def calculate_statistics(values: List[float], name: str = "数据") -> str:
    """
    计算分位数等统计指标

    Args:
        values: 数值列表
        name: 数据名称
    """
    print(f"[工具] 计算 {name} 的统计指标（{len(values)} 个数据点）")

    import numpy as np

    q25, q50, q75 = np.percentile(values, [25, 50, 75])
    mean = np.mean(values)
    std = np.std(values)

    result = f"""
{name} 统计指标:
- 均值: {mean:.4f}%
- 标准差: {std:.4f}%
- 最小值: {min(values):.4f}%
- 最大值: {max(values):.4f}%
- 25分位数: {q25:.4f}%
- 中位数: {q50:.4f}%
- 75分位数: {q75:.4f}%
"""
    return result


@tool
def analyze_trend(values: List[float], name: str = "数据") -> str:
    """
    分析数据趋势

    Args:
        values: 数值列表
        name: 数据名称
    """
    print(f"[工具] 分析 {name} 的趋势")

    import numpy as np

    # 计算变化趋势
    changes = np.diff(values)
    avg_change = np.mean(changes)
    positive_changes = sum(1 for c in changes if c > 0)
    negative_changes = sum(1 for c in changes if c < 0)

    trend = "上升" if avg_change > 0 else "下降"
    if avg_change < 0.001 and avg_change > -0.001:
        trend = "平稳"

    result = f"""
{name} 趋势分析:
- 整体趋势: {trend}
- 平均变化: {avg_change:.6f}%/天
- 上升天数: {positive_changes} 天
- 下降天数: {negative_changes} 天
- 变动幅度: {abs(max(values) - min(values)):.4f}%
"""
    return result


@tool
def execute_python_code(code: str) -> str:
    """
    执行Python代码进行复杂计算和分析

    Args:
        code: Python代码字符串
    """
    print(f"[工具] 执行Python代码（{len(code)} 字符）")

    try:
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

        return f"代码执行成功：\n{output}"
    except Exception as e:
        return f"代码执行失败：{str(e)}"


# ============ 创建智能体 ============

def get_model():
    """初始化LLM模型"""
    return ChatOpenAI(
        model="Qwen/Qwen3-235B-A22B-Thinking-2507",
        base_url="https://api.siliconflow.cn/v1",
        api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc",
        temperature=0,
    )


def create_financial_agent():
    """创建金融分析智能体"""

    model = get_model()

    # 系统提示词
    system_prompt = """你是一个专业的金融数据分析助手。你可以：

1. 查询债券收益率数据
2. 计算利差
3. 计算统计指标（均值、分位数等）
4. 分析数据趋势
5. 执行Python代码进行复杂计算

工作流程：
- 根据用户问题，判断需要哪些步骤
- 使用相应的工具完成每个步骤
- 整合所有分析结果，生成清晰、专业的报告

注意事项：
- 利差计算时，注意区分基点(bp)和百分比(%)，100bp = 1%
- 分位数包括25分位数、中位数、75分位数
- 趋势分析要说明上升、下降或平稳
- 报告应该包含数据来源、分析过程和结论

请用中文回答，格式清晰，适合金融专业人士阅读。"""

    # 创建智能体
    agent = create_agent(
        model,
        tools=[
            query_bond_data,
            calculate_spread,
            calculate_statistics,
            analyze_trend,
            execute_python_code
        ],
        system_prompt=system_prompt
    )

    return agent


# ============ 主函数 ============

async def main():
    """主函数"""

    print("=" * 80)
    print("金融数据分析智能体 - LangChain create_agent 版本")
    print("=" * 80)

    # 创建智能体
    print("\n正在初始化智能体...")
    agent = create_financial_agent()
    print("[OK] 智能体创建成功！")

    # 示例问题
    examples = [
        "1. 过去两年，5Y国债和国开利差以及分位数",
        "2. 查询最近一个月10年期国债收益率数据",
        "3. 分析5Y国债和国开债的利差趋势并计算统计指标",
        "4. 自定义问题"
    ]

    print("\n请选择示例问题：")
    for ex in examples:
        print(f"  {ex}")

    choice = input("\n输入编号（默认1）: ").strip() or "1"

    if choice == "1":
        user_query = "过去两年，5Y国债和国开利差以及分位数"
    elif choice == "2":
        user_query = "查询最近一个月10年期国债收益率数据"
    elif choice == "3":
        user_query = "分析5Y国债和国开债的利差趋势并计算统计指标"
    else:
        user_query = input("请输入您的问题: ").strip()

    print(f"\n{'=' * 80}")
    print(f"您的问题：{user_query}")
    print("=" * 80)

    # 执行智能体
    print("\n开始分析...\n")

    try:
        async for step in agent.astream(
            {"messages": [{"role": "user", "content": user_query}]},
            stream_mode="values",
        ):
            if step["messages"]:
                step["messages"][-1].pretty_print()

    except Exception as e:
        print(f"\n错误：{str(e)}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 80)
    print("分析完成！")
    print("=" * 80)


# ============ API 接口 ============

async def analyze_financial_query(query: str) -> str:
    """
    金融分析 API 接口

    Args:
        query: 用户问题

    Returns:
        分析结果
    """
    agent = create_financial_agent()

    result_messages = []
    async for step in agent.astream(
        {"messages": [{"role": "user", "content": query}]},
        stream_mode="values",
    ):
        result_messages.extend(step.get("messages", []))

    # 返回最后一条消息
    if result_messages:
        return result_messages[-1].content
    return "未生成结果"


# ============ 测试函数 ============

async def test_examples():
    """测试所有示例"""
    print("\n" + "=" * 80)
    print("运行测试用例")
    print("=" * 80)

    test_queries = [
        "查询最近一个月5年期国债收益率",
        "计算5Y国债和国开债的利差（假设国债2.3%，国开债2.8%）",
        "分析一组收益率数据的统计特征：2.3, 2.4, 2.5, 2.6, 2.7"
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\n{'=' * 80}")
        print(f"测试 {i}: {query}")
        print("=" * 80)

        agent = create_financial_agent()
        async for step in agent.astream(
            {"messages": [{"role": "user", "content": query}]},
            stream_mode="values",
        ):
            if step["messages"]:
                step["messages"][-1].pretty_print()


if __name__ == "__main__":
    # 运行主程序
    asyncio.run(main())

    # 或者运行测试
    # asyncio.run(test_examples())
