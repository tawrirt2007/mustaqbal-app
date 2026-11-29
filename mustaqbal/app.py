"""
مستقبل (Mustaqbal) - التطبيق الرئيسي
نظام حياة ذكي متكامل للعرب - نسخة Kivy/Python
"""

import os
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from kivy.clock import Clock
from kivy.logger import Logger
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.lang import Builder

# استيراد الوحدات المحلية
from mustaqbal.core.storage import encrypted_storage
from mustaqbal.core.crypto import crypto_manager
from mustaqbal.core.finance import FinanceCalculator
from mustaqbal.core.ai_insight import AIInsightEngine
from mustaqbal.models.dataclasses import AppState, STORAGE_KEY
from mustaqbal.screens.dashboard import DashboardScreen
from mustaqbal.screens.transactions import TransactionsScreen
from mustaqbal.screens.prayers import PrayersScreen
from mustaqbal.screens.goals_habits import GoalsHabitsScreen
from mustaqbal.screens.family import FamilyScreen
from mustaqbal.screens.settings import SettingsScreen
from mustaqbal.screens.pharmacy_garde import PharmacyGardeScreen
from mustaqbal.widgets.nav_bar import NavBar
from mustaqbal.utils.helpers import get_app_data_dir
from mustaqbal.utils.arabic import ar
from mustaqbal.constants import THEME_COLORS, DEFAULT_SETTINGS


class MustaqbalApp(App):
    """التطبيق الرئيسي"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'مستقبل'
        self.icon = 'assets/icon.png'

        # حالة التطبيق
        self.state: Optional[AppState] = None
        self.finance: Optional[FinanceCalculator] = None
        self.ai_engine: Optional[AIInsightEngine] = None
        self.screen_manager: Optional[ScreenManager] = None
        self.nav_bar: Optional[NavBar] = None

        # خصائص مساعدة
        self.today = date.today()
        self.today_str = self.today.isoformat()
        self.now_iso = datetime.now().isoformat()

        # تهيئة التشفير
        crypto_manager.initialize()

    def build(self):
        """بناء واجهة التطبيق"""
        Logger.info('Mustaqbal: بناء الواجهة...')

        # إعداد النافذة
        Window.clearcolor = THEME_COLORS['background']
        Window.minimum_width = dp(320)
        Window.minimum_height = dp(480)

        # تحميل الحالة
        self._load_state()

        # إنشاء مدير الشاشات
        self.screen_manager = ScreenManager(transition=SlideTransition(duration=0.25))

        # إنشاء الشاشات
        screens = [
            DashboardScreen(self, name='dashboard'),
            TransactionsScreen(self, name='transactions'),
            PrayersScreen(self, name='prayers'),
            GoalsHabitsScreen(self, name='goals_habits'),
            FamilyScreen(self, name='family'),
            SettingsScreen(self, name='settings'),
            PharmacyGardeScreen(self, name='pharmacy_garde'),
        ]

        for screen in screens:
            self.screen_manager.add_widget(screen)

        # التخطيط الرئيسي مع شريط التنقل
        from kivy.uix.boxlayout import BoxLayout
        root = BoxLayout(orientation='vertical')
        root.add_widget(self.screen_manager)

        # شريط التنقل
        self.nav_bar = NavBar(self)
        root.add_widget(self.nav_bar)

        # تحديث المحركات
        self._update_engines()

        # جدولة التحديثات الدورية
        Clock.schedule_interval(self._periodic_update, 60)  # كل دقيقة

        Logger.info('Mustaqbal: التطبيق جاهز')
        return root

    def _load_state(self):
        """تحميل حالة التطبيق"""
        try:
            self.state = encrypted_storage.load()

            # التأكد من وجود الإعدادات الافتراضية
            for key, value in DEFAULT_SETTINGS.items():
                if key not in self.state.settings:
                    self.state.settings[key] = value

            Logger.info(f'Mustaqbal: تم تحميل {len(self.state.transactions)} معاملة، {len(self.state.goals)} هدف، {len(self.state.habits)} عادة')
        except Exception as e:
            Logger.error(f'Mustaqbal: خطأ في التحميل: {e}')
            self.state = self.create_empty_state()

    def create_empty_state(self) -> AppState:
        """إنشاء حالة فارغة مع بيانات تجريبية"""
        state = AppState()
        state.settings = DEFAULT_SETTINGS.copy()

        # بيانات تجريبية
        today = self.today_str
        yesterday = (date.today() - __import__('datetime').timedelta(days=1)).isoformat()

        from mustaqbal.models.dataclasses import Transaction, Goal, Habit, Member

        state.transactions = [
            Transaction(type='income', amount=12000, date=yesterday, category='salary', description='راتب شهري', account='بنكي'),
            Transaction(type='expense', amount=450, date=today, category='food', description='سوبرماركت', account='نقدي'),
            Transaction(type='expense', amount=120, date=today, category='transport', description='وقود', account='آبل باي'),
        ]

        state.goals = [
            Goal(title='صندوق طوارئ', target_amount=30000, current_amount=8500,
                 deadline=(date.today() + __import__('datetime').timedelta(days=90)).isoformat(),
                 category='emergency'),
        ]

        state.members = [
            Member(name='سارة', role='spouse'),
            Member(name='عمر', role='child', is_online=False),
        ]

        state.habits = [
            Habit(id='prayer', name='الصلاة', icon='🕌', target=5, completed_dates=[today], streak=15),
            Habit(id='quran', name='قراءة قرآن', icon='📖', target=1, streak=7),
            Habit(id='water', name='شرب الماء', icon='💧', target=8, completed_dates=[today], streak=3),
            Habit(id='walk', name='مشي', icon='🚶', target=30, streak=12),
        ]

        return state

    def _update_engines(self):
        """تحديث محركات الحساب والذكاء"""
        if self.state:
            self.finance = FinanceCalculator(
                self.state.transactions,
                self.state.goals,
                self.state.members,
                self.state.settings,
            )
            self.ai_engine = AIInsightEngine(self.finance)

    def save_state(self):
        """حفظ حالة التطبيق"""
        if self.state:
            self.state.meta['last_save'] = datetime.now().isoformat()
            success = encrypted_storage.save(self.state)
            if success:
                Logger.debug('Mustaqbal: تم الحفظ بنجاح')
            else:
                Logger.error('Mustaqbal: فشل الحفظ')
            return success
        return False

    def navigate_to(self, screen_name: str):
        """التنقل إلى شاشة"""
        if self.screen_manager and screen_name in self.screen_manager.screen_names:
            # تحديد اتجاه الانتقال
            current = self.screen_manager.current
            screens_order = ['dashboard', 'transactions', 'prayers', 'goals_habits', 'family', 'settings']
            try:
                curr_idx = screens_order.index(current)
                next_idx = screens_order.index(screen_name)
                self.screen_manager.transition.direction = 'left' if next_idx > curr_idx else 'right'
            except ValueError:
                self.screen_manager.transition.direction = 'left'

            self.screen_manager.current = screen_name
            self.nav_bar.set_active(screen_name)

    def refresh_current_screen(self):
        """تحديث الشاشة الحالية"""
        if self.screen_manager:
            current_screen = self.screen_manager.get_screen(self.screen_manager.current)
            if hasattr(current_screen, 'refresh'):
                current_screen.refresh()

    def refresh_all(self):
        """تحديث جميع الشاشات"""
        self._update_engines()
        for screen_name in self.screen_manager.screen_names:
            screen = self.screen_manager.get_screen(screen_name)
            if hasattr(screen, 'refresh'):
                screen.refresh()

    def _periodic_update(self, dt):
        """تحديث دوري (كل دقيقة)"""
        # تحديث مواقيت الصلاة
        if self.screen_manager:
            prayers_screen = self.screen_manager.get_screen('prayers')
            if hasattr(prayers_screen, 'refresh'):
                prayers_screen.refresh()

        # تحديث التاريخ
        self.today = date.today()
        self.today_str = self.today.isoformat()
        self.now_iso = datetime.now().isoformat()

    def show_toast(self, message: str):
        """إظهار رسالة Toast"""
        try:
            from kivy.uix.toast import toast
            toast(message)
        except ImportError:
            # بديل بسيط
            from kivy.uix.popup import Popup
            from kivy.uix.label import Label
            from kivy.metrics import dp, sp
            from kivy.clock import Clock

            popup = Popup(
                content=Label(text=ar(message), font_size=sp(14), color=(1,1,1,1), halign='center'),
                size_hint=(0.8, 0.3),
                auto_dismiss=True,
                background_color=(0, 0.5, 0.3, 0.95),
            )
            popup.open()
            Clock.schedule_once(lambda dt: popup.dismiss(), 2.5)

    def get_external_files_dir(self) -> Path:
        """الحصول على مجلد الملفات الخارجية (لأندرويد)"""
        try:
            from android import activity  # type: ignore
            context = activity.getApplicationContext()
            files_dir = context.getExternalFilesDir(None)
            if files_dir:
                return Path(files_dir.getAbsolutePath())
        except Exception:
            pass
        return get_app_data_dir()

    def on_pause(self):
        """عند إيقاف التطبيق (أندرويد)"""
        self.save_state()
        return True

    def on_resume(self):
        """عند استئناف التطبيق"""
        self._load_state()
        self.refresh_all()

    def on_stop(self):
        """عند إغلاق التطبيق"""
        self.save_state()
        Logger.info('Mustaqbal: تم إغلاق التطبيق')


def main():
    """نقطة الدخول"""
    # إعداد المسارات
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))

    # تشغيل التطبيق
    app = MustaqbalApp()
    app.run()


if __name__ == '__main__':
    main()