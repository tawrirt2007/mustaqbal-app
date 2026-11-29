[app]

# معلومات التطبيق
title = مستقبل
package.name = mustaqbal
package.domain = com.mustaqbal.app
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf,sqlite3
source.exclude_dirs = tests,bin,venv,__pycache__,.git,.kivy,build,dist,.idea,.vscode
source.exclude_patterns = *.spec,*.md,README*,LICENSE*,.gitignore,*.pyc,*.pyo,*.pyd

# الإصدار
version = 1.2.0
version.code = 12

# الأيقونة والسبليسكرين
icon.filename = assets/icon.png
presplash.filename = assets/presplash.png
presplash.color = #050a10

# الأذونات المطلوبة
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,VIBRATE,WAKE_LOCK,RECEIVE_BOOT_COMPLETED,FOREGROUND_SERVICE,POST_NOTIFICATIONS,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# الميزات
android.features = android.hardware.location.gps,android.hardware.location.network

# المتطلبات (المكتبات)
requirements = python3,kivy==2.3.0,kivymd==1.2.0,requests==2.31.0,cryptography==41.0.7,arabic-reshaper==2.1.3,python-bidi==0.4.2,pytz==2023.3,plyer==2.1.0,jnius==1.6.0,android

# إعدادات البناء
android.api = 33
android.minapi = 21
android.sdk = 33
android.ndk = 25b
android.ndk_api = 21
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True
android.gradle_dependencies = androidx.appcompat:appcompat:1.6.1,com.google.android.material:material:1.11.0,androidx.core:core-ktx:1.12.0
android.enable_androidx = True
android.use_gradle = True
android.gradle_version = 8.1
android.kotlin_version = 1.9.0

# إعدادات التطبيق
android.app_name = مستقبل
android.package = com.mustaqbal.app
android.icon = assets/icon.png
android.theme = @style/AppTheme

# خدمة في الخلفية (للتذكيرات مستقبلاً)
# android.services =

# بناء Release (AAB للمتجر، APK للتثبيت المباشر)
android.release_artifact = aab
android.sign = True
android.keystore = mustaqbal.keystore
android.keystore_password = CHANGE_ME_IN_PRODUCTION
android.keyalias = mustaqbal
android.keypass = CHANGE_ME_IN_PRODUCTION

# تحسينات
android.unified_density = 320

# استبعاد ملفات غير ضرورية لتقليل الحجم
android.exclude_patterns = *.pyc,__pycache__,*.pyo,*.pyd,*.so,*.a,*.lib,*.dll,*.exe,*.msi,*.bat,*.cmd,*.ps1,*.sh,*.txt,*.md,*.rst,*.json,*.xml,*.yml,*.yaml,*.toml,*.ini,*.cfg,*.conf,*.config,*.properties,*.prop,*.prefs,*.preferences,*.settings,*.options

[buildozer]

log_level = 2
warn_on_root = 1

# إضافة plugins هنا إذا لزم الأمر
[plugins]