import os
import json
import requests
import zipfile
import time
import hmac
import hashlib
import base64
import urllib.parse


def generate_signature(secret):
    """
    生成钉钉加签签名
    
    :param secret: 钉钉机器人加签密钥
    :return: (timestamp, signature) 元组
    """
    timestamp = str(round(time.time() * 1000))
    secret_enc = secret.encode('utf-8')
    string_to_sign = f"{timestamp}\n{secret}"
    string_to_sign_enc = string_to_sign.encode('utf-8')
    hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
    signature = urllib.parse.quote_plus(base64.b64encode(hmac_code).decode('utf-8'))
    return timestamp, signature


def send_dingtalk_message(webhook_url, title, content, at_mobiles=None, is_at_all=False, secret=None):
    """
    发送钉钉自定义机器人消息（支持加签）
    
    :param webhook_url: 钉钉机器人webhook地址
    :param title: 消息标题
    :param content: 消息内容（支持markdown格式）
    :param at_mobiles: 需要@的手机号列表，如 ["13800138000"]
    :param is_at_all: 是否@所有人
    :param secret: 钉钉机器人加签密钥（可选，开启加签时需要）
    :return: 响应结果
    """
    headers = {"Content-Type": "application/json;charset=utf-8"}
    
    # 如果配置了加签密钥，生成签名参数
    if secret:
        timestamp, signature = generate_signature(secret)
        # 将签名参数拼接到URL中
        if "?" in webhook_url:
            webhook_url = f"{webhook_url}&timestamp={timestamp}&sign={signature}"
        else:
            webhook_url = f"{webhook_url}?timestamp={timestamp}&sign={signature}"
    
    data = {
        "msgtype": "markdown",
        "markdown": {
            "title": title,
            "text": content
        },
        "at": {
            "atMobiles": at_mobiles or [],
            "isAtAll": is_at_all
        }
    }
    
    try:
        response = requests.post(webhook_url, headers=headers, data=json.dumps(data))
        return response.json()
    except Exception as e:
        print(f"发送钉钉消息失败: {e}")
        return None


def zip_report(report_dir, output_path):
    """
    压缩测试报告目录
    
    :param report_dir: 报告目录路径
    :param output_path: 压缩包输出路径
    :return: 压缩包路径
    """
    if os.path.exists(output_path):
        os.remove(output_path)
    
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(report_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, report_dir)
                zipf.write(file_path, arcname)
    
    return output_path


def parse_allure_summary(json_report_dir):
    """
    解析Allure报告的JSON摘要数据
    
    :param json_report_dir: Allure JSON报告目录
    :return: 测试摘要字典
    """
    summary = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "broken": 0,
        "skipped": 0,
        "pass_rate": "0%",
        "duration": "0ms"
    }
    
    try:
        import glob
        
        # 查找所有 result.json 文件
        result_files = glob.glob(os.path.join(json_report_dir, "*-result.json"))
        
        total_duration = 0
        
        for result_file in result_files:
            with open(result_file, 'r', encoding='utf-8') as f:
                result_data = json.load(f)
                
                # 获取测试状态
                status = result_data.get("status", "unknown").lower()
                
                # 统计各状态数量
                summary["total"] += 1
                if status == "passed":
                    summary["passed"] += 1
                elif status == "failed":
                    summary["failed"] += 1
                elif status == "broken":
                    summary["broken"] += 1
                elif status == "skipped" or status == "pending":
                    summary["skipped"] += 1
                
                # 计算执行时间
                start = result_data.get("start", 0)
                stop = result_data.get("stop", 0)
                total_duration += (stop - start)
        
        # 格式化执行时间
        if total_duration > 0:
            if total_duration < 1000:
                summary["duration"] = f"{total_duration}ms"
            elif total_duration < 60000:
                summary["duration"] = f"{round(total_duration / 1000, 2)}秒"
            else:
                minutes = int(total_duration / 60000)
                seconds = round((total_duration % 60000) / 1000, 2)
                summary["duration"] = f"{minutes}分{seconds}秒"
        
        # 计算通过率
        if summary["total"] > 0:
            summary["pass_rate"] = f"{round(summary['passed'] / summary['total'] * 100, 1)}%"
    
    except Exception as e:
        print(f"解析测试报告失败: {e}")
    
    return summary


def send_report_to_dingtalk(webhook_url, json_report_dir, at_mobiles=None, secret=None):
    """
    发送测试报告到钉钉（支持加签）
    
    :param webhook_url: 钉钉机器人webhook
    :param json_report_dir: Allure JSON报告目录
    :param at_mobiles: 需要@的手机号列表
    :param secret: 钉钉机器人加签密钥（可选）
    """
    summary = parse_allure_summary(json_report_dir)
    summary["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    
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
    
    result = send_dingtalk_message(
        webhook_url=webhook_url,
        title="测试报告通知",
        content=content,
        at_mobiles=at_mobiles,
        secret=secret
    )
    
    if result and result.get("errcode") == 0:
        print("✅ 钉钉通知发送成功")
    else:
        print(f"❌ 钉钉通知发送失败: {result}")
    
    return result