#!/data/data/com.termux/files/usr/bin/bash
# kullanim: bash tv_kur.sh [TV_IP]   (varsayilan 192.168.1.118)
TV=${1:-192.168.1.118}:5555
cd ~/emretv || exit 1
gh release download tv-latest -p "*.apk" -O /sdcard/Download/emretv-tv.apk --clobber || { echo "APK inmedi"; exit 1; }
for i in 1 2 3 4 5; do
  adb connect $TV 2>&1 | grep -q "connected" && break
  echo "TV bulunamadi ($i/5), 4 sn sonra tekrar..."; sleep 4
done
adb -s $TV install -r /sdcard/Download/emretv-tv.apk
