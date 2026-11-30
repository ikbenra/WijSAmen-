#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
source "$HOME/WijDev/env.sh"
cd "$HOME/WijGem/android"
mkdir -p src build
cp src/MainActivity.java build/MainActivity.previous.java
curl -fsSL https://raw.githubusercontent.com/ikbenra/WijSAmen-/8254e79687679ec4d1a2b07c7467bb14cf53c5fd/projects/wijgem/android/MainActivity.java -o src/MainActivity.java
mkdir -p build/v02/classes build/v02/dex
B=build/v02
javac -source 8 -target 8 -classpath "$WIJ_ANDROID_JAR" -d "$B/classes" src/MainActivity.java
d8 --min-api 23 --lib "$WIJ_ANDROID_JAR" --output "$B/dex" $(find "$B/classes" -name '*.class')
aapt2 link -I "$WIJ_ANDROID_JAR" --manifest AndroidManifest.xml -o "$B/unsigned.apk"
python - <<'PY'
import zipfile
with zipfile.ZipFile("build/v02/unsigned.apk","a") as z:
    z.write("build/v02/dex/classes.dex","classes.dex",compress_type=zipfile.ZIP_DEFLATED)
PY
apksigner sign --ks "$HOME/WijDev/debug.keystore" --ks-key-alias wijdev --ks-pass pass:android --key-pass pass:android --out "$B/WijGem.apk" "$B/unsigned.apk"
apksigner verify "$B/WijGem.apk"
echo "=== APK VERIFIED ==="
adb install -r "$B/WijGem.apk"
adb shell am start -n org.wijsamen.wijgem/.MainActivity
