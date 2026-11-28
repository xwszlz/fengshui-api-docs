#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试运行器 - 统一运行所有测试并生成报告
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime


def run_tests():
    """运行所有测试并生成报告"""
    test_dir = Path(__file__).parent.parent
    
    print("=" * 60)
    print("HFSCO 本体构建工程 - 测试套件")
    print("=" * 60)
    print(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"工作目录: {test_dir}")
    print()
    
    # 测试配置
    test_configs = [
        ("单元测试 - 抽取管线", ["tests/unit/test_extract.py", "-v"]),
        ("单元测试 - 转换管线", ["tests/unit/test_transform.py", "-v"]),
        ("单元测试 - 验证管线", ["tests/unit/test_validate.py", "-v"]),
        ("集成测试 - 完整管线", ["tests/integration/test_pipeline.py", "-v"]),
        ("回归测试 - 版本稳定性", ["tests/regression/test_regression.py", "-v"]),
    ]
    
    results = []
    
    for name, args in test_configs:
        print(f"\n{'=' * 60}")
        print(f"运行: {name}")
        print(f"{'=' * 60}")
        
        cmd = [sys.executable, "-m", "pytest"] + args
        result = subprocess.run(cmd, cwd=test_dir, capture_output=True, text=True)
        
        passed = result.returncode == 0
        results.append((name, passed, result.stdout, result.stderr))
        
        if passed:
            print(f"✅ {name} - 通过")
        else:
            print(f"❌ {name} - 失败")
            print(result.stdout)
            print(result.stderr)
    
    # 汇总
    print(f"\n{'=' * 60}")
    print("测试汇总")
    print(f"{'=' * 60}")
    
    total = len(results)
    passed = sum(1 for _, p, _, _ in results if p)
    failed = total - passed
    
    for name, p, _, _ in results:
        status = "✅ 通过" if p else "❌ 失败"
        print(f"  {status}  {name}")
    
    print(f"\n总计: {total} 个测试套件, {passed} 通过, {failed} 失败")
    
    # 生成测试报告
    report_path = test_dir / "data" / "processed" / "test_report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 测试报告\n\n")
        f.write(f"**运行时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"**总计**: {total} 个测试套件, {passed} 通过, {failed} 失败\n\n")
        f.write("## 详细结果\n\n")
        for name, p, stdout, stderr in results:
            status = "✅ 通过" if p else "❌ 失败"
            f.write(f"### {status} {name}\n\n")
            if not p:
                f.write("```\n")
                f.write(stdout)
                f.write("\n```\n\n")
                if stderr:
                    f.write("**错误输出**:\n\n")
                    f.write("```\n")
                    f.write(stderr)
                    f.write("\n```\n\n")
    
    print(f"\n测试报告已保存: {report_path}")
    
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)