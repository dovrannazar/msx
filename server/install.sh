#!/bin/sh
# Installs Family Workout for the TV as a small service on Debian.
#   sudo sh install.sh          uses port 8099
#   sudo sh install.sh 8123     uses another port
#   sudo sh install.sh remove   takes it all away again
set -eu
DIR=/opt/family-workout UNIT=/etc/systemd/system/family-workout.service
[ "$(id -u)" = 0 ] || { echo "Please run this with sudo."; exit 1; }
if [ "${1:-}" = remove ]; then
  systemctl disable --now family-workout 2>/dev/null || true
  rm -f "$UNIT" && rm -rf "$DIR" && systemctl daemon-reload
  echo "Family Workout was removed."; exit 0
fi
PORT=${1:-8099}
case $PORT in *[!0-9]*|'') echo "The port must be a number."; exit 1;; esac
[ "$PORT" -ge 1024 ] && [ "$PORT" -le 65535 ] || { echo "Choose a port from 1024 to 65535."; exit 1; }
command -v python3 >/dev/null || { echo "Python is missing. Run: sudo apt install python3"; exit 1; }
cd "$(dirname "$0")"
# In the GitHub repository the app sits one folder up.
APP=app; [ -d app ] || APP=../app
[ -f "$APP/index.html" ] || { echo "The app files are missing next to this script."; exit 1; }
systemctl stop family-workout 2>/dev/null || true
python3 -c "import socket,sys; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('', int(sys.argv[1])))" "$PORT" 2>/dev/null || { echo "Port $PORT is already in use. Try: sudo sh install.sh 8123"; exit 1; }
mkdir -p "$DIR/app"
cp serve.py "$DIR/" && cp "$APP"/* "$DIR/app/" && chmod -R a+rX "$DIR"
cat > "$UNIT" <<U
[Unit]
Description=Family Workout for the TV
After=network.target

[Service]
ExecStart=/usr/bin/env python3 -B $DIR/serve.py $PORT
Restart=always
DynamicUser=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
NoNewPrivileges=yes

[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload
systemctl enable family-workout 2>/dev/null
systemctl restart family-workout
sleep 1
systemctl is-active --quiet family-workout || { echo "It did not start. See: journalctl -u family-workout"; exit 1; }
echo "Family Workout is running. In Media Station X, type this server's address with :$PORT and leave the security lock off:"
for a in $(hostname -I); do case $a in *:*) ;; *) echo "  $a:$PORT";; esac; done
echo "If the TV can't reach it, the firewall may be blocking port $PORT."
