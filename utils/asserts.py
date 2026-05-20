import logging

import allure
import jsonpath
from utils.send_request import send_jdbc_request


@allure.step("3.HTTP响应断言")
def http_assert(case, res):
    """
    HTTP响应断言函数 - 用于验证接口返回结果是否符合预期
    
    参数说明:
        case: 测试用例字典，包含断言配置信息
              - case["check"]: 断言条件（支持多种格式，用分号分隔）
              - case["expected"]: 备用断言文本（当check为空时使用）
        res: requests库的响应对象，包含接口返回的数据
    
    支持的断言格式（在Excel的"check"列配置）:
    1. 相等断言: $.errorCode==0000       检查响应中errorCode字段等于"0000"
    2. 不等断言: $.data!=null             检查响应中data字段不为空
    3. 存在断言: $.data.id                检查响应中存在data.id字段
    
    示例配置（Excel中check列填写）:
        "$.errorCode==0000;$.errorMsg==成功;$.data!=null"
        表示同时检查：errorCode为"0000"、errorMsg为"成功"、data不为空
    
    注意事项:
        - 多个断言条件用分号";"分隔
        - JSON路径语法使用jsonpath格式（如$.data.id表示取data下的id字段）
        - 预期值支持特殊类型：null、true、false、数字（如123）、数组（如[]）
    """
    if case["check"]:
        # 将多个断言条件按分号拆分成列表
        check_items = case["check"].split(";")
        
        # 逐个处理每个断言条件
        for check_item in check_items:
            # 处理"相等"断言（格式：表达式==预期值）
            if "==" in check_item:
                # 分割表达式和预期值
                expr, expected = check_item.split("==", 1)
                # 使用jsonpath提取实际结果
                result = jsonpath.jsonpath(res.json(), expr.strip())
                
                # 检查jsonpath是否匹配到数据
                if result is False:
                    logging.error(f'3.HTTP响应断言失败: 表达式 {expr} 未找到匹配')
                    assert False, f'断言失败: 表达式 {expr} 未找到匹配'
                
                # 提取第一个匹配结果
                result = result[0]
                # 解析预期值（转换特殊类型）
                expected = parse_expected_value(expected.strip())
                
                # 记录断言日志
                logging.info(f'3.HTTP响应断言内容: 实际结果({result}) == 预期结果({expected})')
                # 执行断言
                assert result == expected, f'断言失败: {expr} = {result} != {expected}'
            
            # 处理"不等"断言（格式：表达式!=预期值）
            elif "!=" in check_item:
                expr, expected = check_item.split("!=", 1)
                result = jsonpath.jsonpath(res.json(), expr.strip())
                
                if result is False:
                    logging.error(f'3.HTTP响应断言失败: 表达式 {expr} 未找到匹配')
                    assert False, f'断言失败: 表达式 {expr} 未找到匹配'
                
                result = result[0]
                expected = parse_expected_value(expected.strip())
                
                logging.info(f'3.HTTP响应断言内容: 实际结果({result}) != 预期结果({expected})')
                assert result != expected, f'断言失败: {expr} = {result} == {expected}'
            
            # 处理"存在"断言（只有表达式，没有比较符）
            else:
                result = jsonpath.jsonpath(res.json(), check_item.strip())
                
                if result is False:
                    logging.error(f'3.HTTP响应断言失败: 表达式 {check_item} 未找到匹配')
                    assert False, f'断言失败: 表达式 {check_item} 未找到匹配'
                
                logging.info(f'3.HTTP响应断言内容: 表达式 {check_item} 匹配成功')
    
    # 如果没有配置check字段，则检查expected文本是否在响应中
    else:
        logging.info(f'3.HTTP响应断言内容: 预期结果({case["expected"]}) in 实际结果({res.text})')
        assert case["expected"] in res.text


def parse_expected_value(value):
    """
    解析预期值函数 - 将字符串转换为对应的Python类型
    
    转换规则:
        - "null" 或 "Null" → None（Python中的空值）
        - "true" 或 "True" → True（布尔值真）
        - "false" 或 "False" → False（布尔值假）
        - "[]" → []（空数组）
        - "123" → 123（整数，除非以0开头如"0000"保持字符串）
        - 其他 → 保持原字符串
    
    示例:
        parse_expected_value("null") → None
        parse_expected_value("true") → True
        parse_expected_value("0000") → "0000" （保留字符串，因为以0开头）
        parse_expected_value("123") → 123 （转换为整数）
        parse_expected_value("成功") → "成功" （保持字符串）
    """
    # 处理null值
    if value.lower() == 'null':
        return None
    # 处理布尔值true
    elif value.lower() == 'true':
        return True
    # 处理布尔值false
    elif value.lower() == 'false':
        return False
    # 处理数组格式（如"[]"）
    elif value.startswith('[') and value.endswith(']'):
        return eval(value)
    # 处理数字（特殊处理以0开头的字符串，如"0000"保持原样）
    elif value.isdigit():
        # 如果数字长度大于1且以0开头，保持字符串形式（如错误码"0000"）
        if len(value) > 1 and value.startswith('0'):
            return value
        # 否则转换为整数
        return int(value)
    # 默认返回原字符串
    return value


def jdbc_assert(case):
    """
    JDBC数据库断言函数 - 用于验证数据库查询结果是否符合预期
    
    参数说明:
        case: 测试用例字典
              - case["sql_check"]: 要执行的SQL查询语句
              - case["sql_expected"]: 预期的查询结果
    
    工作原理:
        1. 执行配置的SQL语句
        2. 获取查询结果的第一个值
        3. 比较实际结果与预期结果
    
    示例配置（Excel中填写）:
        sql_check: SELECT COUNT(*) FROM users WHERE username='test'
        sql_expected: 1
        表示检查数据库中是否存在1条username为'test'的记录
    
    注意事项:
        需要先在config/config.py中配置正确的数据库连接信息
    """
    # 检查是否配置了数据库断言
    if case["sql_check"] and case["sql_expected"]:
        with allure.step("3.JDBC响应断言"):
            # 执行SQL查询并获取结果
            result = send_jdbc_request(case["sql_check"])
            # 记录日志
            logging.info(f'3.JDBC响应断言内容: 实际结果({result}) == 预期结果({case["sql_expected"]})')
            # 执行断言
            assert result == case["sql_expected"]