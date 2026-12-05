#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
# 一键启动「虚拟全息系统」（Termux:Widget 桌面图标）
# 逻辑：服务未运行则后台启动并等待就绪，然后打开 PWA App
# ============================================================
cd "$HOME/house" || exit 1

WEBAPP="org.chromium.webapk.a696989db22d27203_v2"
WEBAPP_ACT="org.chromium.webapk.shell_apk.h2o.H2OOpaqueMainActivity"
URL="http://127.0.0.1:5000/"

open_app() {
    if pm list packages 2>/dev/null | grep -q "$WEBAPP"; then
        am start -n "$WEBAPP/$WEBAPP_ACT" >/dev/null 2>&1 && return 0
        monkey -p "$WEBAPP" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1 && return 0
    fi
    am start -a android.intent.action.VIEW -d "$URL" >/dev/null 2>&1
    return 0
}

# 服务已在运行 → 直接打开 App
if curl -s -m 2 -o /dev/null "$URL"; then
    open_app
    exit 0
fi

# 未运行 → 取唤醒锁 + 后台启动
termux-wake-lock
nohup python app.py > "$HOME/house.log" 2>&1 &

# 等待服务真正可用（最多 20 秒），避免白屏
i=0
while [ "$i" -lt 20 ]; do
    if curl -s -m 1 -o /dev/null "$URL"; then
        break
    fi
    sleep 1
    i=$((i + 1))
done

open_app
exit 0
