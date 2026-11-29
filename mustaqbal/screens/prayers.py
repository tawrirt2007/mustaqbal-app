"""
شاشة مواقيت الصلاة
"""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.metrics import dp, sp
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle

from mustaqbal.screens.base import BaseScreen
from mustaqbal.widgets.animated_card import AnimatedCard
from mustaqbal.utils.arabic import ar, ar_num
from mustaqbal.constants import THEME_COLORS, SUPPORTED_CITIES
from mustaqbal.core.prayer import PrayerTimesCalculator, get_prayer_times_for_city
from mustaqbal.core.hijri import get_today_hijri, format_hijri_date


class PrayersScreen(BaseScreen):
    """شاشة مواقيت الصلاة"""

    def __init__(self, app_instance, **kwargs):
        super().__init__(app_instance, **kwargs)
        self.name = 'prayers'
        self.prayer_calculator = None
        self._build_ui()
        self._update_prayer_times()

    def _build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # رأس الشاشة مع اختيار المدينة
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(16), spacing=dp(10))
        header.add_widget(Label(
            text=ar('🕌 مواقيت الصلاة'),
            font_size=sp(20),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_x=None,
            width=dp(200),
        ))

        # اختيار المدينة
        city_names = {k: ar(v['name']) for k, v in SUPPORTED_CITIES.items()}
        self.city_spinner = Spinner(
            text=ar(self.app.state.settings.get('location', 'riyadh')),
            values=[ar(v['name']) for v in SUPPORTED_CITIES.values()],
            size_hint_x=None,
            width=dp(150),
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        self.city_spinner.bind(text=self._on_city_change)
        header.add_widget(self.city_spinner)

        main_layout.add_widget(header)

        # بطاقة مواقيت الصلاة
        self.prayers_card = AnimatedCard(
            title='',
            subtitle='',
            size_hint_y=None,
        )
        self.prayers_card.content_area.bind(minimum_height=self.prayers_card.content_area.setter('height'))

        self.prayers_grid = BoxLayout(
            orientation='vertical',
            spacing=dp(8),
            padding=dp(8),
            size_hint_y=None,
        )
        self.prayers_grid.bind(minimum_height=self.prayers_grid.setter('height'))
        self.prayers_card.content_area.add_widget(self.prayers_grid)

        main_layout.add_widget(self.prayers_card)

        # معلومات إضافية
        info_card = AnimatedCard(title='', subtitle='', size_hint_y=None, height=dp(120))
        info_container = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(16))

        self.hijri_label = Label(
            text='',
            font_size=sp(16),
            bold=True,
            color=THEME_COLORS['primary'],
            halign='center',
            size_hint_y=None,
            height=dp(32),
        )

        self.location_label = Label(
            text='',
            font_size=sp(13),
            color=THEME_COLORS['on_surface_variant'],
            halign='center',
            size_hint_y=None,
            height=dp(24),
        )

        self.next_prayer_label = Label(
            text='',
            font_size=sp(14),
            color=THEME_COLORS['secondary'],
            halign='center',
            size_hint_y=None,
            height=dp(28),
        )

        info_container.add_widget(self.hijri_label)
        info_container.add_widget(self.location_label)
        info_container.add_widget(self.next_prayer_label)
        info_card.content_area.add_widget(info_container)
        main_layout.add_widget(info_card)

        # أزرار سريعة
        actions_card = AnimatedCard(title=ar('إجراءات'), subtitle='', size_hint_y=None, height=dp(100))
        actions_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(60))

        actions = [
            ('📅', 'الشهر كامل', 'show_month'),
            ('🧭', 'اتجاه القبلة', 'qibla'),
            ('⚙️', 'إعدادات', 'prayer_settings'),
        ]

        for icon, label, action in actions:
            btn = Button(
                text=f'{icon}\n{ar(label)}',
                font_size=sp(11),
                bold=True,
                background_color=THEME_COLORS['surface_variant'],
                color=THEME_COLORS['on_surface'],
                markup=True,
            )
            btn.bind(on_press=lambda *a, act=action: self._handle_action(act))
            with btn.canvas.before:
                from kivy.graphics import Color, RoundedRectangle
                Color(*THEME_COLORS['surface_variant'])
                btn.bg = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(12)])
                btn.bind(pos=lambda *a: setattr(btn.bg, 'pos', btn.pos),
                         size=lambda *a: setattr(btn.bg, 'size', btn.size))
            actions_row.add_widget(btn)

        actions_card.content_area.add_widget(actions_row)
        main_layout.add_widget(actions_card)

        self.add_widget(main_layout)

    def _on_city_change(self, spinner, text):
        """تغيير المدينة"""
        city_map = {ar(v['name']): k for k, v in SUPPORTED_CITIES.items()}
        city_key = city_map.get(text, 'riyadh')
        self.app.state.settings['location'] = city_key
        self.app.save_state()
        self._update_prayer_times()

    def _update_prayer_times(self):
        """تحديث مواقيت الصلاة"""
        city_key = self.app.state.settings.get('location', 'riyadh')
        self.prayer_calculator = PrayerTimesCalculator.from_city(city_key)

        # تحديث السبينر
        city_name = SUPPORTED_CITIES.get(city_key, {}).get('name', 'الرياض')
        self.city_spinner.text = ar(city_name)

        # حساب مواقيت اليوم
        result = self.prayer_calculator.calculate_for_date()

        # تحديث الشبكة
        self._update_prayers_grid(result)

        # تحديث المعلومات
        self.hijri_label.text = ar(result.hijri_date)
        self.location_label.text = ar(f'الموقع: {result.location_name}')

        # الصلاة الحالية والتالية
        current, next_prayer = self.prayer_calculator.get_next_prayer()
        prayer_labels = {
            'fajr': 'الفجر', 'sunrise': 'الشروق', 'dhuhr': 'الظهر',
            'asr': 'العصر', 'maghrib': 'المغرب', 'isha': 'العشاء'
        }
        prayer_icons = {
            'fajr': '🌅', 'sunrise': '☀️', 'dhuhr': '☀️',
            'asr': '🌤️', 'maghrib': '🌆', 'isha': '🌙'
        }

        if current:
            current_label = prayer_labels.get(current, current)
            current_icon = prayer_icons.get(current, '🕌')
            if next_prayer:
                next_label = prayer_labels.get(next_prayer, next_prayer)
                next_icon = prayer_icons.get(next_prayer, '🕌')
                next_time = getattr(result, next_prayer)
                self.next_prayer_label.text = ar(f'{current_icon} الصلاة الحالية: {current_label}  |  {next_icon} القادمة: {next_label} ({next_time})')
            else:
                self.next_prayer_label.text = ar(f'{current_icon} الصلاة الحالية: {current_label}')

        # تحديث ارتفاع البطاقة
        self.prayers_card.height = dp(80) + self.prayers_grid.height

    def _update_prayers_grid(self, result):
        """تحديث شبكة مواقيت الصلاة"""
        self.prayers_grid.clear_widgets()

        prayers = [
            ('fajr', 'الفجر', '🌅', result.fajr),
            ('sunrise', 'الشروق', '☀️', result.sunrise),
            ('dhuhr', 'الظهر', '☀️', result.dhuhr),
            ('asr', 'العصر', '🌤️', result.asr),
            ('maghrib', 'المغرب', '🌆', result.maghrib),
            ('isha', 'العشاء', '🌙', result.isha),
        ]

        current, next_prayer = self.prayer_calculator.get_next_prayer()

        # إنشاء صفوف (2 في الصف)
        for i in range(0, len(prayers), 2):
            row = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(70))

            for j in range(2):
                if i + j >= len(prayers):
                    # إضافة مساحة فارغة
                    row.add_widget(BoxLayout())
                    continue

                key, label, icon, time = prayers[i + j]

                card = BoxLayout(orientation='vertical', spacing=dp(4), padding=dp(12))

                # تحديد الحالة
                is_current = key == current
                is_next = key == next_prayer

                if is_current:
                    bg_color = [1, 0.84, 0, 0.15]  # أصفر
                    border_color = THEME_COLORS['secondary']
                elif is_next:
                    bg_color = [0, 0.83, 0.67, 0.15]  # أخضر
                    border_color = THEME_COLORS['primary']
                else:
                    bg_color = THEME_COLORS['surface_variant']
                    border_color = THEME_COLORS['outline']

                with card.canvas.before:
                    Color(*bg_color)
                    card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
                    Color(*border_color)
                    card.border = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
                    card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                              size=lambda *a: setattr(card.bg, 'size', card.size))

                icon_label = Label(
                    text=f'{icon} {ar(label)}',
                    font_size=sp(14),
                    bold=True,
                    color=border_color if is_current or is_next else THEME_COLORS['on_surface'],
                    halign='center',
                    size_hint_y=None,
                    height=dp(24),
                )

                time_label = Label(
                    text=ar_num(time),
                    font_size=sp(20),
                    bold=True,
                    color=THEME_COLORS['on_surface'],
                    halign='center',
                    size_hint_y=None,
                    height=dp(30),
                )

                if is_current:
                    time_label.color = THEME_COLORS['secondary']
                elif is_next:
                    time_label.color = THEME_COLORS['primary']

                card.add_widget(icon_label)
                card.add_widget(time_label)
                row.add_widget(card)

            self.prayers_grid.add_widget(row)

    def _handle_action(self, action):
        """معالجة الإجراءات"""
        if action == 'show_month':
            self._show_month_prayers()
        elif action == 'qibla':
            self.app.show_toast(ar('اتجاه القبلة: ميزة قادمة'))
        elif action == 'prayer_settings':
            self.app.navigate_to('settings')

    def _show_month_prayers(self):
        """عرض مواقيت الشهر"""
        from kivy.uix.popup import Popup
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label

        # حساب 30 يوماً
        results = self.prayer_calculator.calculate_range(self.app.today, 30)

        content = BoxLayout(orientation='vertical', spacing=dp(4), size_hint_y=None, padding=dp(8))
        content.bind(minimum_height=content.setter('height'))

        for result in results:
            row = BoxLayout(orientation='horizontal', spacing=dp(4), size_hint_y=None, height=dp(40), padding=dp(8))

            # التاريخ
            day_label = Label(
                text=ar(f"{result.date}  -  {result.hijri_date}"),
                font_size=sp(11),
                color=THEME_COLORS['on_surface_variant'],
                size_hint_x=None,
                width=dp(160),
                halign='right',
            )

            # المواقيت مختصرة
            times_text = f"فجر {result.fajr}  ظهر {result.dhuhr}  عصر {result.asr}  مغرب {result.maghrib}  عشاء {result.isha}"
            times_label = Label(
                text=ar(times_text),
                font_size=sp(10),
                color=THEME_COLORS['on_surface'],
                halign='right',
            )

            row.add_widget(day_label)
            row.add_widget(times_label)

            with row.canvas.before:
                from kivy.graphics import Color, RoundedRectangle
                Color(*THEME_COLORS['surface_variant'])
                row.bg = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(8)])
                row.bind(pos=lambda *a: setattr(row.bg, 'pos', row.pos),
                         size=lambda *a: setattr(row.bg, 'size', row.size))

            content.add_widget(row)

        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll.add_widget(content)

        popup = Popup(
            title=ar('مواقيت الشهر'),
            content=scroll,
            size_hint=(0.95, 0.9),
            background_color=THEME_COLORS['surface'],
        )
        popup.open()

    def refresh(self):
        """تحديث البيانات"""
        self._update_prayer_times()