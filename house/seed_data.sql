-- ============================================================
-- 虚拟全息系统 · 种子数据脚本
-- 配套 schema.sql：先建结构，再执行本文件填数据
--
-- 说明：本文件只保留管理员账号及其登录记录，
--       其余演示用户与演示登录数据已移除。
-- 管理员：songbo / 1 / admin    密码统一为：123456
-- password_hash 由 werkzeug.security 生成，可真实登录
-- ============================================================

PRAGMA foreign_keys = ON;

-- ---------- 用户表 users（仅管理员）----------
INSERT OR IGNORE INTO users
  (username, email, phone, nickname, real_name, gender, birthday,
   province, city, remark, is_admin, avatar, status,
   password_hash, created_at, updated_at)
VALUES
  ('songbo','songbo@qq.com','13800138001','宋博','宋博','male','1998-03-15','陕西省','西安市','热爱虚拟现实技术',1,'img/default_avatar.png',1,'pbkdf2:sha256:600000$CinLh5ZbecrKKQor$051f110e09aa0cfabf84e7b80bd61ca32737a3ac7881b3955cc288da11fe9da9','2026-08-15 11:48:07','2026-08-15 11:48:07'),
  ('1','1@qq.com','13800138002','管理员一号',NULL,'secret',NULL,'北京市','北京市','系统管理员',1,'img/default_avatar.png',1,'pbkdf2:sha256:600000$a6j8XZOQ6k0NFDtV$4942da40df34dc2e442c034bc838015a947eadc57749cb7de4de2028e6b56b27','2026-08-20 11:48:07','2026-08-20 11:48:07'),
  ('admin','admin@example.com','13800138003','超级管理员',NULL,'secret',NULL,'上海市','上海市','后台管理账号',1,'img/default_avatar.png',1,'pbkdf2:sha256:600000$hc3SeTdIXQxUdOPQ$bec89b9a957fcd7d8240a11016855317f274ed8e6455a83dff752f54b19862b8','2026-08-25 11:48:07','2026-08-25 11:48:07');

-- ---------- 用户信息表 user_info（首页搜索数据源）----------
INSERT OR IGNORE INTO user_info (username, email) VALUES
  ('songbo','songbo@qq.com'),
  ('1','1@qq.com'),
  ('admin','admin@example.com');

-- ---------- 登录记录表 login_records（仅管理员）----------
DELETE FROM login_records;

INSERT INTO login_records (user_id, login_city, login_time, ip_address)
SELECT id AS user_id, '北京' AS login_city, '2026-10-14 11:46:09' AS login_time, '114.24.144.210' AS ip_address FROM users WHERE username = 'songbo'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-11 21:13:09' AS login_time, '171.213.223.244' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-10 21:03:09' AS login_time, '171.213.231.20' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '西安' AS login_city, '2026-10-10 16:46:09' AS login_time, '117.35.2.75' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-08 09:11:09' AS login_time, '171.213.131.24' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '杭州' AS login_city, '2026-10-08 06:34:09' AS login_time, '122.224.37.68' AS ip_address FROM users WHERE username = 'songbo'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-07 19:55:09' AS login_time, '119.96.49.155' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-02 05:42:09' AS login_time, '171.213.24.64' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-10-01 21:26:09' AS login_time, '219.152.159.127' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-29 08:20:09' AS login_time, '101.86.172.182' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-25 00:07:09' AS login_time, '101.86.62.101' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-24 18:38:09' AS login_time, '180.101.121.60' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-09-17 11:59:09' AS login_time, '114.24.235.232' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-16 13:36:09' AS login_time, '101.86.117.65' AS ip_address FROM users WHERE username = 'songbo';

-- ---------- 同步 users 的登录统计字段 ----------
UPDATE users SET
  last_login_at = (SELECT MAX(lr.login_time) FROM login_records lr WHERE lr.user_id = users.id),
  login_count   = (SELECT COUNT(*) FROM login_records lr WHERE lr.user_id = users.id)
WHERE EXISTS (SELECT 1 FROM login_records lr WHERE lr.user_id = users.id);
