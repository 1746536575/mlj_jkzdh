import allure


def allure_init(case):
    """
    初始化 Allure 报告的动态元数据。

    :param case: 包含测试用例信息的字典，必须包含 "feature"、"story"、"id" 和 "title" 键。
    """
    # 设置 Allure 报告中的功能模块
    allure.dynamic.feature(case["feature"])
    # 设置 Allure 报告中的用户故事
    allure.dynamic.story(case["story"])
    # 注释掉的代码：原本使用字典中的 "title" 直接设置测试用例标题
    # allure.dynamic.title(case["title"])
    # 设置 Allure 报告中的测试用例标题，格式为 "ID:测试用例ID -- 测试用例标题"
    allure.dynamic.title(f"ID:{case["id"]} -- {case["title"]}")
