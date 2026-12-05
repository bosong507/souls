"""生产环境 WSGI 入口（Gunicorn / uWSGI / Docker 部署使用）。

开发时仍用 `python app.py`；部署到服务器时用：

    gunicorn -b 0.0.0.0:$PORT --preload -w 2 --threads 4 --timeout 120 wsgi:app

说明：
- 首次启动自动建表（schema.sql 可重复执行）；
- SEED_ON_START=1（默认）会一并写入演示数据。seed_data.sql 本身幂等，
  重复执行不会产生重复记录，所以容器重启后数据依然可用；
- 若不想在线上暴露演示账号，把 SEED_ON_START 设为 0。
"""
import os

from app import app, init_db  # noqa: F401  (app 供 gunicorn 使用)

_SEED = os.environ.get('SEED_ON_START', '1').strip().lower() in ('1', 'true', 'yes', 'on')
init_db(seed=_SEED)


if __name__ == '__main__':
    # 本地验证生产入口用：python wsgi.py
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
