import os
import pytest
import time

from config.config import DINGTALK_ENABLE, DINGTALK_WEBHOOK, DINGTALK_SECRET, DINGTALK_AT_MOBILES, DINGTALK_AT_ALL
from utils.dingtalk_utils import send_dingtalk_message, parse_allure_summary


def main():
    # 记录开始时间
    start_time = time.time()
    
    # 执行测试
    pytest.main(["-vs", "./testcases/test_runner.py", "--alluredir", "./report/json_report", "--clean-alluredir"])
    
    # 生成HTML报告
    os.system("allure generate ./report/json_report -o ./report/html_report --clean")
    
    # 计算耗时
    duration = round(time.time() - start_time, 2)
    
    # 发送钉钉通知
    if DINGTALK_ENABLE and DINGTALK_WEBHOOK:
        # 解析测试摘要
        summary = parse_allure_summary("./report/json_report")
        summary["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        summary["duration"] = f"{duration}秒"
        
        # 构建markdown消息内容
        content = f"""## 🧪 测试报告通知

### 📊 测试概览
- **执行时间**: {summary["time"]}
- **耗时**: {summary["duration"]}
- **测试用例总数**: {summary["total"]}
- **通过数**: ✅ {summary["passed"]}
- **失败数**: ❌ {summary["failed"]}
- **异常数**: ⚠️ {summary["broken"]}
- **跳过数**: ⏭️ {summary["skipped"]}
- **通过率**: **{summary["pass_rate"]}**

### 📁 报告路径
`./report/html_report/`

---
*测试框架自动发送*"""
        
        # 发送钉钉消息
        result = send_dingtalk_message(
            webhook_url=DINGTALK_WEBHOOK,
            title="测试报告通知",
            content=content,
            at_mobiles=DINGTALK_AT_MOBILES,
            is_at_all=DINGTALK_AT_ALL,
            secret=DINGTALK_SECRET
        )
        
        if result and result.get("errcode") == 0:
            print("✅ 钉钉通知发送成功")
        else:
            print(f"❌ 钉钉通知发送失败: {result}")
    else:
        if not DINGTALK_ENABLE:
            print("⚠️ 钉钉通知已禁用")
        elif not DINGTALK_WEBHOOK:
            print("⚠️ 请配置钉钉webhook地址")


if __name__ == "__main__":
    main()