# 导入 openpyxl 库，用于处理 Excel 文件
import openpyxl
# 从配置文件中导入所有配置项
from config.config import *

def read_excel(file_path=EXCEL_FILE, sheet_name=SHEET_NAME):
    """
    从 Excel 文件中读取数据，并将其转换为字典列表。

    :param file_path: Excel 文件的路径，默认为配置文件中的 EXCEL_FILE。
    :param sheet_name: 要读取的工作表名称，默认为配置文件中的 SHEET_NAME。
    :return: 包含 Excel 数据的字典列表。
    """
    # 打开 Excel 文件
    workbook = openpyxl.load_workbook(file_path)   # 参数传文件路径
    # workbook = openpyxl.load_workbook("../data/测试用例.xlsx")   # 参数传文件路径

    # 选择指定名称的工作表
    worksheet = workbook[sheet_name]

    # 初始化一个空列表，用于存储最终的数据
    data = []
    # 从工作表的第二行获取所有单元格的值，作为字典的键
    keys = [cell.value for cell in worksheet[2]]
    # 从工作表的第三行开始迭代每一行，只获取单元格的值
    for row in worksheet.iter_rows(min_row=3, values_only=True):
        # 将键列表和当前行的值列表组合成一个字典
        dict_data = dict(zip(keys, row))
        # 如果读取的 is_true 字段的值为真，则将该字典添加到 data 列表中
        # print(dict_data["is_true"])
        if dict_data["is_true"]:
            data.append(dict_data)
        # data.append(dict_data)
    # print(data) # 打印拿到的所有数据

    # 关闭 Excel 文件
    workbook.close()

    # 返回存储数据的列表
    return data

# 调用 read_excel 函数，可用于测试
# read_excel()
