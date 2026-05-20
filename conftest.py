import pymysql
import pytest

from config.config import *


@pytest.fixture(scope="session", autouse=True)
def destroy_data():
    """
    测试完成后清理测试数据
    根据新项目需求修改SQL清理逻辑
    """
    yield

    # sqls = [SQL1, SQL2, SQL3]
    #
    # conn = pymysql.Connect(
    #     host=DB_HOST,
    #     port=DB_PORT,
    #     database=DB_NAME,
    #     user=DB_USER,
    #     password=DB_PASSWORD,
    #     charset="utf8",
    #     autocommit=True
    # )
    # cur = conn.cursor()
    #
    # for sql in sqls:
    #     cur.execute(sql)
    #
    # cur.close()
    # conn.close()
