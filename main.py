#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مستقبل (Mustaqbal) - نقطة الدخول الرئيسية
نظام حياة ذكي متكامل للعرب - نسخة Kivy/Python للجوال

المطور: محمد القادري
التواصل: 06 80 89 83 84
العنوان: حي العراسي رقم 94 - الناظور، المغرب
© 2025 جميع الحقوق محفوظة
"""

import os
import sys
from pathlib import Path

# إضافة مسار المشروع
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# إعداد متغيرات البيئة لكيفي
os.environ['KIVY_NO_ARGS'] = '1'
os.environ['KIVY_HOME'] = str(PROJECT_ROOT / '.kivy')

# إعدادات Kivy قبل الاستيراد
from kivy import Config
Config.set('graphics', 'width', '360')
Config.set('graphics', 'height', '640')
Config.set('graphics', 'resizable', '0')
Config.set('kivy', 'window_icon', str(PROJECT_ROOT / 'assets' / 'icon.png'))
Config.set('input', 'mouse', 'mouse,multitouch_on_demand')

from kivy.app import App
from kivy.logger import Logger

from mustaqbal.app import MustaqbalApp


def main():
    """نقطة الدخول الرئيسية"""
    try:
        Logger.info('Mustaqbal: بدء تشغيل التطبيق...')
        Logger.info(f'Mustaqbal: المسار: {PROJECT_ROOT}')
        Logger.info(f'Mustaqbal: Python: {sys.version}')

        app = MustaqbalApp()
        app.run()
    except Exception as e:
        Logger.exception(f'Mustaqbal: خطأ حرج: {e}')
        # محاولة إظهار الخطأ للمستخدم
        try:
            from kivy.uix.popup import Popup
            from kivy.uix.label import Label
            popup = Popup(
                title='خطأ حرج',
                content=Label(text=f'فشل تشغيل التطبيق:\n{str(e)[:200]}'),
                size_hint=(0.9, 0.4),
            )
            popup.open()
        except Exception:
            pass
        sys.exit(1)


if __name__ == '__main__':
    main()