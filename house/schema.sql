-- ============================================================
-- 虚拟全息系统 · SQLite 数据库结构脚本
-- 由 house/database.db 真实结构整理而成，保证一致
-- 程序启动时自动执行（IF NOT EXISTS，可重复执行不报错）
-- Navicat：右键连接 -> 运行 SQL 文件
-- ============================================================

PRAGMA foreign_keys = ON;

-- ============================================================
-- 表：users（用户主表）
-- 程序注册/登录/个人资料功能的数据来源
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,

    -- 账号信息
    username      VARCHAR(50)  NOT NULL UNIQUE,   -- 用户名（支持中文，可修改）
    email         VARCHAR(100) NOT NULL UNIQUE,   -- 电子邮箱
    phone         VARCHAR(20),                    -- 手机号（选填）
    password_hash VARCHAR(255) NOT NULL,          -- 密码哈希（werkzeug 生成）

    -- 个人资料
    nickname      VARCHAR(50),                    -- 昵称
    real_name     VARCHAR(50),                    -- 真实姓名
    gender        VARCHAR(10)  DEFAULT 'secret',  -- male/female/secret
    birthday      DATE,                           -- 生日
    avatar        VARCHAR(255) DEFAULT 'img/default_avatar.png',
    province      VARCHAR(50),                    -- 省份
    city          VARCHAR(50),                    -- 城市
    remark        VARCHAR(255),                   -- 个性签名

    -- 权限与状态
    is_admin      INTEGER      DEFAULT 0,         -- 1管理员 0普通
    status        INTEGER      NOT NULL DEFAULT 1,-- 1正常 0禁用

    -- 登录统计
    last_login_at DATETIME,                       -- 最后登录时间
    last_login_ip VARCHAR(45),                    -- 最后登录IP
    login_count   INTEGER      NOT NULL DEFAULT 0,-- 累计登录次数

    -- 时间戳
    created_at    DATETIME     DEFAULT (datetime('now')),
    updated_at    DATETIME     DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_username       ON users(username);
CREATE INDEX IF NOT EXISTS idx_email          ON users(email);
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_phone
    ON users(phone) WHERE phone IS NOT NULL AND phone <> '';
CREATE INDEX IF NOT EXISTS idx_users_nickname ON users(nickname);
CREATE INDEX IF NOT EXISTS idx_users_status   ON users(status);
CREATE INDEX IF NOT EXISTS idx_users_is_admin ON users(is_admin);
CREATE INDEX IF NOT EXISTS idx_users_created  ON users(created_at);

-- ============================================================
-- 表：user_info（用户信息表）
-- 首页搜索、/admin 后台「用户列表」的数据来源
-- user_id 关联 users.id，保持两表数据一致
-- ============================================================
CREATE TABLE IF NOT EXISTS user_info (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    email      TEXT,
    user_id    INTEGER,                       -- 关联 users.id
    nickname   VARCHAR(50),                   -- 冗余昵称，便于搜索
    status     INTEGER NOT NULL DEFAULT 1,    -- 1正常 0禁用
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_uinfo_user_id ON user_info(user_id);
CREATE INDEX IF NOT EXISTS idx_uinfo_email   ON user_info(email);

-- ============================================================
-- 表：login_records（登录记录表）
-- 仪表盘城市分布/登录趋势图、个人资料「最近登录」的数据来源
-- ============================================================
CREATE TABLE IF NOT EXISTS login_records (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    login_city VARCHAR(100),                       -- 登录城市
    login_time DATETIME DEFAULT (datetime('now')), -- 登录时间
    ip_address VARCHAR(45),                        -- IP 地址
    login_type VARCHAR(20) DEFAULT 'password',     -- username/email/phone
    device     VARCHAR(120),                       -- User-Agent 摘要
    status     INTEGER NOT NULL DEFAULT 1,         -- 1成功 0失败
    session_id VARCHAR(64),                        -- 会话标识
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_login_user_id ON login_records(user_id);
CREATE INDEX IF NOT EXISTS idx_login_city    ON login_records(login_city);
CREATE INDEX IF NOT EXISTS idx_lr_time       ON login_records(login_time);
CREATE INDEX IF NOT EXISTS idx_lr_user_time  ON login_records(user_id, login_time);
CREATE INDEX IF NOT EXISTS idx_lr_status     ON login_records(status);

-- ============================================================
-- 视图：user_login_stats（用户登录统计）
-- ============================================================
DROP VIEW IF EXISTS user_login_stats;
CREATE VIEW user_login_stats AS
SELECT
    u.username,
    lr.login_city,
    COUNT(*)  AS login_count,
    MAX(lr.login_time) AS last_login
FROM users u
JOIN login_records lr ON u.id = lr.user_id
GROUP BY u.username, lr.login_city;
