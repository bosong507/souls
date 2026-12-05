#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""users 表结构升级迁移脚本

将旧结构：
    id, username, email, password_hash, created_at, updated_at, is_admin

升级为市面主流用户表结构，新增：
    phone          手机号（登录/找回密码用）
    nickname       昵称（展示名）
    real_name      真实姓名
    gender         性别
    birthday       生日
    avatar         头像路径
    province/city  所在地区
    status         账号状态（1正常 0禁用）
    last_login_at  最后登录时间
    last_login_ip  最后登录IP
    login_count    累计登录次数
    remark         备注

特点：
  * 全部使用 ALTER TABLE ADD COLUMN，不重建表、不丢数据
  * 幂等：已存在的列会跳过，可重复执行
  * 执行前自动备份 database.db
  * 为旧数据回填 nickname（默认取 username）

用法：
    python migrate_user_table.py            # 执行迁移
    python migrate_user_table.py --dry-run  # 只显示将要执行的语句
"""
import os
import sys
import shutil
import sqlite3
import argparse
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except (AttributeError, ValueError):
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')

# (列名, 列定义)  —— 按顺序追加到 users 表
NEW_COLUMNS = [
    ('phone',         "VARCHAR(20)"),                              # 手机号
    ('nickname',      "VARCHAR(50)"),                              # 昵称
    ('real_name',     "VARCHAR(50)"),                              # 真实姓名
    ('gender',        "VARCHAR(10) DEFAULT 'secret'"),             # male/female/secret
    ('birthday',      "DATE"),                                     # 生日
    ('avatar',        "VARCHAR(255) DEFAULT 'img/default_avatar.png'"),
    ('province',      "VARCHAR(50)"),                              # 省
    ('city',          "VARCHAR(50)"),                              # 市
    ('status',        "INTEGER NOT NULL DEFAULT 1"),               # 1正常 0禁用
    ('last_login_at', "DATETIME"),                                 # 最后登录时间
    ('last_login_ip', "VARCHAR(45)"),                              # 最后登录IP
    ('login_count',   "INTEGER NOT NULL DEFAULT 0"),               # 累计登录次数
    ('remark',        "VARCHAR(255)"),                             # 备注
]

# 迁移后创建的索引（手机号唯一、常用查询）
NEW_INDEXES = [
    ("idx_users_phone",  "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_phone "
                         "ON users(phone) WHERE phone IS NOT NULL AND phone <> ''"),
    ("idx_users_status", "CREATE INDEX IF NOT EXISTS idx_users_status ON users(status)"),
    ("idx_users_nickname", "CREATE INDEX IF NOT EXISTS idx_users_nickname ON users(nickname)"),
]


def backup():
    if not os.path.exists(DB_PATH):
        return None
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    dst = f'{DB_PATH}.{stamp}.bak'
    shutil.copy2(DB_PATH, dst)
    return dst


def existing_columns(conn):
    return {r[1] for r in conn.execute('PRAGMA table_info("users")')}


def main():
    ap = argparse.ArgumentParser(description='users 表结构升级')
    ap.add_argument('--dry-run', action='store_true', help='只显示将执行的语句')
    args = ap.parse_args()

    if not os.path.exists(DB_PATH):
        print(f'❌ 数据库不存在: {DB_PATH}')
        return 1

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    cols = existing_columns(conn)
    print(f'当前 users 表字段（{len(cols)} 个）: {", ".join(sorted(cols))}')

    todo = [(n, d) for n, d in NEW_COLUMNS if n not in cols]
    if not todo:
        print('\n✅ 所有新字段都已存在，无需迁移。')
    else:
        print(f'\n将要新增 {len(todo)} 个字段：')
        for n, d in todo:
            print(f'   + {n:14} {d}')

    if args.dry_run:
        print('\n[--dry-run] 未做任何修改。')
        conn.close()
        return 0

    if todo:
        bak = backup()
        print(f'\n已备份原库 -> {bak}')

        print('\n===== 执行迁移 =====')
        for n, d in todo:
            sql = f'ALTER TABLE users ADD COLUMN {n} {d}'
            try:
                conn.execute(sql)
                print(f'   ✅ {n}')
            except sqlite3.Error as e:
                print(f'   ❌ {n}: {e}')
        conn.commit()

        # 为旧数据回填 nickname
        n = conn.execute(
            "UPDATE users SET nickname = username "
            "WHERE nickname IS NULL OR nickname = ''").rowcount
        conn.commit()
        print(f'   已回填 nickname: {n} 行')

        # 依据已有 login_records 回填 last_login_at / login_count
        n = conn.execute("""
            UPDATE users SET
                last_login_at = (
                    SELECT MAX(lr.login_time) FROM login_records lr WHERE lr.user_id = users.id
                ),
                login_count = (
                    SELECT COUNT(*) FROM login_records lr WHERE lr.user_id = users.id
                )
            WHERE EXISTS (SELECT 1 FROM login_records lr WHERE lr.user_id = users.id)
        """).rowcount
        conn.commit()
        print(f'   已回填 last_login_at / login_count: {n} 行')

    print('\n===== 创建索引 =====')
    for name, sql in NEW_INDEXES:
        try:
            conn.execute(sql)
            print(f'   ✅ {name}')
        except sqlite3.Error as e:
            print(f'   ❌ {name}: {e}')
    conn.commit()

    # 校验
    print('\n===== 迁移后结构 =====')
    for r in conn.execute('PRAGMA table_info("users")'):
        print(f'   {r["name"]:16} {r["type"] or "-":16} notnull={r["notnull"]} '
              f'default={r["dflt_value"]}')

    total = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    named = conn.execute(
        "SELECT COUNT(*) FROM users WHERE nickname IS NOT NULL AND nickname <> ''"
    ).fetchone()[0]
    print(f'\n   users 共 {total} 行，其中 {named} 行已回填 nickname')

    conn.close()
    print('\n✅ 迁移完成。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
