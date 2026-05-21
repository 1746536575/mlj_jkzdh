# 导入日志记录模块
import logging
# 导入 allure 模块，用于生成美观的测试报告
import allure
# 导入 urllib.parse 模块，用于解析 URL 查询字符串
import urllib.parse
# 从配置文件中导入基础 URL
from config.config import BASE_URL

@allure.step("1.解析请求数据")
def analyse_case(case):
    """
    解析测试用例中的请求数据，将其转换为适合发送 HTTP 请求的格式。

    :param case: 包含测试用例信息的字典，必须包含 "method"、"path"、"headers"、"params"、"data"、"json" 和 "files" 键。
    :return: 包含解析后请求数据的字典，可直接用于发送 HTTP 请求。
    """
    # 从测试用例中提取请求方法
    method = case["method"]
    # 拼接基础 URL 和请求路径，得到完整的请求 URL
    url = BASE_URL + case["path"]
    # 如果 headers 是字符串类型，则使用 eval 函数将其转换为字典，否则为 None
    hearders = eval(case["headers"]) if isinstance(case["headers"], str) else None
    
    # 添加全局请求头变量
    if hearders is None:
        hearders = {}
    hearders["appid"] = "10001"


    
    # 如果 params 是字符串类型，则尝试解析为字典或 URL 查询字符串，否则为 None
    params = parse_params(case["params"]) if isinstance(case["params"], str) else None
    # 如果 data 是字符串类型，则使用 eval 函数将其转换为字典，否则为 None
    data = eval(case["data"]) if isinstance(case["data"], str) else None
    # 如果 json 是字符串类型，则使用 eval 函数将其转换为字典，否则为 None
    json = eval(case["json"]) if isinstance(case["json"], str) else None
    # 如果 files 是字符串类型，则使用 eval 函数将其转换为字典，否则为 None
    files = eval(case["files"]) if isinstance(case["files"], str) else None

    # 将解析后的请求数据存储在一个字典中
    request_data = {
        "method": method,
        "url": url,
        "headers": hearders,
        "params": params,
        "data": data,
        "json": json,
        "files": files,
    }
    # 记录日志，输出解析后的请求数据
    logging.info(f"1.解析请求数据, 请求数据为: {request_data}")
    # 在 allure 报告中添加解析数据结果的附件
    allure.attach(f"{request_data}", name="解析数据结果")
    # 返回解析后的请求数据
    return request_data


def parse_params(params_str):
    """
    解析请求参数，支持两种格式：
    1. 字典格式: {"key1": "value1", "key2": "value2"}
    2. URL查询字符串格式: key1=value1&key2=value2
    
    :param params_str: 参数字符串
    :return: 解析后的参数字典
    """
    if not params_str:
        return None
    
    # 尝试解析为字典格式
    if params_str.strip().startswith("{"):
        try:
            return eval(params_str)
        except:
            pass
    
    # 尝试解析为 URL 查询字符串格式
    if "&" in params_str or "=" in params_str:
        try:
            parsed = urllib.parse.parse_qs(params_str)
            # 将列表值转换为单个值（取第一个）
            result = {}
            for key, value in parsed.items():
                if len(value) == 1:
                    result[key] = value[0]
                else:
                    result[key] = value
            return result
        except:
            pass
    
    return None
