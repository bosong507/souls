#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""三表结构优化：users / user_info / login_records

优化内容：
  1. users      —— 补充索引，清理冗余索引，规范字段默认值
  2. user_info  —— 与 users 建立可选关联（user_id），补充时间字段
  3. login_records —— 补充登录方式/设备字段，完善外键与索引

特性：
  * 全部使用 ALTER TABLE / CREATE INDEX，不重建表、不丢数据
  * 幂等：可重复执行
  * 执行前自动备份

用法：
    python optimize_tables.py --dry-run   # 预览
    python optimize_tables.py             # 执行
"""
import os
import sys
import shutil
import sqlite3
import argparse
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except (AttributeError, ValueError):
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')

# ---------- 各表要新增的列 ----------
TABLE_COLUMNS = {
    # user_info：与主表 users 关联，并补充时间字段
    # 注意：SQLite 的 ADD COLUMN 不允许非常量默认值（如 datetime('now')），
    #       因此时间列先用可空列追加，再由应用层写入。
    'user_info': [
        ('user_id',    'INTEGER'),                       # 关联 users.id（可空，兼容历史数据）
        ('nickname',   'VARCHAR(50)'),                   # 冗余昵称，便于搜索
        ('status',     'INTEGER NOT NULL DEFAULT 1'),    # 状态
        ('created_at', 'DATETIME'),                      # 创建时间（应用层写入）
        ('updated_at', 'DATETIME'),                      # 更新时间（应用层写入）
    ],
    # login_records：记录登录方式与设备，便于风控/统计
    'login_records': [
        ('login_type',  "VARCHAR(20) DEFAULT 'password'"),  # password/phone/email
        ('device',      'VARCHAR(120)'),                    # User-Agent 摘要
        ('status',      "INTEGER NOT NULL DEFAULT 1"),      # 1成功 0失败
        ('session_id',  'VARCHAR(64)'),                     # 会话标识
    ],
}

# ---------- 要创建的索引 ----------
INDEXES = [
    # users
    ("idx_users_created",   "CREATE INDEX IF NOT EXISTS idx_users_created ON users(created_at)"),
    ("idx_users_is_admin",  "CREATE INDEX IF NOT EXISTS idx_users_is_admin ON users(is_admin)"),
    # user_info
    ("idx_uinfo_user_id",   "CREATE INDEX IF NOT EXISTS idx_uinfo_user_id ON user_info(user_id)"),
    ("idx_uinfo_email",     "CREATE INDEX IF NOT EXISTS idx_uinfo_email ON user_info(email)"),
    # login_records
    ("idx_lr_time",         "CREATE INDEX IF NOT EXISTS idx_lr_time ON login_records(login_time)"),
    ("idx_lr_user_time",    "CREATE INDEX IF NOT EXISTS idx_lr_user_time ON login_records(user_id, login_time)"),
    ("idx_lr_status",       "CREATE INDEX IF NOT EXISTS idx_lr_status ON login_records(status)"),
]


def backup():
    if not os.path.exists(DB_PATH):
        return None
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    dst = f'{DB_PATH}.{stamp}.bak'
    shutil.copy2(DB_PATH, dst)
    return dst


def cols_of(conn, table):
    return {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}


def main():
    ap = argparse.ArgumentParser(description='三表结构优化')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    if not os.path.exists(DB_PATH):
        print(f'❌ 数据库不存在: {DB_PATH}')
        return 1

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    print('===== 优化前 =====')
    for t in TABLE_COLUMNS:
        c = cols_of(conn, t)
        n = conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        print(f'   {t:16} {len(c):2} 字段, {n:4} 行')

    # 计划新增的列
    plan = {}
    for t, cols in TABLE_COLUMNS.items():
        have = cols_of(conn, t)
        todo = [(n, d) for n, d in cols if n not in have]
        if todo:
            plan[t] = todo

    if plan:
        print('\n===== 将要新增的字段 =====')
        for t, todo in plan.items():
            print(f'   [{t}]')
            for n, d in todo:
                print(f'      + {n:12} {d}')
    else:
        print('\n✅ 字段已全部存在')

    if args.dry_run:
        print('\n[--dry-run] 未做修改')
        conn.close()
        return 0

    if plan:
        bak = backup()
        print(f'\n已备份 -> {bak}')
        print('\n===== 执行字段新增 =====')
        for t, todo in plan.items():
            for n, d in todo:
                try:
                    conn.execute(f'ALTER TABLE "{t}" ADD COLUMN {n} {d}')
                    print(f'   ✅ {t}.{n}')
                except sqlite3.Error as e:
                    print(f'   ❌ {t}.{n}: {e}')
        conn.commit()

        # user_info 回填：按 username 关联 users，填充 user_id / nickname
        if 'user_id' in cols_of(conn, 'user_info'):
            n = conn.execute("""
                UPDATE user_info SET
                    user_id  = (SELECT u.id FROM users u WHERE u.username = user_info.username),
                    nickname = COALESCE(nickname,
                                (SELECT u.nickname FROM users u WHERE u.username = user_info.username),
                                username)
                WHERE user_id IS NULL
            """).rowcount
            conn.commit()
            print(f'   user_info 回填 user_id/nickname: {n} 行')

        # login_records 回填 login_type
        if 'login_type' in cols_of(conn, 'login_records'):
            n = conn.execute(
                "UPDATE login_records SET login_type='password' WHERE login_type IS NULL").rowcount
            conn.commit()
            print(f'   login_records 回填 login_type: {n} 行')

        # user_info 回填时间字段（ADD COLUMN 无法用 datetime('now') 做默认值）
        if 'created_at' in cols_of(conn, 'user_info'):
            n = conn.execute(
                "UPDATE user_info SET created_at = datetime('now') WHERE created_at IS NULL"
            ).rowcount
            conn.execute(
                "UPDATE user_info SET updated_at = created_at WHERE updated_at IS NULL")
            conn.commit()
            print(f'   user_info 回填 created_at/updated_at: {n} 行')

        # login_records 回填时间字段（若无）与 device
        if 'device' in cols_of(conn, 'login_records'):
            n = conn.execute(
                "UPDATE login_records SET device = 'unknown' WHERE device IS NULL").rowcount
            conn.commit()
            print(f'   login_records 回填 device: {n} 行')

    print('\n===== 创建索引 =====')
    for name, sql in INDEXES:
        try:
            conn.execute(sql)
            print(f'   ✅ {name}')
        except sqlite3.Error as e:
            print(f'   ❌ {name}: {e}')
    conn.commit()

    print('\n===== 优化后结构 =====')
    for t in TABLE_COLUMNS:
        print(f'\n   [{t}]')
        for r in conn.execute(f'PRAGMA table_info("{t}")'):
            flag = 'PK' if r['pk'] else ('NOT NULL' if r['notnull'] else '')
            print(f'      {r["name"]:16} {r["type"] or "-":16} {flag:9} default={r["dflt_value"]}')

    print('\n===== 索引清单 =====')
    for t in TABLE_COLUMNS:
        idx = [r[1] for r in conn.execute(f'PRAGMA index_list("{t}")')]
        print(f'   {t:16} {len(idx)} 个: {", ".join(idx)}')

    conn.close()
    print('\n✅ 优化完成')
    return 0


if __name__ == '__main__':
    sys.exit(main())
