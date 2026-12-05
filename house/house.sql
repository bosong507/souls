-- 创建用户表
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT (datetime('now')),
    updated_at DATETIME DEFAULT (datetime('now'))
);

-- 创建用户登录记录表
CREATE TABLE login_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    login_city VARCHAR(100),
    login_time DATETIME DEFAULT (datetime('now')),
    ip_address VARCHAR(45),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 创建索引以提高查询效率
CREATE INDEX idx_username ON users(username);
CREATE INDEX idx_email ON users(email);
CREATE INDEX idx_login_user_id ON login_records(user_id);
CREATE INDEX idx_login_city ON login_records(login_city);

-- 批量插入用户数据
INSERT INTO users (username, email, password_hash)
VALUES
('john_doe', 'john@example.com', '$2b$12$examplehashedpasswordhere'),
('jane_smith', 'jane@example.com', '$2b$12$anotherexamplehash'),
('user1', 'user1@example.com', '$2b$12$examplehash'),
('user2', 'user2@example.com', '$2b$12$examplehash'),
('user3', 'user3@example.com', '$2b$12$examplehash'),
('user4', 'user4@example.com', '$2b$12$examplehash'),
('user5', 'user5@example.com', '$2b$12$examplehash'),
('user6', 'user6@example.com', '$2b$12$examplehash'),
('user7', 'user7@example.com', '$2b$12$examplehash'),
('user8', 'user8@example.com', '$2b$12$examplehash'),
('user9', 'user9@example.com', '$2b$12$examplehash'),
('user10', 'user10@example.com', '$2b$12$examplehash'),
('user11', 'user11@example.com', '$2b$12$examplehash'),
('user12', 'user12@example.com', '$2b$12$examplehash'),
('user13', 'user13@example.com', '$2b$12$examplehash'),
('user14', 'user14@example.com', '$2b$12$examplehash'),
('user15', 'user15@example.com', '$2b$12$examplehash'),
('user16', 'user16@example.com', '$2b$12$examplehash'),
('user17', 'user17@example.com', '$2b$12$examplehash'),
('user18', 'user18@example.com', '$2b$12$examplehash'),
('user19', 'user19@example.com', '$2b$12$examplehash'),
('user20', 'user20@example.com', '$2b$12$examplehash'),
('user21', 'user21@example.com', '$2b$12$examplehash'),
('user22', 'user22@example.com', '$2b$12$examplehash'),
('user23', 'user23@example.com', '$2b$12$examplehash'),
('user24', 'user24@example.com', '$2b$12$examplehash'),
('user25', 'user25@example.com', '$2b$12$examplehash'),
('user26', 'user26@example.com', '$2b$12$examplehash'),
('user27', 'user27@example.com', '$2b$12$examplehash'),
('user28', 'user28@example.com', '$2b$12$examplehash'),
('user29', 'user29@example.com', '$2b$12$examplehash'),
('user30', 'user30@example.com', '$2b$12$examplehash'),
('user31', 'user31@example.com', '$2b$12$examplehash'),
('user32', 'user32@example.com', '$2b$12$examplehash'),
('user33', 'user33@example.com', '$2b$12$examplehash'),
('user34', 'user34@example.com', '$2b$12$examplehash'),
('user35', 'user35@example.com', '$2b$12$examplehash'),
('user36', 'user36@example.com', '$2b$12$examplehash'),
('user37', 'user37@example.com', '$2b$12$examplehash'),
('user38', 'user38@example.com', '$2b$12$examplehash'),
('user39', 'user39@example.com', '$2b$12$examplehash'),
('user40', 'user40@example.com', '$2b$12$examplehash'),
('user41', 'user41@example.com', '$2b$12$examplehash'),
('user42', 'user42@example.com', '$2b$12$examplehash'),
('user43', 'user43@example.com', '$2b$12$examplehash'),
('user44', 'user44@example.com', '$2b$12$examplehash'),
('user45', 'user45@example.com', '$2b$12$examplehash'),
('user46', 'user46@example.com', '$2b$12$examplehash'),
('user47', 'user47@example.com', '$2b$12$examplehash'),
('user48', 'user48@example.com', '$2b$12$examplehash'),
('user49', 'user49@example.com', '$2b$12$examplehash'),
('user50', 'user50@example.com', '$2b$12$examplehash'),
('user51', 'user51@example.com', '$2b$12$examplehash'),
('user52', 'user52@example.com', '$2b$12$examplehash'),
('user53', 'user53@example.com', '$2b$12$examplehash'),
('user54', 'user54@example.com', '$2b$12$examplehash'),
('user55', 'user55@example.com', '$2b$12$examplehash'),
('user56', 'user56@example.com', '$2b$12$examplehash'),
('user57', 'user57@example.com', '$2b$12$examplehash'),
('user58', 'user58@example.com', '$2b$12$examplehash'),
('user59', 'user59@example.com', '$2b$12$examplehash'),
('user60', 'user60@example.com', '$2b$12$examplehash'),
('user61', 'user61@example.com', '$2b$12$examplehash'),
('user62', 'user62@example.com', '$2b$12$examplehash'),
('user63', 'user63@example.com', '$2b$12$examplehash'),
('user64', 'user64@example.com', '$2b$12$examplehash'),
('user65', 'user65@example.com', '$2b$12$examplehash'),
('user66', 'user66@example.com', '$2b$12$examplehash'),
('user67', 'user67@example.com', '$2b$12$examplehash'),
('user68', 'user68@example.com', '$2b$12$examplehash'),
('user69', 'user69@example.com', '$2b$12$examplehash'),
('user70', 'user70@example.com', '$2b$12$examplehash'),
('user71', 'user71@example.com', '$2b$12$examplehash'),
('user72', 'user72@example.com', '$2b$12$examplehash'),
('user73', 'user73@example.com', '$2b$12$examplehash'),
('user74', 'user74@example.com', '$2b$12$examplehash'),
('user75', 'user75@example.com', '$2b$12$examplehash'),
('user76', 'user76@example.com', '$2b$12$examplehash'),
('user77', 'user77@example.com', '$2b$12$examplehash'),
('user78', 'user78@example.com', '$2b$12$examplehash'),
('user79', 'user79@example.com', '$2b$12$examplehash'),
('user80', 'user80@example.com', '$2b$12$examplehash'),
('user81', 'user81@example.com', '$2b$12$examplehash'),
('user82', 'user82@example.com', '$2b$12$examplehash'),
('user83', 'user83@example.com', '$2b$12$examplehash'),
('user84', 'user84@example.com', '$2b$12$examplehash'),
('user85', 'user85@example.com', '$2b$12$examplehash'),
('user86', 'user86@example.com', '$2b$12$examplehash'),
('user87', 'user87@example.com', '$2b$12$examplehash'),
('user88', 'user88@example.com', '$2b$12$examplehash'),
('user89', 'user89@example.com', '$2b$12$examplehash'),
('user90', 'user90@example.com', '$2b$12$examplehash'),
('user91', 'user91@example.com', '$2b$12$examplehash'),
('user92', 'user92@example.com', '$2b$12$examplehash'),
('user93', 'user93@example.com', '$2b$12$examplehash'),
('user94', 'user94@example.com', '$2b$12$examplehash'),
('user95', 'user95@example.com', '$2b$12$examplehash'),
('user96', 'user96@example.com', '$2b$12$examplehash'),
('user97', 'user97@example.com', '$2b$12$examplehash'),
('user98', 'user98@example.com', '$2b$12$examplehash'),
('user99', 'user99@example.com', '$2b$12$examplehash'),
('user100', 'user100@example.com', '$2b$12$examplehash');

-- 示例登录记录
INSERT INTO login_records (user_id, login_city, ip_address)
VALUES
(1, '北京', '192.168.1.1'),
(2, '上海', '192.168.1.2');

-- 创建视图：用户登录统计
CREATE VIEW user_login_stats AS
SELECT 
    u.username,
    lr.login_city,
    COUNT(*) as login_count,
    MAX(lr.login_time) as last_login
FROM users u
JOIN login_records lr ON u.id = lr.user_id
GROUP BY u.username, lr.login_city; 