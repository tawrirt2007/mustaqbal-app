# 🌟 مستقبل (Mustaqbal) - نظام حياة ذكي متكامل | نسخة Kivy/Python

**تطبيق جوال أصلي (Native) للعرب: مالية إسلامية ذكية + مواقيت صلاة فلكية + أهداف وعادات + تنسيق عائلي + ذكاء اصطناعي محلي - كلها تعمل أوفلاين 100%، بدون خوادم، بخصوصية مطلقة، قابلة للبناء كـ APK/AAB عبر Buildozer.**

---

## ✨ لماذا "مستقبل" فريد من نوعه؟

| الميزة | التميز |
|----------|---------|
| **💰 مالية إسلامية ذكية** | يحسب الزكاة تلقائياً (نصاب فضة/ذهب)، يراقب معدل الادخار، يقارن بالدخل، تنبيهات للربا المشتبه |
| **🕌 مواقيت صلاة فلكية دقيقة** | خوارزمية Muslim World League المدمجة، لا تحتاج إنترنت، تحدد الموقع تلقائياً أو يدوياً، التاريخ الهجري |
| **🎯 أهداف مبنية على العلم** | تتبع التقدم، مواعيد نهائية، تصور بصري، تذكيرات ذكية |
| **🌿 عادات يومية إسلامية** | صلاة (5)، قرآن، ماء (8 أكواب)، مشي - مع سلسلة أيام (Streak) |
| **👥 تنسيق عائلي/فريق** | أعضاء بأدوار، حالة أونلاين، مشاركة أهداف، ميزانية مشتركة (قريباً) |
| **🤖 ذكاء اصطناعي محلي (On-Device AI)** | تحليل أنماط الإنفاق، كشف الشذوذ، نصائح مالية مخصصة، **لا تغادر بياناتك الجهاز أبداً** |
| **🔒 تشفير AES-256-GCM** | Web Crypto API عبر `cryptography`، مفتاح مشتق من الجهاز، لا يمكن فك التشفير على جهاز آخر |
| **📱 تطبيق جوال أصلي (Native APK/AAB)** | مبني بـ Kivy/KivyMD، أداء 60 FPS، وصول لمستشعرات الجهاز، إشعارات محلية |
| **🌙 تصميم عربي أصيل** | RTL كامل، خط Tajawal، ألوان مستوحاة من العمارة الإسلامية، وضع ليلي افتراضي |

---

## 👨‍💻 المطور

**محمد القادري**  
📞 **06 80 89 83 84** | [+212 6 80 89 83 84](tel:+212680898384)  
📍 **حي العراسي رقم 94 - الناظور، المغرب**  
© 2025 - جميع الحقوق محفوظة

---

## 🚀 البدء السريع (التطوير)

### المتطلبات
- **Python 3.9+**
- **Linux/macOS/Windows** (للبناء على أندرويد يفضل Linux أو WSL)
- **Git**

### 1. استنساخ المشروع
```bash
git clone <repository-url>
cd mustaqbal_kivy
```

### 2. إنشاء بيئة افتراضية
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# أو
venv\Scripts\activate     # Windows
```

### 3. تثبيت المتطلبات
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. تشغيل للتجربة (سطح المكتب)
```bash
python main.py
```

---

## 📦 بناء APK/AAB (للأندرويد)

### الطريقة الموصى بها: **Buildozer على Linux/WSL**

```bash
# 1. تثبيت Buildozer
pip install buildozer

# 2. تثبيت متطلبات النظام (Ubuntu/Debian/WSL)
sudo apt update && sudo apt install -y \
    git zip unzip openjdk-17-jdk python3-pip autoconf libtool \
    pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev \
    libtinfo5 cmake libffi-dev libssl-dev automake

# 3. بناء APK للتصحيح (Debug)
buildozer -v android debug

# 4. بناء AAB للإصدار (Release) - للمتجر
buildozer -v android release
```

### الملفات الناتجة:
- **Debug APK**: `bin/mustaqbal-1.2.0-armeabi-v7a-debug.apk`
- **Release AAB**: `bin/mustaqbal-1.2.0.aab` (لـ Google Play Console)

### ملاحظات هامة:
1. **أول بناء** يستغرق 10-20 دقيقة (تحميل NDK، SDK، بناء Python for Android)
2. **البنود اللاحقة** أسرع بكثير (تستخدم الكاش)
3. لـ **Windows**: استخدم **WSL2** مع Ubuntu - لا يدعم Buildozer Windows مباشرة
4. تأكد من تعديل `buildozer.spec`:
   - `android.keystore_password` و `android.keypass` للإصدار النهائي
   - `android.keystore` لمسار ملف الـ keystore

---

## 📁 هيكل المشروع

```
mustaqbal_kivy/
├── main.py                 # نقطة الدخول
├── buildozer.spec          # إعدادات بناء APK/AAB
├── requirements.txt        # متطلبات Python
├── README.md               # هذا الملف
├── assets/
│   ├── icon.png            # أيقونة التطبيق (512x512)
│   ├── presplash.png       # شاشة البدء
│   └── fonts/
│       └── Tajawal-Regular.ttf  # خط عربي
├── data/
│   └── seed.json           # بيانات أولية
└── mustaqbal/
    ├── __init__.py
    ├── app.py              # التطبيق الرئيسي
    ├── constants.py        # الثوابت والإعدادات
    ├── core/
    │   ├── __init__.py
    │   ├── storage.py      # تخزين مشفر (AES-256-GCM)
    │   ├── crypto.py       # إدارة التشفير
    │   ├── prayer.py       # مواقيت صلاة فلكية (MWL)
    │   ├── hijri.py        # تقويم هجري
    │   ├── finance.py      # محرك مالي وزكاة
    │   └── ai_insight.py   # ذكاء اصطناعي محلي
    ├── models/
    │   ├── __init__.py
    │   └── dataclasses.py  # نماذج البيانات (Transaction, Goal, Habit, Member)
    ├── screens/
    │   ├── __init__.py
    │   ├── base.py         # شاشة أساسية مع RTL
    │   ├── dashboard.py    # لوحة التحكم
    │   ├── transactions.py # المعاملات
    │   ├── prayers.py      # مواقيت الصلاة
    │   ├── goals_habits.py # أهداف وعادات
    │   ├── family.py       # عائلة وفريق
    │   └── settings.py     # الإعدادات
    ├── widgets/
    │   ├── __init__.py
    │   ├── rtl_label.py    # Label يدعم RTL
    │   ├── animated_card.py
    │   ├── stat_card.py
    │   ├── nav_bar.py      # شريط التنقل السفلي
    │   └── animated_card.py
    └── utils/
        ├── __init__.py
        ├── helpers.py      # دوال مساعدة
        ├── arabic.py       # معالجة النصوص العربية
        └── constants.py    # ثوابت التطبيق
```

---

## 🔐 الأمان والخصوصية (بتصميم)

| الطبقة | التنفيذ |
|---------|----------|
| **تخزين** | `JSON` مشفر بـ **AES-256-GCM** (مكتبة `cryptography`) |
| **مفاتيح** | مولدة على الجهاز، مشتقة من `Scrypt`، لا تغادر المتصفح |
| **شبكة** | **صفر طلبات شبكة** بعد البناء، يعمل 100% أوفلاين |
| **بيانات حساسة** | لا ترسل لأي خادم، لا Analytics، لا Tracking، لا Cloud |
| **نسخ احتياطي** | تصدير/استيراد JSON مشفر محلياً، أنت تملك بياناتك |
| **صلاحية الأندرويد** | صلاحيات محدودة: موقع (للصلاة)، تخزين (للنسخ الاحتياطي) |

---

## ⚙️ التفاصيل التقنية المتقدمة

- **Single Codebase**: كود واحد يعمل على Android، iOS (عبر Kivy-iOS)، Desktop، Web
- **Zero Dependencies على CDN**: جميع المكتبات مدمجة في الـ APK
- **KivyMD Components**: Material Design 3 متوافق مع RTL
- **CSS-like Styling**: ثيم موحد عبر `constants.py`، سهولة التخصيص
- **Async Operations**: `threading` للعمليات الثقيلة، UI سلس 60 FPS
- **Prayer Times Algorithm**: Muslim World League (18.5°)، دقة فلكية عالية
- **Hijri Calendar**: تقويم هجري تقريبي مدمج، لا مكتبات خارجية
- **Zakat Calculator**: نصاب فضة/ذهب، أسعار قابلة للتحديث
- **AI Engine**: تحليل أنماط، كشف اشتراكات، تنبؤات، اقتراحات - كلها `numpy-free`

---

## 🎯 خارطة الطريق (القادم)

- [ ] **ميزانية مشتركة عائلية** (Shared Budget مع إشعارات)
- [ ] **تصدير PDF للتقارير المالية** (ReportLab مدمج)
- [ ] **نسخ احتياطي مشفر لـ Google Drive / iCloud** (اختياري)
- [ ] **وضع رمضان خاص** (إمساكية، أهداف ختمة، صدقات)
- [ ] **تكامل مع البنوك المفتوحة (Open Banking)** للمملكة/الإمارات
- [ ] **إصدار iOS (IPA)** عبر `toolchain` / Xcode Cloud
- [ ] **تطبيق سطح مكتب (Desktop)** بنفس الكود
- [ ] **إشعارات محلية للصلاة والأهداف** (plyer notification)
- [ ] **قاعدة بيانات SQLite** للأداء مع بيانات كبيرة

---

## 📄 الترخيص

**جميع الحقوق محفوظة © 2025 - محمد القادري**

هذا البرنامج ملكية فكرية مسجلة. يُمنع:
- إعادة توزيع الكود المصدري أو الملفات الثنائية بدون إذن مكتوب
- إزالة أو تعديل حقوق النشر والمطور
- استخدام الكود في منتجات تجارية منافسة

الاستخدام **الشخصي** و **التجاري الداخلي** في المغرب والدول العربية مسموح بموجب ترخيص المطور.

للحصول على ترخيص تجاري موسع أو علامة بيضاء (White-label): تواصل على **06 80 89 83 84**

---

## 📞 الدعم الفني والاستشارات

| القناة | التفاصيل |
|---------|----------|
| **واتساب/اتصال** | 06 80 89 83 84 (الساعة 9ص - 9م بتوقيت المغرب) |
| **البريد** | mustaqbal.dev@proton.me (مشفر) |
| **العنوان** | حي العراسي رقم 94 - الناظور، المغرب |

---

## 🙏 شكر وتقدير

- خوارزمية مواقيت الصلاة: **Muslim World League** / **PrayTimes.js** (مرجع)
- واجهة المستخدم: **Kivy** / **KivyMD** (فريق التطوير الرائع)
- التشفير: **cryptography** (مكتبة أمان بايثون القياسية)
- الخط العربي: **Tajawal** (Google Fonts / محلي)
- النصوص العربية: **arabic-reshaper** + **python-bidi**

---

*تم تطوير "مستقبل" بـ ❤️ و 🇲🇦 لخدمة المجتمع العربي - "من العرب، للعرب، بالعربية"*

**الإصدار**: 1.2.0 | **التاريخ**: 2025-11-28 | **البنية**: Kivy 2.3.0 / KivyMD 1.2.0 / Python 3.9+ | **البناء**: Buildozer / APK / AAB Ready