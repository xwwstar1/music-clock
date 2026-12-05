#!/bin/bash
# 手工构建 APK（不依赖 Gradle）：需要 JDK 17 + Android SDK platform 34 / build-tools 34
# 用法：export JAVA_HOME=... ANDROID_HOME=... 后执行本脚本（在 android/ 的上级目录放好 res 与 assets）
set -e
BT=$ANDROID_HOME/build-tools/34.0.0
AJAR=$ANDROID_HOME/platforms/android-34/android.jar
export PATH=$JAVA_HOME/bin:$PATH

# 1) 编译资源并链接（assets 里放 index.html 和 bgm.mp3）
$BT/aapt2 compile --dir res -o res.zip
$BT/aapt2 link -o app-unsigned.apk -I $AJAR --manifest AndroidManifest.xml -A assets \
  --min-sdk-version 24 --target-sdk-version 34 res.zip

# 2) 编译 Java 并转 dex
mkdir -p classes dex
javac -source 8 -target 8 -bootclasspath $AJAR -d classes src/com/zyh/musicclock/MainActivity.java
$BT/d8 --lib $AJAR --output dex classes/com/zyh/musicclock/*.class
(cd dex && zip -q ../app-unsigned.apk classes.dex)

# 3) 对齐 + 签名（keystore 需自行用 keytool 生成，切勿提交到仓库）
$BT/zipalign -f 4 app-unsigned.apk app-aligned.apk
$BT/apksigner sign --ks musicclock.keystore --out meditation-clock.apk app-aligned.apk
$BT/apksigner verify meditation-clock.apk
echo "构建完成：meditation-clock.apk"
