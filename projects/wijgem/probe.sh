#!/data/data/com.termux/files/usr/bin/bash
set -eu
umask 077
mkdir -p "$HOME/WijGem"
if command -v rish >/dev/null && rish -c 'id' >/dev/null 2>&1; then
 rish -c 'dumpsys media.camera' > "$HOME/WijGem/camera.txt"
elif command -v adb >/dev/null; then
 adb shell dumpsys media.camera > "$HOME/WijGem/camera.txt"
else
 echo 'No shell bridge available'; exit 1
fi
grep -iE 'availableCapabilities|minimumFocusDistance|exposureTimeRange|sensitivityRange|flash.info.available|camera ID' "$HOME/WijGem/camera.txt" | head -100 || true
echo "Local report: $HOME/WijGem/camera.txt"
