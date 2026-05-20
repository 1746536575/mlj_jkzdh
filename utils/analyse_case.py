# 导入日志记录模块
import logging
# 导入 allure 模块，用于生成美观的测试报告
import allure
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
    # 如果 params 是字符串类型，则使用 eval 函数将其转换为字典，否则为 None
    params = eval(case["params"]) if isinstance(case["params"], str) else None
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
