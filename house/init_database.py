#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""数据库初始化 / 重建工具

用途：不启动 Flask，直接用 SQL 脚本建库或重建库。

用法：
    python init_database.py              # 执行 schema.sql（建结构，保留数据）
    python init_database.py --seed       # 执行 schema.sql + seed_data.sql（填演示数据）
    python init_database.py --rebuild    # 删除 database.db 后重建（危险！先自动备份）
    python init_database.py --check      # 只检查当前库结构与数据情况

结构定义来源：house/schema.sql（由 database.db 真实结构导出，两者一致）
数据定义来源：house/seed_data.sql
"""
import os
import sys
import shutil
import sqlite3
import argparse
from datetime import datetime

# Windows 控制台默认 GBK，中文/符号可能编码失败；统一改为 UTF-8 输出
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except (AttributeError, ValueError):
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')
SCHEMA = os.path.join(BASE_DIR, 'schema.sql')
SEED = os.path.join(BASE_DIR, 'seed_data.sql')


def run_sql_file(conn, path):
    """执行 SQL 脚本文件，返回 (成功, 信息)"""
    if not os.path.exists(path):
        return False, f'未找到文件: {path}'
    with open(path, 'r', encoding='utf-8') as f:
        script = f.read()
    try:
        conn.executescript(script)
        conn.commit()
        return True, f'已执行 {os.path.basename(path)}'
    except sqlite3.Error as e:
        conn.rollback()
        return False, f'{os.path.basename(path)} 执行失败: {e}'


def backup_db():
    """备份现有数据库"""
    if not os.path.exists(DB_PATH):
        return None
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    dst = f'{DB_PATH}.{stamp}.bak'
    shutil.copy2(DB_PATH, dst)
    return dst


def check(conn):
    """检查当前数据库结构与数据"""
    print('\n===== 数据库检查 =====')
    print(f'文件: {DB_PATH}')
    size = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
    print(f'大小: {size / 1024:.1f} KB')

    print('\n-- 对象清单 --')
    for name, typ in conn.execute(
            "SELECT name, type FROM sqlite_master "
            "WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' "
            "ORDER BY type DESC, name"):
        print(f'   [{typ:5}] {name}')

    print('\n-- 行数统计 --')
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    for t in tables:
        n = conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        print(f'   {t:16} {n:6} 行')

    print('\n-- 数据可用性（程序功能依赖）--')
    # 城市分布：dashboard 图表
    rows = conn.execute(
        "SELECT COALESCE(login_city,'未知') city, COUNT(*) n "
        "FROM login_records GROUP BY login_city ORDER BY n DESC").fetchall()
    if rows:
        print('   城市分布（仪表盘图表）:')
        for city, n in rows[:10]:
            print(f'      {city:8} {n:4}')
    else:
        print('   城市分布: 无数据 ⚠ 仪表盘图表将为空')

    # 最近7天登录趋势
    n7 = conn.execute(
        "SELECT COUNT(*) FROM login_records WHERE login_time >= datetime('now','-6 days')"
    ).fetchone()[0]
    print(f'   近7天登录记录: {n7} 条' + ('' if n7 else ' ⚠ 趋势图将为空'))

    # 可登录账号
    nlogin = conn.execute(
        "SELECT COUNT(*) FROM users WHERE password_hash LIKE 'pbkdf2:%' "
        "OR password_hash LIKE 'scrypt:%'").fetchone()[0]
    ntotal = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    print(f'   可登录账号: {nlogin} / {ntotal}' + (
        '' if nlogin else ' ⚠ 没有任何账号能通过密码校验'))
    print()


def main():
    ap = argparse.ArgumentParser(description='虚拟全息系统数据库初始化工具')
    ap.add_argument('--seed', action='store_true', help='同时导入 seed_data.sql 演示数据')
    ap.add_argument('--rebuild', action='store_true', help='删除后重建数据库（会先自动备份）')
    ap.add_argument('--check', action='store_true', help='只检查当前数据库，不做修改')
    args = ap.parse_args()

    if args.rebuild:
        bak = backup_db()
        if bak:
            print(f'已备份原库 -> {bak}')
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
            print('已删除旧数据库')

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')

    if args.check:
        check(conn)
        conn.close()
        return 0

    print('===== 执行 SQL 脚本 =====')
    ok, msg = run_sql_file(conn, SCHEMA)
    print(f'   {msg}')
    if not ok:
        conn.close()
        return 1

    if args.seed:
        ok, msg = run_sql_file(conn, SEED)
        print(f'   {msg}')
        if not ok:
            conn.close()
            return 1

    check(conn)
    conn.close()

    print('完成。启动程序：')
    print('   python app.py            # 使用现有数据')
    print('   python app.py --seed     # 启动时同时导入演示数据')
    return 0


if __name__ == '__main__':
    sys.exit(main())
