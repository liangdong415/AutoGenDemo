"""
金融智能体系统快速测试
"""
import asyncio
import sys
import os

# 确保能导入主模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from financial_agent_system import analyze_financial_data


async def test_simple_query():
    """测试简单查询（仅数据查询）"""
    print("\n" + "=" * 80)
    print("测试1: 简单数据查询")
    print("=" * 80)
    
    query = "查询最近一个月10年期国债收益率数据"
    print(f"问题: {query}\n")
    
    result = await analyze_financial_data(query)
    print(result)


async def test_spread_analysis():
    """测试利差分析（数据查询+数据分析）"""
    print("\n" + "=" * 80)
    print("测试2: 利差和分位数分析")
    print("=" * 80)
    
    query = "过去两年，5Y国债和国开利差以及分位数"
    print(f"问题: {query}\n")
    
    result = await analyze_financial_data(query)
    print(result)


async def test_complex_analysis():
    """测试复杂分析（数据查询+数据分析+代码执行）"""
    print("\n" + "=" * 80)
    print("测试3: 复杂趋势分析")
    print("=" * 80)
    
    query = "分析5Y国债和国开债的利差趋势并计算统计指标"
    print(f"问题: {query}\n")
    
    result = await analyze_financial_data(query)
    print(result)


async def main():
    """运行所有测试"""
    print("=" * 80)
    print("金融智能体系统 - 快速测试")
    print("=" * 80)
    
    try:
        # 运行测试
        await test_simple_query()
        await test_spread_analysis()
        await test_complex_analysis()
        
        print("\n" + "=" * 80)
        print("所有测试完成!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
