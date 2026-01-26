#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_ck_tags_to_pg.py
──────────────────────────────────────────────────────────────
把 ClickHouse 表 Dynamesdb_Subway.tagging_system_member_tag
所有字段同步到 PostgreSQL：
  • public."LabelDimension"       —— 标签元数据
  • public."LabelDimensionWeb"    —— 前端展示配置

用法：
    python sync_ck_tags_to_pg.py
"""

from __future__ import annotations

import sys
from datetime import datetime
from typing import Dict, List
from urllib.parse import quote_plus

from clickhouse_driver import Client as CHClient
import psycopg2
import psycopg2.extras
from sqlalchemy import create_engine
import os 

# ─────────────────────────── 配  置 ────────────────────────────
# 1️⃣  ClickHouse
from googletrans import Translator

_translator = Translator(service_urls=[
    "translate.google.com",          # 多个域名可提高可用性
    "translate.googleapis.com"
])

ck_server = os.environ.get("CK_SERVER")
ck_db = os.environ.get("CK_DB")
ck_username = os.environ.get("CK_USERNAME")
ck_password = os.environ.get("CK_PASSWORD")

CK_CONFIG: Dict[str, str | int] = {
    "host": ck_server,       # ← ClickHouse 地址 / IP
    "port": 9000,
    "user": ck_username,
    "password": ck_password,
    "database": ck_db,
}

CK_TABLE = "tagging_system_member_tag"

# 2️⃣  PostgreSQL
pg_server = os.environ.get("PG_SERVER")
pg_username = os.environ.get("PG_USERNAME")
pg_password = os.environ.get("PG_PASSWORD")
pg_database = os.environ.get("PG_DATABASE")
PG_TENANT_ID = "8u61crc4led43mk4k6pupnk8mhkwn3jk"         # 标签归属租户
# PG_USE_TYPE  = "member_tag"      # LabelDimensionWeb.UseType 默认值

# 若 PG 实例需要 SSL，在连接串末尾加 &sslmode=require
print("PG_CONN_STR:", pg_server, pg_username, pg_database)
PG_CONN_STR = (
    "postgresql+psycopg2://{user}:{pwd}@{host}/{db}"
    "?client_encoding=utf8"
).format(
    user=pg_username,
    pwd=quote_plus(pg_password),
    host=pg_server,
    db=pg_database,
)

# ─────────────────── ClickHouse → 标签类型映射 ──────────────────
_TYPE_MAP: Dict[str, str] = {
    # ClickHouse base type   → LabelDimType
    "String": "string",
    "FixedString": "string",
    "UUID": "string",
    "Int8": "integer",
    "Int16": "integer",
    "Int32": "integer",
    "Int64": "integer",
    "UInt8": "integer",
    "UInt16": "integer",
    "UInt32": "integer",
    "UInt64": "integer",
    "Float32": "float",
    "Float64": "float",
    "Decimal": "float",
    "Date": "date",
    "Date32": "date",
    "DateTime": "datetime",
    "DateTime64": "datetime",
    "Enum": "enum",
    "Nullable": None,  # 特殊处理
}

_VIEW_MAP: Dict[str, str] = {
    # LabelDimType          → LabelDimensionWeb.ViewType
    "string": "text",
    "integer": "number",
    "float": "number",
    "date": "date",
    "datetime": "date",
    "enum": "select",
}

def _cn2en(text: str) -> str:
    """
    把中文或混合文本翻成英文；失败就回原文。
    兼容 googletrans 2.x / 3.x / 4.x 各版本返回结构。
    """
    if not text:
        return ""

    try:
        res = _translator.translate(text, dest="en")

        # ── 兼容不同返回形态 ───────────────────────────
        if isinstance(res, list):
            # 3.x 传单个 str 有时也返回 list
            translation = res[0].text if res and hasattr(res[0], "text") else text
        elif hasattr(res, "text"):
            # 3.x / 4.x 正常情况
            translation = res.text
        elif isinstance(res, dict) and "translatedText" in res:
            # 极旧 2.x 版本
            translation = res["translatedText"]
        else:
            translation = text

        print(f"翻译: {text} → {translation}")  # 调试用，确认翻译是否生效
        return translation

    except Exception as e:
        print(f"⚠️  翻译失败: {text} ({e})")
        return text
# ────────────────────── 工具函数 ────────────────────────────────
def clean_type(raw_type: str) -> str:
    """
    去掉 Nullable() / LowCardinality() 包装，取出最内层基础类型。
    Decimal(10,3) → Decimal   Enum8('A' = 1) → Enum
    """
    for w in ("Nullable", "LowCardinality"):
        if raw_type.startswith(f"{w}(") and raw_type.endswith(")"):
            raw_type = raw_type[len(w) + 1 : -1]

    if raw_type.startswith("Decimal"):
        return "Decimal"
    if "(" in raw_type:      # Enum8('A' = 1)
        return raw_type.split("(", 1)[0]
    return raw_type


def map_types(ch_type: str) -> tuple[str, str]:
    base = clean_type(ch_type)
    label_type = _TYPE_MAP.get(base, "string")
    view_type = _VIEW_MAP.get(label_type, "text")
    return label_type, view_type


# ──────────────────── ClickHouse 读取列定义 ────────────────────
def fetch_ck_columns(client: CHClient) -> List[dict]:
    """返回 [{'name': 'col', 'type': 'Int8', 'comment': '...'}, …]"""
    sql = """
        SELECT name, type, comment
        FROM system.columns
        WHERE database = %(db)s
          AND table    = %(tbl)s
        ORDER BY position
    """
    rows = client.execute(sql, {"db": CK_CONFIG["database"], "tbl": CK_TABLE})
    return [{"name": n, "type": t, "comment": c or ""} for n, t, c in rows]


# ───────────────────── PostgreSQL UPSERT ───────────────────────
def upsert_pg(conn, records: List[dict]):
    """
    records: [{
        tenant, code, name, label_type, use_type, idx, view_type
    }, …]
    """
    dim_sql = """
        INSERT INTO public."LabelDimension"
        ("TenantId","LabelDimCode","LabelDimName","LabelDimNameEN","LabelDimType",
        "Status","IsDelete")
        VALUES (%(tenant)s,%(code)s,%(name)s,%(name_en)s,%(label_type)s,1,0)
        ON CONFLICT ("TenantId","LabelDimCode")
        DO UPDATE SET
        "LabelDimName"   = EXCLUDED."LabelDimName",
        "LabelDimNameEN" = EXCLUDED."LabelDimNameEN",
        "LabelDimType"   = EXCLUDED."LabelDimType",
        "UpdatedAt"      = CURRENT_TIMESTAMP;
    """

    dim_web_sql = """
    INSERT INTO public."LabelDimensionWeb"
    ("TenantId","LabelDimCode","UseType","Idx")
    VALUES (%(tenant)s,%(code)s,%(use_type)s,%(idx)s)
    ON CONFLICT ("TenantId","LabelDimCode")
    DO UPDATE SET
      "Idx"     = EXCLUDED."Idx",
      "UseType" = EXCLUDED."UseType";
    """

    with conn.cursor() as cur:                 # ✅ 只管 cursor
        psycopg2.extras.execute_batch(cur, dim_sql, records, page_size=500)
        psycopg2.extras.execute_batch(cur, dim_web_sql, records, page_size=500)


# ────────────────────────── 主 流 程 ───────────────────────────
def main():
    # 1. 连接 ClickHouse，拉列信息
    ck_client = CHClient(**CK_CONFIG)
    columns = fetch_ck_columns(ck_client)
    if not columns:
        print("‼️  未能获取任何列信息，终止。")
        sys.exit(1)

    # 2. 组装待写入 PostgreSQL 的记录
    # 2. 组装待写入 PostgreSQL 的记录
        # 2. 组装待写入 PostgreSQL 的记录
    records = []                                           # ← 缩进 4 个空格
    for idx, col in enumerate(columns, start=1):           # ← 同行
        label_type, view_type = map_types(col["type"])

        zh_name = col["comment"] or col["name"]
        en_name = _cn2en(zh_name)

        records.append(
            {
                "tenant": PG_TENANT_ID,
                "code": col["name"],
                "name": zh_name,
                "name_en": en_name,
                "label_type": label_type,
                "use_type": view_type,   # ← 前端类型写到 UseType
                "idx": idx
            }
        )



    # 3. 用 SQLAlchemy 连接串连 PG，拿原生连接做批量 UPSERT
    engine = create_engine(PG_CONN_STR, pool_pre_ping=True)

    from contextlib import closing
    with closing(engine.raw_connection()) as pg_conn:
        upsert_pg(pg_conn, records)
        pg_conn.commit()

    print(f"✅  已同步 {len(records)} 条标签定义到 PostgreSQL")


if __name__ == "__main__":
    main()
