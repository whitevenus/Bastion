#jdbc:clickhouse://192.168.2.80:8123?socket_timeout=300000
import os
from clickhouse_driver import Client
from urllib.parse import quote, unquote
import logging
logging.basicConfig(level=logging.DEBUG)

class ClickHouseUtils:
    def __init__(self, host, port, user, password, database=None):
        print(f"初始化连接: host={host}, port={port}, user={user}, database={database}")
        print(f"原始密码: {password}")

        decoded_password = unquote(password) if '%' in password else password
        print(f"解码后密码: {decoded_password}")

        self.client = Client(
            host=host,
            port=port,
            user=user,
            password=decoded_password,
            database=database,
            connect_timeout=30,
            send_receive_timeout=600,
            settings={
                'max_execution_time': 300,
                'max_block_size': 1048576
            },
            compression=False
        )
        print(f"连接成功")

    def execute(self, query):
        result = self.client.execute(query)
        return result

    def insert_data(self, table, data):
        query = f'INSERT INTO {table} VALUES '
        for row in data:
            query += str(row) + ','
        query = query[:-1]
        self.client.execute(query)

    def bulk_insert_data(self, table, bulk_data):
        query = f'INSERT INTO {table} VALUES '
        for row in bulk_data:
            query += '(' + ', '.join([str(val) for val in row]) + '),'
        query = query[:-1]
        self.client.execute(query)

    def close_connection(self):
        self.client.disconnect()

ch = ClickHouseUtils(
    host='8.153.109.98',
    port=9010,
    user='de',
    password='cyleU$,Gs8',
    database='Hotel'
)

# 测试查询
try:
    result = ch.execute('SELECT version()')
    print("连接成功，ClickHouse版本:", result[0][0])

    databases = ch.execute('SHOW DATABASES')
    print("可用的数据库:", databases)

    tables = ch.execute('SHOW TABLES FROM Hotel')
    print("Hotel 数据库中的表:", tables)

    ch.close_connection()
except Exception as e:
    print(f"连接失败: {e}")