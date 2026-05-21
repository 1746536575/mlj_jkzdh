# ============== 环境配置 ==============
# 环境基准地址 - 根据新项目修改
BASE_URL = "https://vmen.mlj95.com/api"

# ============== 测试用例配置 ==============
# excel格式的测试用例文件配置 - 根据新项目修改
EXCEL_FILE = "./data/工作簿111.xlsx"
SHEET_NAME = "Sheet1"

# ============== 数据库配置 ==============
# mysql配置 - 根据新项目修改
DB_HOST = "rm-wz9i096od1km430em.mysql.rds.aliyuncs.com"
DB_PORT = 3306
DB_NAME = "malacca_member"
DB_USER = "malacca"
DB_PASSWORD = "yZSraMXT1vAkUTK3"

# ============== 数据清理配置 ==============
# mysql资源销毁SQL - 根据新项目修改
# SQL1 = ''
# SQL2 = ''
# SQL3 = ''

# ============== 钉钉通知配置 ==============
# 是否启用钉钉通知
DINGTALK_ENABLE = True

# 钉钉机器人webhook地址（需要在钉钉群中创建自定义机器人获取）
# 创建方式：钉钉群 -> 群设置 -> 智能群助手 -> 添加机器人 -> 自定义机器人
DINGTALK_WEBHOOK = "https://oapi.dingtalk.com/robot/send?access_token=1859a09b555f5f1b081c79b6f4a425ef041220f54441a953a2a624d710a0b841"

# 钉钉机器人加签密钥（开启加签时需要配置）
# 获取方式：创建机器人时选择"加签"，系统会生成密钥
DINGTALK_SECRET = "SEC36dd44dc1ca71dbd6ef540e8b13506c04ba758cdc4f5dc55d2900d5e5e6fcd8c"

# 需要@的手机号列表（可选）
DINGTALK_AT_MOBILES = [18822913190]

# 是否@所有人（可选）
DINGTALK_AT_ALL = False
