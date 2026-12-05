from flask import Flask, render_template, g, request, redirect, url_for, flash, jsonify, session
import sqlite3
import os
import re
import platform
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# 进程启动时间：用于仪表盘展示「服务运行时长」
_APP_START = datetime.now()
from ai_service import ask_openai
from functools import wraps
from config import Config
from dashboard_utils import compute_city_chart

# 创建 Flask 应用实例
app = Flask(__name__)
app.config.from_object(Config)

# 数据库配置
DATABASE = Config.DATABASE_PATH

# SQL 脚本目录（schema.sql / seed_data.sql 与本文件同目录）
SQL_DIR = os.path.dirname(os.path.abspath(__file__))


def get_db_connection():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        # 开启外键约束（SQLite 默认关闭），让 login_records.user_id -> users.id 生效
        db.execute('PRAGMA foreign_keys = ON')
    return db


def execute_sql_file(db, filename):
    """执行 SQL 脚本文件。

    用于把 database.db 的结构与数据来源统一到 schema.sql / seed_data.sql，
    避免建表语句散落在 Python 代码里造成两边不一致。

    返回: (成功与否, 提示信息)
    """
    path = os.path.join(SQL_DIR, filename)
    if not os.path.exists(path):
        return False, f'未找到 SQL 文件: {path}'

    with open(path, 'r', encoding='utf-8') as f:
        script = f.read()

    try:
        db.executescript(script)
        db.commit()
        return True, f'已执行 {filename}'
    except sqlite3.Error as e:
        db.rollback()
        return False, f'执行 {filename} 失败: {e}'

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db(seed=False):
    """初始化数据库：结构与数据均来自 SQL 脚本。

    结构与数据统一定义在 SQL 文件中，程序启动时按顺序执行：
      1. schema.sql     —— 建表、索引、视图（IF NOT EXISTS，可重复执行）
      2. seed_data.sql  —— 演示数据（仅 seed=True 时执行）

    这样做的目的：让"数据库真实结构"只有一处定义，避免此前
    Python 硬编码建表与 house.sql 两边不一致的问题。
    """
    with app.app_context():
        db = get_db_connection()

        ok, msg = execute_sql_file(db, 'schema.sql')
        print(f'[init_db] {msg}')
        if not ok:
            raise RuntimeError(msg)

        if seed:
            ok, msg = execute_sql_file(db, 'seed_data.sql')
            print(f'[init_db] {msg}')
            if not ok:
                raise RuntimeError(msg)

        # 兜底：若 user_info 表为空，插入最小演示数据，
        # 保证首页搜索功能不会因空表而完全没有结果
        count = db.execute("SELECT COUNT(*) FROM user_info;").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT OR IGNORE INTO user_info (username, email) VALUES (?, ?)",
                [('user1', 'user1@example.com'),
                 ('user2', 'user2@example.com'),
                 ('user3', 'user3@example.com')]
            )
            db.commit()
            print('[init_db] user_info 为空，已插入 3 条兜底数据')

def get_cumulative_users():
    db = get_db_connection()
    cursor = db.execute("SELECT COUNT(*) FROM users;")
    count = cursor.fetchone()[0]
    return count

def get_all_users(limit=20, page=1):
    """分页取 user_info 表的记录（后台「用户列表」用）"""
    offset = (page - 1) * limit
    db = get_db_connection()
    cursor = db.execute(
        "SELECT id, username, email, nickname, status FROM user_info "
        "ORDER BY id LIMIT ? OFFSET ?", (limit, offset))
    return cursor.fetchall()

def get_user_info_count():
    db = get_db_connection()
    cursor = db.execute("SELECT COUNT(*) FROM user_info;")
    return cursor.fetchone()[0]

def get_all_registered_users(limit=20, page=1):
    """分页取 users 表的注册用户（后台「已注册用户」用，含管理员标记）"""
    offset = (page - 1) * limit
    db = get_db_connection()
    cursor = db.execute(
        "SELECT id, username, email, is_admin, status FROM users "
        "ORDER BY id LIMIT ? OFFSET ?", (limit, offset))
    return cursor.fetchall()

def get_users_count():
    db = get_db_connection()
    cursor = db.execute("SELECT COUNT(*) FROM users;")
    return cursor.fetchone()[0]

# 首页路由
@app.route('/')
def index():
    cumulative_users = get_cumulative_users()
    username = session.get('username')
    is_admin = session.get('is_admin', False)
    # 昵称用于顶部欢迎语（未设置时回退到用户名）
    nickname = session.get('nickname') or username
    return render_template('index.html',
                           cumulative_users=cumulative_users,
                           username=username,
                           nickname=nickname,
                           is_admin=is_admin)

# favicon路由，避免404错误
@app.route('/favicon.ico')
def favicon():
    try:
        return app.send_static_file('img/logo.jpg')
    except:
        return '', 204  # No Content

# 详情页路由
@app.route('/detail_page')
def detail_page():
    # 返回详情页模板 detail_page.html
    return render_template('detail_page.html')

# AI互动页面路由
@app.route('/ai_interaction')
def ai_interaction():
    return render_template('ai_interaction.html')

# 场景探索页面路由
@app.route('/scene_explore')
def scene_explore():
    return render_template('scene_explore.html')

# 搜索页面路由
@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    results = {
        'users': [],
        'user_info': [],
        'scenes': []
    }
    
    if query:
        db = get_db_connection()
        # 搜索用户（用户名和邮箱）
        user_results = db.execute(
            "SELECT id, username, email FROM users WHERE username LIKE ? OR email LIKE ? LIMIT 10",
            (f'%{query}%', f'%{query}%')
        ).fetchall()
        
        # 搜索user_info表
        info_results = db.execute(
            "SELECT id, username, email FROM user_info WHERE username LIKE ? OR email LIKE ? LIMIT 10",
            (f'%{query}%', f'%{query}%')
        ).fetchall()
        
        results['users'] = [dict(row) for row in user_results]
        results['user_info'] = [dict(row) for row in info_results]

        # 场景/功能关键词匹配
        keyword = query.lower()
        scene_map = [
            {
                'names': ['基础场景', '基础', 'base', '虚拟场景'],
                'title': '基础场景',
                'url': url_for('detail_page'),
                'desc': '进入默认3D虚拟基础场景'
            },
            {
                'names': ['城市场景', '城市', 'city'],
                'title': '城市场景',
                'url': url_for('city_scene'),
                'desc': '浏览未来城市3D沉浸式场景'
            },
            {
                'names': ['自然场景', '自然', '山', '森林', '模型', '线框', 'wireframe'],
                'title': '自然场景',
                'url': url_for('nature_scene'),
                'desc': '体验山川森林等自然环境及模型线框效果'
            },
            {
                'names': ['太空场景', '太空', '宇宙', 'space'],
                'title': '太空场景',
                'url': url_for('space_scene'),
                'desc': '探索浩瀚宇宙与星际空间'
            },
            {
                'names': ['ai互动', 'AI互动', 'ai', '助手'],
                'title': 'AI互动',
                'url': url_for('ai_interaction'),
                'desc': '进入AI助手对话界面'
            },
            {
                'names': ['场景探索', '探索', 'explore'],
                'title': '场景探索',
                'url': url_for('scene_explore'),
                'desc': '查看各类虚拟场景入口'
            },
            {
                'names': ['首页', '主页', '首页面', 'index'],
                'title': '系统首页',
                'url': url_for('index'),
                'desc': '返回沉浸式智能体验系统首页'
            },
            {
                'names': ['管理', '后台', 'admin'],
                'title': '后台管理',
                'url': url_for('admin'),
                'desc': '查看用户数据与统计信息（需登录）'
            },
            {
                'names': ['登录', '登陆', 'login'],
                'title': '登录/注册',
                'url': url_for('login'),
                'desc': '进入用户登录与注册页面'
            }
        ]

        matched_scenes = []
        for item in scene_map:
            for name in item['names']:
                if name.lower() in keyword:
                    matched_scenes.append({
                        'title': item['title'],
                        'url': item['url'],
                        'desc': item['desc']
                    })
                    break

        results['scenes'] = matched_scenes

        # 如果只命中一个场景，且没有用户搜索结果，则直接跳转该场景
        if matched_scenes and not results['users'] and not results['user_info']:
            if len(matched_scenes) == 1:
                return redirect(matched_scenes[0]['url'])
    
    return render_template('search.html', query=query, results=results)

# 登录装饰器
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# 管理员权限装饰器
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        if not session.get('is_admin', False):
            flash('您没有管理员权限，无法访问此页面', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# 登录/注册页面路由
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action = request.form.get('action', 'login')  # register 或 login
        if action == 'register':
            return _do_register()
        return _do_login()

    # GET：支持通过 ?tab=register 直接打开注册页
    tab = request.args.get('tab', 'login')
    return render_template('login.html',
                           active_tab=tab if tab in ('login', 'register') else 'login',
                           today=datetime.now().strftime('%Y-%m-%d'))


def _safe_next_url(default='/'):
    """校验 next 参数，只允许站内相对路径，防止开放重定向"""
    nxt = request.form.get('next') or request.args.get('next') or ''
    if nxt.startswith('/') and not nxt.startswith('//'):
        return nxt
    return default


def _do_login():
    """登录处理：支持 用户名 / 邮箱 / 手机号 三种方式登录"""
    account = (request.form.get('username') or '').strip()
    password = request.form.get('password', '')

    if not account or not password:
        flash('账号和密码不能为空', 'error')
        return render_template('login.html', active_tab='login',
                               today=datetime.now().strftime('%Y-%m-%d'))

    db = get_db_connection()
    user = db.execute(
        "SELECT id, username, email, password_hash, is_admin, status, nickname, avatar "
        "FROM users WHERE username = ? OR email = ? OR phone = ?",
        (account, account, account)
    ).fetchone()

    if not user:
        flash('账号或密码错误', 'error')
        return render_template('login.html', active_tab='login',
                               today=datetime.now().strftime('%Y-%m-%d'))

    # 账号被禁用的提示（status 列可能不存在于极旧的库，做容错）
    try:
        if user['status'] == 0:
            flash('该账号已被禁用，请联系管理员', 'error')
            return render_template('login.html', active_tab='login',
                                   today=datetime.now().strftime('%Y-%m-%d'))
    except (IndexError, KeyError):
        pass

    if not check_password_hash(user['password_hash'], password):
        flash('账号或密码错误', 'error')
        return render_template('login.html', active_tab='login',
                               today=datetime.now().strftime('%Y-%m-%d'))

    # ---- 登录成功：写入 session ----
    session['user_id'] = user['id']
    session['username'] = user['username']
    session['email'] = user['email']
    try:
        session['nickname'] = user['nickname'] or user['username']
    except (IndexError, KeyError):
        session['nickname'] = user['username']
    try:
        session['is_admin'] = bool(user['is_admin'] or 0)
    except (IndexError, KeyError):
        session['is_admin'] = False

    # ---- 记录登录流水 + 更新用户登录统计 ----
    ip_address = request.remote_addr
    login_city = _guess_city_by_ip(ip_address)
    ua = (request.headers.get('User-Agent') or '')[:120]
    # 判断本次是用什么方式登录的
    if account == user['email']:
        login_type = 'email'
    else:
        try:
            login_type = 'phone' if (user['phone'] and account == user['phone']) else 'username'
        except (IndexError, KeyError):
            login_type = 'username'
    try:
        db.execute(
            "INSERT INTO login_records "
            "(user_id, login_city, login_time, ip_address, login_type, device, status) "
            "VALUES (?, ?, datetime('now'), ?, ?, ?, 1)",
            (user['id'], login_city, ip_address, login_type, ua)
        )
        # 同步维护 users 表上的登录统计（新字段）
        try:
            db.execute(
                "UPDATE users SET last_login_at = datetime('now'), "
                "last_login_ip = ?, login_count = COALESCE(login_count, 0) + 1 "
                "WHERE id = ?",
                (ip_address, user['id'])
            )
        except sqlite3.OperationalError:
            pass  # 旧库可能没有这些列
        db.commit()
    except Exception:
        pass  # 登录记录失败不影响登录流程

    flash(f'欢迎回来，{session["nickname"]}！', 'success')
    return redirect(_safe_next_url())


def _guess_city_by_ip(ip):
    """根据 IP 粗略判断城市。

    本机/内网地址统一标记为「本地」，公网地址暂无离线库，
    先记为「未知」，后续可接入 IP 归属地服务。
    """
    if not ip:
        return '未知'
    if ip in ('127.0.0.1', '::1') or ip.startswith('192.168.') \
            or ip.startswith('10.') or ip.startswith('172.'):
        return '本地'
    return '未知'


def _do_register():
    """注册处理：校验并写入完整的用户资料字段"""
    f = request.form
    username = (f.get('username') or '').strip()
    email = (f.get('email') or '').strip()
    phone = (f.get('phone') or '').strip()
    nickname = (f.get('nickname') or '').strip()
    password = f.get('password', '')
    password2 = f.get('password2', '')
    real_name = (f.get('real_name') or '').strip()
    gender = (f.get('gender') or 'secret').strip()
    birthday = (f.get('birthday') or '').strip()
    province = (f.get('province') or '').strip()
    city = (f.get('city') or '').strip()
    remark = (f.get('remark') or '').strip()

    def back(msg):
        """校验失败：回填用户已填内容，并停留在注册标签页"""
        flash(msg, 'error')
        return render_template('login.html', active_tab='register',
                               today=datetime.now().strftime('%Y-%m-%d'),
                               form_province=province, form_city=city,
                               form_username=username, form_email=email,
                               form_phone=phone, form_nickname=nickname)

    # ---------- 后端校验（前端校验可被绕过，必须再校验一次）----------
    if not re.fullmatch(r'[\u4e00-\u9fa5A-Za-z0-9_]{2,20}', username):
        return back('用户名需为 2-20 位中文、字母、数字或下划线')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
        return back('请输入有效的邮箱地址')
    if phone and not re.fullmatch(r'1[3-9]\d{9}', phone):
        return back('请输入有效的 11 位手机号')
    if len(password) < 8 or not re.search(r'[A-Za-z]', password) \
            or not re.search(r'\d', password):
        return back('密码至少 8 位，且需同时包含字母和数字')
    if password != password2:
        return back('两次输入的密码不一致')
    if gender not in ('male', 'female', 'secret'):
        gender = 'secret'
    if not f.get('agree'):
        return back('请先阅读并同意用户服务协议和隐私政策')

    db = get_db_connection()

    # 唯一性检查（比直接 INSERT 再捕获异常，能给用户更明确的提示）
    if db.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
        return back('该用户名已被占用，请更换')
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        return back('该邮箱已被注册')
    if phone and db.execute("SELECT 1 FROM users WHERE phone = ?", (phone,)).fetchone():
        return back('该手机号已被注册')

    hashed_password = generate_password_hash(password)

    try:
        cur = db.execute(
            """INSERT INTO users
               (username, nickname, email, phone, password_hash,
                real_name, gender, birthday, province, city, remark,
                status, avatar, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, datetime('now'), datetime('now'))""",
            (username, nickname or username, email, phone or None, hashed_password,
             real_name or None, gender, birthday or None, province or None,
             city or None, remark or None, 'img/default_avatar.png')
        )
        new_uid = cur.lastrowid

        # 同步写入 user_info（首页搜索 / 后台用户列表使用），保持两表一致
        try:
            db.execute(
                "INSERT OR IGNORE INTO user_info "
                "(username, email, user_id, nickname, status, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, 1, datetime('now'), datetime('now'))",
                (username, email, new_uid, nickname or username)
            )
        except sqlite3.OperationalError:
            db.execute("INSERT OR IGNORE INTO user_info (username, email) VALUES (?, ?)",
                       (username, email))

        db.commit()
        flash('注册成功！请使用该账号登录', 'success')
        return redirect(url_for('login'))
    except sqlite3.IntegrityError as e:
        db.rollback()
        msg = str(e).lower()
        if 'username' in msg:
            flash('用户名已存在', 'error')
        elif 'email' in msg:
            flash('邮箱已被注册', 'error')
        elif 'phone' in msg:
            flash('手机号已被注册', 'error')
        else:
            flash('注册失败，请重试', 'error')
        return render_template('login.html', active_tab='register',
                               today=datetime.now().strftime('%Y-%m-%d'),
                               form_province=province, form_city=city)
    except Exception:
        db.rollback()
        flash('注册时发生错误，请重试', 'error')
        return render_template('login.html', active_tab='register',
                               today=datetime.now().strftime('%Y-%m-%d'))

# 登出路由
@app.route('/logout')
def logout():
    session.clear()
    flash('已成功登出', 'info')
    return redirect(url_for('index'))


# ==========================================================
# 个人资料：查看 / 修改（含用户名修改）
# ==========================================================
@app.route('/profile')
@login_required
def profile():
    """个人资料页"""
    db = get_db_connection()
    u = db.execute(
        "SELECT id, username, nickname, email, phone, real_name, gender, birthday, "
        "avatar, province, city, remark, is_admin, status, created_at, "
        "last_login_at, last_login_ip, login_count "
        "FROM users WHERE id = ?", (session['user_id'],)
    ).fetchone()
    if not u:
        session.clear()
        flash('账号不存在，请重新登录', 'error')
        return redirect(url_for('login'))

    # 该用户的登录记录（最近 10 条）
    records = db.execute(
        "SELECT login_city, login_time, ip_address FROM login_records "
        "WHERE user_id = ? ORDER BY login_time DESC LIMIT 10",
        (session['user_id'],)
    ).fetchall()

    return render_template('profile.html', user=u, records=records,
                           today=datetime.now().strftime('%Y-%m-%d'))


@app.route('/profile/update', methods=['POST'])
@login_required
def profile_update():
    """更新个人资料（用户名可修改）"""
    f = request.form
    db = get_db_connection()
    uid = session['user_id']

    username = (f.get('username') or '').strip()
    nickname = (f.get('nickname') or '').strip()
    email = (f.get('email') or '').strip()
    phone = (f.get('phone') or '').strip()
    real_name = (f.get('real_name') or '').strip()
    gender = (f.get('gender') or 'secret').strip()
    birthday = (f.get('birthday') or '').strip()
    province = (f.get('province') or '').strip()
    city = (f.get('city') or '').strip()
    remark = (f.get('remark') or '').strip()

    def fail(msg):
        flash(msg, 'error')
        return redirect(url_for('profile'))

    # ---- 校验 ----
    if not re.fullmatch(r'[\u4e00-\u9fa5A-Za-z0-9_]{2,20}', username):
        return fail('用户名需为 2-20 位中文、字母、数字或下划线')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
        return fail('请输入有效的邮箱地址')
    if phone and not re.fullmatch(r'1[3-9]\d{9}', phone):
        return fail('请输入有效的 11 位手机号')
    if gender not in ('male', 'female', 'secret'):
        gender = 'secret'

    # ---- 唯一性检查（排除自己）----
    row = db.execute("SELECT id FROM users WHERE username = ? AND id <> ?",
                     (username, uid)).fetchone()
    if row:
        return fail('该用户名已被占用，请更换')
    row = db.execute("SELECT id FROM users WHERE email = ? AND id <> ?",
                     (email, uid)).fetchone()
    if row:
        return fail('该邮箱已被其他账号使用')
    if phone:
        row = db.execute("SELECT id FROM users WHERE phone = ? AND id <> ?",
                         (phone, uid)).fetchone()
        if row:
            return fail('该手机号已被其他账号使用')

    try:
        db.execute(
            """UPDATE users SET
                 username = ?, nickname = ?, email = ?, phone = ?,
                 real_name = ?, gender = ?, birthday = ?, province = ?,
                 city = ?, remark = ?, updated_at = datetime('now')
               WHERE id = ?""",
            (username, nickname or username, email, phone or None,
             real_name or None, gender, birthday or None,
             province or None, city or None, remark or None, uid)
        )
        # 同步更新 user_info（保持两表一致）
        try:
            db.execute(
                "UPDATE user_info SET username = ?, email = ?, nickname = ?, "
                "updated_at = datetime('now') WHERE user_id = ?",
                (username, email, nickname or username, uid)
            )
        except sqlite3.OperationalError:
            db.execute("UPDATE user_info SET username = ?, email = ? WHERE username = ?",
                       (username, email, session.get('username')))
        db.commit()
    except sqlite3.IntegrityError as e:
        db.rollback()
        msg = str(e).lower()
        if 'username' in msg:
            return fail('该用户名已被占用')
        if 'email' in msg:
            return fail('该邮箱已被注册')
        if 'phone' in msg:
            return fail('该手机号已被注册')
        return fail('保存失败，请重试')

    # 同步 session，页头显示随之更新
    session['username'] = username
    session['email'] = email
    session['nickname'] = nickname or username
    flash('资料已保存', 'success')
    return redirect(url_for('profile'))


@app.route('/profile/password', methods=['POST'])
@login_required
def profile_password():
    """修改密码"""
    old = request.form.get('old_password', '')
    new = request.form.get('new_password', '')
    new2 = request.form.get('new_password2', '')
    db = get_db_connection()
    u = db.execute("SELECT password_hash FROM users WHERE id = ?",
                   (session['user_id'],)).fetchone()
    if not u or not check_password_hash(u['password_hash'], old):
        flash('原密码不正确', 'error')
        return redirect(url_for('profile'))
    if len(new) < 8 or not re.search(r'[A-Za-z]', new) or not re.search(r'\d', new):
        flash('新密码至少 8 位，且需同时包含字母和数字', 'error')
        return redirect(url_for('profile'))
    if new != new2:
        flash('两次输入的新密码不一致', 'error')
        return redirect(url_for('profile'))

    db.execute("UPDATE users SET password_hash = ?, updated_at = datetime('now') "
               "WHERE id = ?", (generate_password_hash(new), session['user_id']))
    db.commit()
    flash('密码修改成功，请重新登录', 'success')
    session.clear()
    return redirect(url_for('login'))

# 新首页路由
@app.route('/new_home')
def new_home():
    return render_template('new_home.html')

# 关于我们页面路由
@app.route('/about')
def about():
    return render_template('about.html')

# 帮助中心页面路由
@app.route('/help')
def help():
    return render_template('help.html')

# 联系我们页面路由
@app.route('/contact')
def contact():
    return render_template('contact.html')

# 服务条款页面路由
@app.route('/terms')
def terms():
    return render_template('terms.html')

# 设置管理员账号的函数（可以在Python shell中调用或添加路由）
def set_admin(username=None, email=None, password=None):
    """设置管理员账号
    用法：
    - 通过参数设置：set_admin(username='admin', email='admin@example.com', password='admin123')
    - 设置已存在的用户为管理员：set_admin(username='existing_user')
    """
    db = get_db_connection()
    
    if username and password and email:
        # 创建新的管理员账号
        hashed_password = generate_password_hash(password)
        try:
            db.execute("""
                INSERT INTO users (username, email, password_hash, is_admin) 
                VALUES (?, ?, ?, 1)
            """, (username, email, hashed_password))
            db.commit()
            return f'管理员账号 {username} 创建成功！'
        except sqlite3.IntegrityError:
            # 用户已存在，更新为管理员
            db.execute("UPDATE users SET is_admin = 1 WHERE username = ? OR email = ?", 
                      (username, username))
            db.commit()
            return f'用户 {username} 已设置为管理员！'
    elif username:
        # 将已存在的用户设置为管理员
        cursor = db.execute("UPDATE users SET is_admin = 1 WHERE username = ? OR email = ?", 
                            (username, username))
        db.commit()
        if getattr(cursor, 'rowcount', 0) > 0:
            return f'用户 {username} 已设置为管理员！'
        else:
            return f'用户 {username} 不存在！'
    else:
        return '请提供用户名、邮箱和密码来创建管理员账号'

# 设置管理员的路由（方便通过网页设置，建议设置后删除或添加权限保护）
@app.route('/setup_admin', methods=['GET', 'POST'])
def setup_admin():
    """设置管理员账号页面（开发/测试用）"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not email or not password:
            flash('请填写完整信息', 'error')
            return render_template('setup_admin.html')
        
        result = set_admin(username, email, password)
        flash(result, 'success')
        return redirect(url_for('login'))
    
    return render_template('setup_admin.html')

# 后端管理页面路由
@app.route('/admin')
@admin_required
def admin():
    # 分页参数：两张表独立分页
    per_page = 20
    try:
        p_users = int(request.args.get('p_users', 1))
        if p_users < 1:
            p_users = 1
    except Exception:
        p_users = 1
    try:
        p_regs = int(request.args.get('p_regs', 1))
        if p_regs < 1:
            p_regs = 1
    except Exception:
        p_regs = 1

    users = get_all_users(limit=per_page, page=p_users)
    registered_users = get_all_registered_users(limit=per_page, page=p_regs)
    total_users_info = get_user_info_count()
    total_registered = get_users_count()
    total_pages_users = max(1, (total_users_info + per_page - 1) // per_page)
    total_pages_regs = max(1, (total_registered + per_page - 1) // per_page)
    
    # 获取登录统计信息
    db = get_db_connection()
    login_stats = db.execute('''
        SELECT 
            u.username,
            lr.login_city,
            COUNT(*) as login_count,
            MAX(lr.login_time) as last_login
        FROM users u
        LEFT JOIN login_records lr ON u.id = lr.user_id
        GROUP BY u.id, u.username, lr.login_city
        ORDER BY login_count DESC
        LIMIT 20
    ''').fetchall()
    
    # 额外统计信息，供后台页面展示
    # 注意：此前 total_users 与 total_registered 都取自 users 表计数，导致概览里
    # 两张卡片显示同一个数字。这里改为分别对应两张真实表。
    total_user_info = total_users_info      # user_info 表行数
    total_registered = get_users_count()    # users 表行数
    last_login_row = db.execute('SELECT MAX(login_time) as last_login FROM login_records').fetchone()
    last_login = last_login_row['last_login'] if last_login_row else None
    total_logins = db.execute('SELECT COUNT(*) FROM login_records').fetchone()[0]
    return render_template('backend_admin.html',
                         users=users,
                         registered_users=registered_users,
                         login_stats=login_stats,
                         p_users=p_users,
                         p_regs=p_regs,
                         total_pages_users=total_pages_users,
                         total_pages_regs=total_pages_regs,
                         total_user_info=total_user_info,
                         total_registered=total_registered,
                         total_logins=total_logins,
                         last_login=last_login)

def _zero_filled_series(rows, days, end=None):
    """把按天分组的结果补成连续日期序列（缺失日期填 0）。

    rows:  [{'date': 'YYYY-MM-DD', 'count': n}, ...]
    days:  需要展示的天数（含今天）
    这样图表不会因为某天没有数据而错位。
    """
    from datetime import timedelta
    end = end or datetime.now()
    got = {r['date']: r['count'] for r in rows}
    out = []
    for i in range(days - 1, -1, -1):
        d = (end - timedelta(days=i)).strftime('%Y-%m-%d')
        out.append({'date': d, 'count': got.get(d, 0)})
    return out


def _human_size(num_bytes):
    """字节数转可读大小"""
    for unit in ('B', 'KB', 'MB', 'GB'):
        if num_bytes < 1024:
            return f'{num_bytes:.1f} {unit}'
        num_bytes /= 1024
    return f'{num_bytes:.1f} TB'


def _human_duration(delta):
    """时间差转「x天x小时x分」"""
    total = int(delta.total_seconds())
    d, rem = divmod(total, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    if d:
        return f'{d} 天 {h} 小时'
    if h:
        return f'{h} 小时 {m} 分'
    if m:
        return f'{m} 分 {s} 秒'
    return f'{s} 秒'


# 新仪表盘页面
@app.route('/dashboard')
@admin_required
def dashboard():
    db = get_db_connection()

    # ---------- 核心指标 ----------
    total_users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_user_info = get_user_info_count()

    last_login_row = db.execute(
        "SELECT MAX(login_time) AS last_login FROM login_records").fetchone()
    last_login = last_login_row['last_login'] if last_login_row else None

    active_users = db.execute(
        "SELECT COUNT(DISTINCT user_id) FROM login_records "
        "WHERE login_time >= datetime('now','-30 days')").fetchone()[0]

    today_logins = db.execute(
        "SELECT COUNT(*) FROM login_records WHERE date(login_time) = date('now')").fetchone()[0]

    week_logins = db.execute(
        "SELECT COUNT(*) FROM login_records "
        "WHERE login_time >= datetime('now','-6 days')").fetchone()[0]

    week_new_users = db.execute(
        "SELECT COUNT(*) FROM users WHERE created_at >= date('now','-6 day')").fetchone()[0]

    disabled_users = db.execute(
        "SELECT COUNT(*) FROM users WHERE status = 0").fetchone()[0]

    total_logins = db.execute("SELECT COUNT(*) FROM login_records").fetchone()[0]

    # ---------- 用户类型分布 ----------
    admin_users = db.execute(
        "SELECT COUNT(*) FROM users WHERE is_admin = 1").fetchone()[0]
    normal_users = total_users - admin_users
    normal_user_percentage = round(normal_users / total_users * 100, 1) if total_users else 0
    admin_user_percentage = round(admin_users / total_users * 100, 1) if total_users else 0
    active_rate = round(active_users / total_users * 100, 1) if total_users else 0

    # ---------- 城市分布（前 6）----------
    city_rows = db.execute(
        "SELECT COALESCE(login_city,'未知') AS city, COUNT(*) AS count "
        "FROM login_records GROUP BY login_city ORDER BY count DESC LIMIT 6"
    ).fetchall()
    city_stats_raw = [{'city': r['city'], 'count': r['count']} for r in city_rows]
    max_city_count = max((r['count'] for r in city_stats_raw), default=1)
    city_stats = compute_city_chart(city_stats_raw, max_city_count)

    # ---------- 近 7 天登录趋势（补零）----------
    rows = db.execute(
        "SELECT date(login_time) AS date, COUNT(*) AS count FROM login_records "
        "WHERE login_time >= datetime('now','-6 days') GROUP BY date ORDER BY date"
    ).fetchall()
    daily_logins = _zero_filled_series([dict(r) for r in rows], 7)
    daily_max = max((d['count'] for d in daily_logins), default=0)

    # ---------- 近 14 天新增用户（补零）----------
    rows = db.execute(
        "SELECT date(created_at) AS date, COUNT(*) AS count FROM users "
        "WHERE created_at >= date('now','-13 day') GROUP BY date ORDER BY date"
    ).fetchall()
    daily_user_growth = _zero_filled_series([dict(r) for r in rows], 14)
    daily_user_growth_max = max((d['count'] for d in daily_user_growth), default=0)

    # ---------- 登录方式分布（真实数据，替代原来的假「场景使用」）----------
    type_rows = db.execute(
        "SELECT COALESCE(NULLIF(login_type,''),'unknown') AS t, COUNT(*) AS c "
        "FROM login_records GROUP BY t ORDER BY c DESC"
    ).fetchall()
    type_label = {'username': '用户名', 'email': '邮箱', 'phone': '手机号',
                  'password': '用户名', 'unknown': '未记录'}
    login_types = []
    for r in type_rows:
        pct = round(r['c'] / total_logins * 100, 1) if total_logins else 0
        login_types.append({
            'key': r['t'],
            'name': type_label.get(r['t'], r['t']),
            'count': r['c'],
            'percent': pct,
        })
    # 合并同义项（password 与 username 显示名相同）
    merged = {}
    for it in login_types:
        k = it['name']
        if k in merged:
            merged[k]['count'] += it['count']
            merged[k]['percent'] = round(merged[k]['percent'] + it['percent'], 1)
        else:
            merged[k] = dict(it)
    login_types = sorted(merged.values(), key=lambda x: x['count'], reverse=True)

    # ---------- 最近注册用户 ----------
    recent_users = db.execute(
        "SELECT username, nickname, email, created_at, is_admin "
        "FROM users ORDER BY id DESC LIMIT 5"
    ).fetchall()

    # ---------- 最近登录记录 ----------
    login_type_label = {'username': '用户名', 'email': '邮箱', 'phone': '手机号',
                        'password': '用户名', 'unknown': '未记录', '': '未记录'}
    recent_logins = []
    for r in db.execute(
            "SELECT u.username, u.nickname, lr.login_time, lr.login_city, "
            "       lr.ip_address, lr.login_type "
            "FROM login_records lr JOIN users u ON u.id = lr.user_id "
            "ORDER BY lr.login_time DESC LIMIT 6"):
        d = dict(r)
        d['login_type_cn'] = login_type_label.get(d.get('login_type') or '', '未记录')
        recent_logins.append(d)

    # ---------- 系统信息（真实值，替代原来的假数据）----------
    db_size = os.path.getsize(DATABASE) if os.path.exists(DATABASE) else 0
    sys_info = {
        'db_size': _human_size(db_size),
        'uptime': _human_duration(datetime.now() - _APP_START),
        'server_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'python': platform.python_version(),
        'flask': __import__('flask').__version__,
        'platform': platform.system(),
        'users_rows': total_users,
        'records_rows': total_logins,
        'info_rows': total_user_info,
        'db_path': DATABASE,
    }

    # ---------- 系统通知（依据真实状态生成）----------
    notifications = []
    if last_login:
        notifications.append({
            'level': 'info', 'icon': 'fa-clock',
            'text': f'最近一次登录：{last_login}'
        })
    notifications.append({
        'level': 'success', 'icon': 'fa-database',
        'text': f'数据库连接正常（{_human_size(db_size)}，共 {total_users} 位用户）'
    })
    if week_new_users > 0:
        notifications.append({
            'level': 'success', 'icon': 'fa-user-plus',
            'text': f'近 7 天新增用户 {week_new_users} 位，登录 {week_logins} 次'
        })
    if disabled_users > 0:
        notifications.append({
            'level': 'warning', 'icon': 'fa-user-slash',
            'text': f'有 {disabled_users} 个账号处于禁用状态'
        })
    if total_user_info < total_users:
        notifications.append({
            'level': 'warning', 'icon': 'fa-circle-exclamation',
            'text': f'user_info 表 {total_user_info} 条，少于 users 的 {total_users} 条'
        })
    if not notifications:
        notifications.append({'level': 'info', 'icon': 'fa-circle-info', 'text': '暂无通知'})

    return render_template(
        'dashboard.html',
        total_users=total_users,
        total_user_info=total_user_info,
        last_login=last_login,
        active_users=active_users,
        active_rate=active_rate,
        today_logins=today_logins,
        week_logins=week_logins,
        week_new_users=week_new_users,
        disabled_users=disabled_users,
        total_logins=total_logins,
        admin_users=admin_users,
        normal_users=normal_users,
        normal_user_percentage=normal_user_percentage,
        admin_user_percentage=admin_user_percentage,
        city_stats=city_stats,
        max_city_count=max_city_count,
        daily_logins=daily_logins,
        daily_max=daily_max,
        daily_user_growth=daily_user_growth,
        daily_user_growth_max=daily_user_growth_max,
        login_types=login_types,
        recent_users=recent_users,
        recent_logins=recent_logins,
        sys_info=sys_info,
        notifications=notifications,
    )

# 新路由
@app.route('/ask_ai', methods=['POST'])
def ask_ai():
    import time
    start_time = time.time()
    print(f"[AI] 收到请求: {request.json}")
    
    data = request.json
    question = (data.get('question') or '').strip()
    if not question:
        return jsonify({'answer': '请输入您的问题'})
    
    try:
        # 直接调用ask_openai，让它处理Dify和DeepSeek的切换
        answer = ask_openai(question)
        print(f"[AI] 调用成功，耗时: {time.time() - start_time:.2f}秒")
        return jsonify({'answer': answer})
    except Exception as e:
        print(f"[AI] 路由出错: {e}")
        return jsonify({'answer': f'服务出错：{e!s}'})

# 基础场景页面路由
@app.route('/base_scene')
def base_scene():
    return render_template('base_scene.html')

# 城市场景页面路由
@app.route('/city_scene')
def city_scene():
    return render_template('city_scene.html')

# 自然场景页面路由
@app.route('/nature_scene')
def nature_scene():
    return render_template('nature_scene.html')

# 太空场景页面路由
@app.route('/space_scene')
def space_scene():
    return render_template('space_scene.html')

# API路由：获取用户数量
@app.route('/api/user_count')
def user_count():
    db = get_db_connection()
    cursor = db.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]
    return jsonify({'user_count': count})

# 添加用户后端路由
@app.route('/admin/add_user', methods=['GET', 'POST'])
@admin_required
def add_user():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        is_admin = request.form.get('is_admin', '0') == '1'
        
        if not username or not email or not password:
            flash('用户名、邮箱和密码不能为空', 'error')
            return redirect(url_for('add_user'))
        
        db = get_db_connection()
        hashed_password = generate_password_hash(password)
        try:
            db.execute("INSERT INTO users (username, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
                      (username, email, hashed_password, 1 if is_admin else 0))
            db.commit()
            flash('用户添加成功', 'success')
            return redirect(url_for('admin'))
        except sqlite3.IntegrityError as e:
            if 'username' in str(e).lower():
                flash('用户名已存在', 'error')
            elif 'email' in str(e).lower():
                flash('邮箱已被注册', 'error')
            else:
                flash('添加失败，请重试', 'error')
            return redirect(url_for('add_user'))
    return render_template('add_user.html')

# 编辑用户后端路由
@app.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    db = get_db_connection()
    user = db.execute("SELECT id, username, email, is_admin FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        flash('用户不存在', 'error')
        return redirect(url_for('admin'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        is_admin = request.form.get('is_admin', '0') == '1'
        
        if not username or not email:
            flash('用户名和邮箱不能为空', 'error')
            return redirect(url_for('edit_user', user_id=user_id))
        
        try:
            if password:
                hashed_password = generate_password_hash(password)
                db.execute("UPDATE users SET username = ?, email = ?, password_hash = ?, is_admin = ? WHERE id = ?",
                          (username, email, hashed_password, 1 if is_admin else 0, user_id))
            else:
                db.execute("UPDATE users SET username = ?, email = ?, is_admin = ? WHERE id = ?",
                          (username, email, 1 if is_admin else 0, user_id))
            db.commit()
            flash('用户编辑成功', 'success')
            return redirect(url_for('admin'))
        except sqlite3.IntegrityError as e:
            if 'username' in str(e).lower():
                flash('用户名已存在', 'error')
            elif 'email' in str(e).lower():
                flash('邮箱已被注册', 'error')
            else:
                flash('编辑失败，请重试', 'error')
            return redirect(url_for('edit_user', user_id=user_id))
    return render_template('edit_user.html', user=user)

# 删除用户后端路由
@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    # 防止删除自己
    if session.get('user_id') == user_id:
        flash('不能删除自己的账户', 'error')
        return redirect(url_for('admin'))
    
    db = get_db_connection()
    # 先删除相关的登录记录
    db.execute("DELETE FROM login_records WHERE user_id = ?", (user_id,))
    # 再删除用户
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    flash('用户已删除', 'success')
    return redirect(url_for('admin'))

# 错误处理
@app.errorhandler(404)
def not_found(error):
    # 检查是否是静态文件请求（favicon、静态资源等）
    path = request.path
    
    # 静态文件404或favicon404不显示错误消息，直接返回404
    if path.startswith('/static/') or path == '/favicon.ico' or path == '/favicon':
        return 'Not Found', 404
    
    # 如果是从首页重定向回来的，不显示错误消息（避免重复提示）
    if request.referrer and (request.referrer.endswith('/') or 'index' in request.referrer):
        return redirect(url_for('index'))
    
    # 只有页面路由404时才显示错误消息并重定向
    flash('页面未找到', 'error')
    return redirect(url_for('index')), 404

@app.errorhandler(500)
def internal_error(error):
    flash('服务器内部错误，请稍后再试', 'error')
    return redirect(url_for('index')), 500

# 在 app.py 中添加（如果还没有）
@app.route('/manifest.json')
def manifest():
    return app.send_static_file('manifest.json')

@app.route('/sw.js')
def service_worker():
    return app.send_static_file('sw.js'), 200, {'Content-Type': 'application/javascript'}



# 启动应用
if __name__ == '__main__':
    import sys
    # --seed 参数：首次部署或需要演示数据时执行 seed_data.sql
    #   python app.py --seed
    SEED = '--seed' in sys.argv
    init_db(seed=SEED)  # 结构来自 schema.sql，数据来自 seed_data.sql
    
    # 获取本机IP地址，方便手机访问
    import socket
    try:
        # 创建一个UDP socket来获取本机IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # 连接到公共DNS服务器
        local_ip = s.getsockname()[0]
        s.close()
        print("\n" + "="*50)
        print("沉浸式智能体验系统已启动！")
        print("="*50)
        print(f"手机访问地址: http://{local_ip}:5000")
        print(f"本地访问地址: http://localhost:5000")
        print("="*50)
        print("提示：确保手机和电脑连接在同一WiFi或手机热点")
        print("="*50 + "\n")
    except Exception as e:
        print(f"\n无法自动获取IP地址: {e}")
        print("请手动查看IP地址：")
        print("   Windows: 在CMD中输入 ipconfig")
        print("   Mac/Linux: 在终端中输入 ifconfig\n")
    
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)
