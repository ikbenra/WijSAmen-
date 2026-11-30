#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
source "$HOME/WijDev/env.sh"
cd "$HOME/WijGem/android"
mkdir -p src build
cp src/MainActivity.java build/MainActivity.pre031.java
curl -fsSL https://raw.githubusercontent.com/ikbenra/WijSAmen-/f131baf38b70bc62bae4532feeeacc110b6f9dcc/projects/wijgem/android/v0311/MainActivity.java -o src/MainActivity.java
mkdir -p build/v031/classes build/v031/dex
B=build/v031
javac -source 8 -target 8 -classpath "$WIJ_ANDROID_JAR" -d "$B/classes" src/MainActivity.java
d8 --min-api 23 --lib "$WIJ_ANDROID_JAR" --output "$B/dex" $(find "$B/classes" -name '*.class')
aapt2 link -I "$WIJ_ANDROID_JAR" --manifest AndroidManifest.xml -o "$B/unsigned.apk"
python - <<'PY'
import zipfile
with zipfile.ZipFile("build/v031/unsigned.apk","a") as z:
    z.write("build/v031/dex/classes.dex","classes.dex",compress_type=zipfile.ZIP_DEFLATED)
PY
apksigner sign --ks "$HOME/WijDev/debug.keystore" --ks-key-alias wijdev --ks-pass pass:android --key-pass pass:android --out "$B/WijGem.apk" "$B/unsigned.apk"
apksigner verify "$B/WijGem.apk"
echo "=== APK VERIFIED ==="
adb install -r "$B/WijGem.apk"
adb shell am start -n org.wijsamen.wijgem/.MainActivity
