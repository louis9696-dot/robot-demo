#!/bin/zsh
pkill -f "/path/to/robot_v2_demo/remote_switch.py" 2>/dev/null || true
sleep 1
export BOT_CTRL_TOKEN="akhkin96"
export BOT_CTRL_PORT="9607"
nohup python3 -u /path/to/robot_v2_demo/remote_switch.py >/tmp/remote_switch.log 2>&1 &
sleep 1
lsof -iTCP:9607 -sTCP:LISTEN && tail -n 5 /tmp/remote_switch.log
