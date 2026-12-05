#!/data/data/com.termux/files/usr/bin/bash
# 停止「虚拟全息系统」服务
pkill -f "python app.py" >/dev/null 2>&1
termux-wake-unlock >/dev/null 2>&1
echo "服务已停止"
sleep 1
