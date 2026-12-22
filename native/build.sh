#!/bin/bash
set -e
cd "$(dirname "$0")"
npm init -y > /dev/null
npm install --no-audit --no-fund @capacitor/core@8 @capacitor/cli@8 @capacitor/android@8 @capacitor/local-notifications@8 @capgo/capacitor-health@8 @capacitor-community/text-to-speech@8 @capacitor/filesystem@8 @capacitor/haptics@8 @capacitor/share@8
mkdir -p www
cp -r ../index.html ../foods.js ../fooddb.js ../vendor ../manifest.webmanifest ../icon-192.png ../icon-512.png ../privacypolicy.html ../img ../anim ../fonts www/
npx cap add android
sed -i 's/minSdkVersion = [0-9]*/minSdkVersion = 26/' android/variables.gradle
grep -n 'SdkVersion' android/variables.gradle
npx cap sync android
M=android/app/src/main/AndroidManifest.xml
sed -i 's#<uses-permission android:name="android.permission.INTERNET" />#<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />\n    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />\n    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />#' $M
sed -i 's#<application#<uses-permission android:name="android.permission.CAMERA" />\n    <uses-feature android:name="android.hardware.camera" android:required="false" />\n    <application#' $M
sed -i 's#<application#<queries><intent><action android:name="android.intent.action.TTS_SERVICE" /></intent></queries>\n    <application#' $M
R=android/app/src/main/res
cp -r res/* $R/
# home screen widget + the bridge the app uses to feed it
J=android/app/src/main/java/com/muffiinmoose/recomp
cp java/*.java $J/
sed -i 's#</application>#    <receiver android:name=".RecompWidget" android:exported="false" android:label="Recomp today">\n            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>\n            <meta-data android:name="android.appwidget.provider" android:resource="@xml/recomp_widget_info" />\n        </receiver>\n        <receiver android:name=".StreakWidget" android:exported="false" android:label="Recomp streaks">\n            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>\n            <meta-data android:name="android.appwidget.provider" android:resource="@xml/streak_widget_info" />\n        </receiver>\n        <receiver android:name=".FastWidget" android:exported="false" android:label="Recomp fasting">\n            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>\n            <meta-data android:name="android.appwidget.provider" android:resource="@xml/fast_widget_info" />\n        </receiver>\n    </application>#' $M
grep -n "RecompWidget\|launchMode" $M
VC=$(( RUN_NUMBER + 10 ))
sed -i "s/versionCode 1$/versionCode $VC/; s/versionName \"1.0\"/versionName \"1.$VC\"/" android/app/build.gradle
printf '%s' "$SIGNING_KEY" > /tmp/pass.txt
if [ ! -f recomp.keystore.enc ]; then
  # first build: make the signing key once, keep only an encrypted copy in the repo
  keytool -genkeypair -keystore /tmp/recomp.keystore -alias recomp -keyalg RSA -keysize 2048 -validity 10000 -storepass:file /tmp/pass.txt -keypass:file /tmp/pass.txt -dname "CN=Recomp, O=Zach, C=US"
  openssl enc -aes-256-cbc -pbkdf2 -salt -in /tmp/recomp.keystore -out recomp.keystore.enc -pass file:/tmp/pass.txt
  git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  git add recomp.keystore.enc && git commit -m "Add encrypted app signing key" && git push
else
  openssl enc -d -aes-256-cbc -pbkdf2 -in recomp.keystore.enc -out /tmp/recomp.keystore -pass file:/tmp/pass.txt
fi
echo "== gradle build"; cd android
chmod +x gradlew
for t in 1 2 3; do ./gradlew assembleDebug --no-daemon --stacktrace && break; [ $t = 3 ] && exit 1; echo "Gradle failed (try $t), retrying in 90 s"; sleep 90; done
BT=$(ls -d $ANDROID_HOME/build-tools/* | sort -V | tail -1)
$BT/zipalign -f -p 4 app/build/outputs/apk/debug/app-debug.apk /tmp/aligned.apk
$BT/apksigner sign --ks /tmp/recomp.keystore --ks-key-alias recomp --ks-pass env:SIGNING_KEY --key-pass env:SIGNING_KEY --out ../../Recomp.apk /tmp/aligned.apk
$BT/apksigner verify ../../Recomp.apk
rm -f /tmp/pass.txt /tmp/recomp.keystore
