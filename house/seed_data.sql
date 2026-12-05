-- ============================================================
-- 虚拟全息系统 · 种子数据脚本（演示/测试数据）
-- 配套 schema.sql：先建结构，再执行本文件填数据
--
-- 账号密码统一为：123456
-- 管理员：songbo / 1 / admin
-- password_hash 由 werkzeug 生成，可真正登录
-- ============================================================

PRAGMA foreign_keys = ON;

-- ---------- 用户表 users（含完整资料字段）----------
INSERT OR IGNORE INTO users
  (username, email, phone, nickname, real_name, gender, birthday,
   province, city, remark, is_admin, avatar, status,
   password_hash, created_at, updated_at)
VALUES
  ('songbo','songbo@qq.com','13800138001','宋博','宋博','male','1998-03-15','陕西省','西安市','热爱虚拟现实技术',1,'img/default_avatar.png',1,'pbkdf2:sha256:600000$CinLh5ZbecrKKQor$051f110e09aa0cfabf84e7b80bd61ca32737a3ac7881b3955cc288da11fe9da9','2026-08-15 11:48:07','2026-08-15 11:48:07'),
  ('1','1@qq.com','13800138002','管理员一号',NULL,'secret',NULL,'北京市','北京市','系统管理员',1,'img/default_avatar.png',1,'pbkdf2:sha256:600000$a6j8XZOQ6k0NFDtV$4942da40df34dc2e442c034bc838015a947eadc57749cb7de4de2028e6b56b27','2026-08-20 11:48:07','2026-08-20 11:48:07'),
  ('admin','admin@example.com','13800138003','超级管理员',NULL,'secret',NULL,'上海市','上海市','后台管理账号',1,'img/default_avatar.png',1,'pbkdf2:sha256:600000$hc3SeTdIXQxUdOPQ$bec89b9a957fcd7d8240a11016855317f274ed8e6455a83dff752f54b19862b8','2026-08-25 11:48:07','2026-08-25 11:48:07'),
  ('zhangsan','zhangsan@example.com','13800138004','张三','张三','male','1997-06-01','广东省','深圳市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$BCAjIQw3eceIPYfA$892d5b13a79a72186348a39c161c204e4abb78bd1e8ce1f1d62f8e59862e48ce','2026-09-04 11:48:07','2026-09-04 11:48:07'),
  ('lisi','lisi@example.com','13800138005','李四','李四','male','1996-09-22','浙江省','杭州市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$jhdYr2aNMoD9Zusu$c597ee76b4a4513c92544faae165205cb604b3d8e15d09f92738a12872440d58','2026-09-06 11:48:08','2026-09-06 11:48:08'),
  ('wangwu','wangwu@example.com','13800138006','王五','王五','male','1999-01-08','江苏省','南京市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$JbEPGakAAlLsSfcR$1a5cc029d997da0b0ba8b4fda65549c59c823bf9216e3bedec2af6fbb0d72be1','2026-09-09 11:48:08','2026-09-09 11:48:08'),
  ('zhaoliu','zhaoliu@example.com','13800138007','赵六','赵六','female','1998-11-30','四川省','成都市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$NFF6dFBQyIBx0DZm$8ad90f8182611e6a55c1b41dc1ae657938f6e411cd49869021d998944d73c76c','2026-09-14 11:48:08','2026-09-14 11:48:08'),
  ('sunqi','sunqi@example.com','13800138008','孙七','孙七','female','2000-04-17','湖北省','武汉市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$JFPSqL9ynTyPJvnF$e5d78b415d0684c27d7ad3e92f756d370feebace4880f4212d2c6247b1a066a2','2026-09-19 11:48:08','2026-09-19 11:48:08'),
  ('zhouba','zhouba@example.com','13800138009','周八','周八','male','1995-08-05','山东省','青岛市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$YVltKlA9Rux1k1Ar$9866ee5f3a2558cf94c2a3e3f8acf225e8c05e2c78301bee3c22834374a39578','2026-09-24 11:48:08','2026-09-24 11:48:08'),
  ('wujiu','wujiu@example.com','13800138010','吴九','吴九','female','1997-12-12','福建省','厦门市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$V6fH5jqBIYegyHOx$b4cab5b7088cf0c2389ed54a92a6d8ce2d1437704bca9947e40c56f19b62ed1b','2026-09-29 11:48:08','2026-09-29 11:48:08'),
  ('zhengshi','zhengshi@example.com','13800138011','郑十','郑十','male','1998-07-07','湖南省','长沙市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$iv900L4VSDHBb4Mq$2aef917b658eacbbc84494cbe53b74072dbd9652e208e16edc2bd43ca157af7f','2026-10-02 11:48:08','2026-10-02 11:48:08'),
  ('qianyi','qianyi@example.com','13800138012','钱一',NULL,'secret',NULL,'重庆市','重庆市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$Q6iGhensl6Nxdb1t$2238b79bc422d0452e41ce052764329e6f33c872a412c59d9c677c5e4fd7e81d','2026-10-05 11:48:08','2026-10-05 11:48:08'),
  ('chener','chener@example.com','13800138013','陈二',NULL,'secret',NULL,'天津市','天津市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$afy2tmRhOr8wapyA$8e29de345ec7f2dd63b04c8eeeb708229f4a995defda74de02d0e4e78e7499b7','2026-10-08 11:48:08','2026-10-08 11:48:08'),
  ('weisan','weisan@example.com','13800138014','魏三',NULL,'secret',NULL,'辽宁省','沈阳市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$3sIsbpJ3MFt1eJXn$2edd62aa80bc433aff530a73ac03ae2d46746ab5c5c51f8c183eee7644a1650e','2026-10-11 11:48:08','2026-10-11 11:48:08'),
  ('jiangsi','jiangsi@example.com','13800138015','蒋四',NULL,'secret',NULL,'安徽省','合肥市',NULL,0,'img/default_avatar.png',1,'pbkdf2:sha256:600000$orlnBZPKGtRGpmP5$275a0c805fc74f023a64cf99d61a40f6e27adb6b62774f4ecf137e046ac59f7c','2026-10-13 11:48:09','2026-10-13 11:48:09');

-- ---------- 用户信息表 user_info（首页搜索数据源）----------
INSERT OR IGNORE INTO user_info (username, email) VALUES
  ('zhangsan','zhangsan@example.com'),
  ('lisi','lisi@example.com'),
  ('wangwu','wangwu@example.com'),
  ('zhaoliu','zhaoliu@example.com'),
  ('sunqi','sunqi@example.com'),
  ('songbo','songbo@qq.com');

-- ---------- 登录记录表 login_records ----------
DELETE FROM login_records;

INSERT INTO login_records (user_id, login_city, login_time, ip_address)
SELECT id AS user_id, '北京' AS login_city, '2026-10-14 11:46:09' AS login_time, '114.24.144.210' AS ip_address FROM users WHERE username = 'songbo'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-10-13 14:44:09' AS login_time, '180.101.242.57' AS ip_address FROM users WHERE username = 'chener'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-10-14 06:34:09' AS login_time, '114.24.143.228' AS ip_address FROM users WHERE username = 'zhaoliu'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-10-14 04:44:09' AS login_time, '180.101.156.140' AS ip_address FROM users WHERE username = 'jiangsi'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-10-12 12:14:09' AS login_time, '101.86.33.22' AS ip_address FROM users WHERE username = 'zhaoliu'
UNION ALL
SELECT id AS user_id, '杭州' AS login_city, '2026-10-13 03:10:09' AS login_time, '122.224.148.182' AS ip_address FROM users WHERE username = 'jiangsi'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-12 16:44:09' AS login_time, '119.96.75.180' AS ip_address FROM users WHERE username = 'zhengshi'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-11 21:13:09' AS login_time, '171.213.223.244' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '西安' AS login_city, '2026-10-10 16:46:09' AS login_time, '117.35.2.75' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-10-10 23:28:09' AS login_time, '113.108.146.136' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-10 21:03:09' AS login_time, '171.213.231.20' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-10-10 09:52:09' AS login_time, '180.101.103.134' AS ip_address FROM users WHERE username = 'weisan'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-10-10 04:28:09' AS login_time, '101.86.50.212' AS ip_address FROM users WHERE username = 'lisi'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-10-10 08:25:09' AS login_time, '114.24.111.136' AS ip_address FROM users WHERE username = 'chener'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-09 06:27:09' AS login_time, '119.96.223.230' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-07 19:55:09' AS login_time, '119.96.49.155' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-08 09:11:09' AS login_time, '171.213.131.24' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '杭州' AS login_city, '2026-10-08 06:34:09' AS login_time, '122.224.37.68' AS ip_address FROM users WHERE username = 'songbo'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-08 03:47:09' AS login_time, '119.96.245.192' AS ip_address FROM users WHERE username = 'sunqi'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-07 11:19:09' AS login_time, '171.213.149.4' AS ip_address FROM users WHERE username = 'zhangsan'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-10-07 10:38:09' AS login_time, '101.86.5.35' AS ip_address FROM users WHERE username = 'zhangsan'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-06 06:17:09' AS login_time, '171.213.3.235' AS ip_address FROM users WHERE username = 'chener'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-10-05 18:11:09' AS login_time, '219.152.80.45' AS ip_address FROM users WHERE username = 'zhangsan'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-10-04 22:32:09' AS login_time, '180.101.95.227' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-10-04 18:27:09' AS login_time, '113.108.1.25' AS ip_address FROM users WHERE username = 'sunqi'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-10-03 17:35:09' AS login_time, '114.24.205.112' AS ip_address FROM users WHERE username = 'chener'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-10-03 20:56:09' AS login_time, '180.101.42.84' AS ip_address FROM users WHERE username = 'zhengshi'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-02 21:05:09' AS login_time, '119.96.149.220' AS ip_address FROM users WHERE username = 'jiangsi'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-03 10:27:09' AS login_time, '171.213.221.34' AS ip_address FROM users WHERE username = 'wangwu'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-10-02 22:38:09' AS login_time, '101.86.218.60' AS ip_address FROM users WHERE username = 'zhengshi'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-10-03 11:01:09' AS login_time, '119.96.30.129' AS ip_address FROM users WHERE username = 'weisan'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-10-02 05:42:09' AS login_time, '171.213.24.64' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-10-02 05:49:09' AS login_time, '114.24.18.149' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-10-01 21:26:09' AS login_time, '219.152.159.127' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-10-01 19:12:09' AS login_time, '114.24.232.93' AS ip_address FROM users WHERE username = 'weisan'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-10-01 00:22:09' AS login_time, '114.24.144.5' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-30 21:04:09' AS login_time, '180.101.15.250' AS ip_address FROM users WHERE username = 'lisi'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-30 01:12:09' AS login_time, '113.108.253.33' AS ip_address FROM users WHERE username = 'zhouba'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-29 19:41:09' AS login_time, '180.101.61.173' AS ip_address FROM users WHERE username = 'weisan'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-09-29 15:25:09' AS login_time, '114.24.41.73' AS ip_address FROM users WHERE username = 'weisan'
UNION ALL
SELECT id AS user_id, '深圳' AS login_city, '2026-09-29 09:16:09' AS login_time, '183.14.155.209' AS ip_address FROM users WHERE username = 'zhangsan'
UNION ALL
SELECT id AS user_id, '西安' AS login_city, '2026-09-28 15:27:09' AS login_time, '117.35.90.32' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '西安' AS login_city, '2026-09-29 03:41:09' AS login_time, '117.35.188.44' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-29 08:20:09' AS login_time, '101.86.172.182' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-27 14:22:09' AS login_time, '180.101.149.129' AS ip_address FROM users WHERE username = 'wangwu'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-28 03:01:09' AS login_time, '180.101.130.69' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-09-27 00:49:09' AS login_time, '119.96.209.116' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-09-25 16:59:09' AS login_time, '119.96.35.234' AS ip_address FROM users WHERE username = 'jiangsi'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-09-25 15:22:09' AS login_time, '219.152.81.120' AS ip_address FROM users WHERE username = 'lisi'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-26 05:53:09' AS login_time, '113.108.184.123' AS ip_address FROM users WHERE username = 'sunqi'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-25 21:23:09' AS login_time, '180.101.204.73' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-24 18:38:09' AS login_time, '180.101.121.60' AS ip_address FROM users WHERE username = 'admin'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-25 00:07:09' AS login_time, '101.86.62.101' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-24 15:45:09' AS login_time, '101.86.153.190' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-23 23:54:09' AS login_time, '113.108.22.169' AS ip_address FROM users WHERE username = 'wangwu'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-24 11:07:09' AS login_time, '113.108.247.70' AS ip_address FROM users WHERE username = 'zhouba'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-09-23 14:06:09' AS login_time, '119.96.234.180' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-09-23 09:30:09' AS login_time, '219.152.140.221' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-09-22 21:03:09' AS login_time, '219.152.154.194' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-22 00:40:09' AS login_time, '113.108.32.156' AS ip_address FROM users WHERE username = 'weisan'
UNION ALL
SELECT id AS user_id, '成都' AS login_city, '2026-09-21 09:05:09' AS login_time, '171.213.176.246' AS ip_address FROM users WHERE username = 'jiangsi'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-21 10:04:09' AS login_time, '180.101.63.96' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-21 05:48:09' AS login_time, '113.108.251.144' AS ip_address FROM users WHERE username = 'zhouba'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-09-21 11:38:09' AS login_time, '219.152.112.246' AS ip_address FROM users WHERE username = 'zhouba'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-19 18:45:09' AS login_time, '180.101.78.227' AS ip_address FROM users WHERE username = 'sunqi'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-20 05:11:09' AS login_time, '113.108.26.13' AS ip_address FROM users WHERE username = 'jiangsi'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-09-19 11:06:09' AS login_time, '114.24.247.214' AS ip_address FROM users WHERE username = 'wujiu'
UNION ALL
SELECT id AS user_id, '西安' AS login_city, '2026-09-18 18:55:09' AS login_time, '117.35.165.210' AS ip_address FROM users WHERE username = 'zhengshi'
UNION ALL
SELECT id AS user_id, '北京' AS login_city, '2026-09-17 11:59:09' AS login_time, '114.24.235.232' AS ip_address FROM users WHERE username = '1'
UNION ALL
SELECT id AS user_id, '广州' AS login_city, '2026-09-17 12:01:09' AS login_time, '113.108.87.57' AS ip_address FROM users WHERE username = 'zhouba'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-16 13:36:09' AS login_time, '101.86.117.65' AS ip_address FROM users WHERE username = 'songbo'
UNION ALL
SELECT id AS user_id, '深圳' AS login_city, '2026-09-16 13:43:09' AS login_time, '183.14.20.51' AS ip_address FROM users WHERE username = 'zhengshi'
UNION ALL
SELECT id AS user_id, '武汉' AS login_city, '2026-09-16 08:22:09' AS login_time, '119.96.250.3' AS ip_address FROM users WHERE username = 'zhouba'
UNION ALL
SELECT id AS user_id, '南京' AS login_city, '2026-09-16 02:15:09' AS login_time, '180.101.146.12' AS ip_address FROM users WHERE username = 'qianyi'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-09-16 00:45:09' AS login_time, '219.152.44.186' AS ip_address FROM users WHERE username = 'lisi'
UNION ALL
SELECT id AS user_id, '重庆' AS login_city, '2026-09-16 09:03:09' AS login_time, '219.152.93.28' AS ip_address FROM users WHERE username = 'chener'
UNION ALL
SELECT id AS user_id, '上海' AS login_city, '2026-09-14 23:57:09' AS login_time, '101.86.30.99' AS ip_address FROM users WHERE username = 'wangwu';

-- ---------- 同步 users 的登录统计字段 ----------
UPDATE users SET
  last_login_at = (SELECT MAX(lr.login_time) FROM login_records lr WHERE lr.user_id = users.id),
  login_count   = (SELECT COUNT(*) FROM login_records lr WHERE lr.user_id = users.id)
WHERE EXISTS (SELECT 1 FROM login_records lr WHERE lr.user_id = users.id);