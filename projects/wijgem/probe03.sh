#!/data/data/com.termux/files/usr/bin/bash
set -eu
echo '=== PUBLIC CAMERA IDS ==='
if command -v termux-camera-info >/dev/null; then
 timeout 20 termux-camera-info || echo 'Termux API unavailable or timed out'
fi
echo '=== PYTHON MODULES ==='
python - <<'PY'
import importlib.util
for m in ('numpy','cv2','PIL','rawpy'):
 print(m, bool(importlib.util.find_spec(m)))
PY
echo '=== ANDROID BUILD TOOLS ==='
for x in aapt aapt2 d8 apksigner gradle; do
 command -v "$x" || echo "$x missing"
done
echo "ANDROID_HOME=${ANDROID_HOME:-unset}"
echo '=== CAMERA DEVICE HEADERS ==='
grep -iE '^[[:space:]]*(Camera ID|Camera device|Device [0-9]+|Camera [0-9]+)' "$HOME/WijGem/camera.txt" | head -60 || true
