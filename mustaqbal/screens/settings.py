"""
شاشة الإعدادات
"""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle

from mustaqbal.screens.base import BaseScreen
from mustaqbal.widgets.animated_card import AnimatedCard
from mustaqbal.utils.arabic import ar, ar_currency
from mustaqbal.constants import THEME_COLORS, SUPPORTED_CURRENCIES, SUPPORTED_CITIES, MOROCCO_HOLIDAYS
from mustaqbal.core.storage import encrypted_storage


class SettingsScreen(BaseScreen):
    """شاشة الإعدادات"""

    def __init__(self, app_instance, **kwargs):
        super().__init__(app_instance, **kwargs)
        self.name = 'settings'
        self._build_ui()

    def _build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # رأس
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(16))
        header.add_widget(Label(
            text=ar('⚙️ الإعدادات'),
            font_size=sp(20),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
        ))
        main_layout.add_widget(header)

        # محتوى قابل للتمرير
        self.scroll = ScrollView(do_scroll_x=False, do_scroll_y=True, bar_width=dp(4))
        self.content = BoxLayout(
            orientation='vertical',
            spacing=dp(16),
            padding=dp(16),
            size_hint_y=None,
        )
        self.content.bind(minimum_height=self.content.setter('height'))
        self.scroll.add_widget(self.content)
        main_layout.add_widget(self.scroll)

        # بناء الأقسام
        self._build_general_section()
        self._build_financial_section()
        self._build_prayer_section()
        self._build_holidays_section()
        self._build_data_section()
        self._build_about_section()

        self.add_widget(main_layout)

    def _build_general_section(self):
        """إعدادات عامة"""
        card = AnimatedCard(title=ar('🌐 عام'), subtitle='', size_hint_y=None)
        card.content_area.bind(minimum_height=card.content_area.setter('height'))

        container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        container.bind(minimum_height=container.setter('height'))

        # اللغة
        lang_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        lang_row.add_widget(Label(text=ar('اللغة:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        lang_spinner = Spinner(
            text=ar('العربية'),
            values=[ar('العربية'), ar('English')],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        lang_row.add_widget(lang_spinner)
        container.add_widget(lang_row)

        # الثيم
        theme_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        theme_row.add_widget(Label(text=ar('السمة:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        theme_spinner = Spinner(
            text=ar('داكن'),
            values=[ar('داكن'), ar('فاتح'), ar('تلقائي')],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        theme_row.add_widget(theme_spinner)
        container.add_widget(theme_row)

        # الإشعارات
        notif_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        notif_row.add_widget(Label(text=ar('الإشعارات:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        notif_switch = Switch(
            active=self.app.state.settings.get('notifications_enabled', True),
            size_hint_x=None,
            width=dp(60),
        )
        notif_switch.bind(active=lambda *a, v: self._update_setting('notifications_enabled', v))
        notif_row.add_widget(notif_switch)
        container.add_widget(notif_row)

        card.content_area.add_widget(container)
        self.content.add_widget(card)

    def _build_financial_section(self):
        """إعدادات مالية"""
        card = AnimatedCard(title=ar('💰 مالية'), subtitle='', size_hint_y=None)
        card.content_area.bind(minimum_height=card.content_area.setter('height'))

        container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        container.bind(minimum_height=container.setter('height'))

        # العملة
        curr_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        curr_row.add_widget(Label(text=ar('العملة:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        curr_spinner = Spinner(
            text=SUPPORTED_CURRENCIES.get(self.app.state.settings.get('currency', 'SAR'), {}).get('symbol', 'ر.س'),
            values=[f"{v['symbol']} ({v['name']})" for v in SUPPORTED_CURRENCIES.values()],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        curr_spinner.bind(text=self._on_currency_change)
        curr_row.add_widget(curr_spinner)
        container.add_widget(curr_row)

        # يوم الراتب
        salary_day_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        salary_day_row.add_widget(Label(text=ar('يوم الراتب:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        salary_day_input = TextInput(
            text=str(self.app.state.settings.get('salary_date', 25)),
            input_filter='int',
            multiline=False,
            font_size=sp(14),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
            size_hint_x=None,
            width=dp(80),
        )
        salary_day_input.bind(text=lambda *a: self._update_setting('salary_date', int(salary_day_input.text) if salary_day_input.text.isdigit() else 25))
        salary_day_row.add_widget(salary_day_input)
        container.add_widget(salary_day_row)

        # قيمة الراتب
        salary_amt_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        salary_amt_row.add_widget(Label(text=ar('قيمة الراتب:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        salary_amt_input = TextInput(
            text=str(self.app.state.settings.get('salary_amount', 0)),
            input_filter='float',
            multiline=False,
            font_size=sp(14),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
            size_hint_x=None,
            width=dp(120),
        )
        salary_amt_input.bind(text=lambda *a: self._update_setting('salary_amount', float(salary_amt_input.text) if salary_amt_input.text else 0))
        salary_amt_row.add_widget(salary_amt_input)
        container.add_widget(salary_amt_row)

        card.content_area.add_widget(container)
        self.content.add_widget(card)

    def _on_currency_change(self, spinner, text):
        """تغيير العملة"""
        # استخراج كود العملة
        for code, info in SUPPORTED_CURRENCIES.items():
            if f"{info['symbol']} ({info['name']})" == text:
                self._update_setting('currency', code)
                self.refresh()
                break

    def _build_prayer_section(self):
        """إعدادات الصلاة"""
        card = AnimatedCard(title=ar('🕌 مواقيت الصلاة'), subtitle='', size_hint_y=None)
        card.content_area.bind(minimum_height=card.content_area.setter('height'))

        container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        container.bind(minimum_height=container.setter('height'))

        # المدينة
        city_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        city_row.add_widget(Label(text=ar('المدينة:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        city_spinner = Spinner(
            text=SUPPORTED_CITIES.get(self.app.state.settings.get('location', 'riyadh'), {}).get('name', 'الرياض'),
            values=[v['name'] for v in SUPPORTED_CITIES.values()],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        city_spinner.bind(text=self._on_city_change)
        city_row.add_widget(city_spinner)
        container.add_widget(city_row)

        # طريقة العصر
        asr_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        asr_row.add_widget(Label(text=ar('مذهب العصر:'), size_hint_x=None, width=dp(100), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        asr_spinner = Spinner(
            text=ar('الشافعي (1)'),
            values=[ar('الشافعي (1)'), ar('الحنفي (2)')],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        asr_row.add_widget(asr_spinner)
        container.add_widget(asr_row)

        # تنبيهات الصلاة
        pray_notif_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        pray_notif_row.add_widget(Label(text=ar('تنبيه قبل الأذان:'), size_hint_x=None, width=dp(130), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        pray_notif_spinner = Spinner(
            text=ar('10 دقائق'),
            values=[ar('وقت الأذان'), ar('5 دقائق'), ar('10 دقائق'), ar('15 دقيقة'), ar('30 دقيقة')],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        pray_notif_row.add_widget(pray_notif_spinner)
        container.add_widget(pray_notif_row)

        card.content_area.add_widget(container)
        self.content.add_widget(card)

    def _on_city_change(self, spinner, text):
        """تغيير المدينة"""
        city_map = {v['name']: k for k, v in SUPPORTED_CITIES.items()}
        city_key = city_map.get(text, 'riyadh')
        self._update_setting('location', city_key)
        self.app.refresh_current_screen()

    def _build_holidays_section(self):
        """العطل المغربية"""
        card = AnimatedCard(title=ar('🇲🇦 العطل المغربية'), subtitle='', size_hint_y=None)
        card.content_area.bind(minimum_height=card.content_area.setter('height'))

        container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        container.bind(minimum_height=container.setter('height'))

        # زر عرض عطل السنة الحالية
        show_holidays_btn = Button(
            text=ar('📅 عرض عطل هذه السنة'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        show_holidays_btn.bind(on_press=self._show_holidays)
        container.add_widget(show_holidays_btn)

        # عرض العطلة الحالية إن وجدت
        from hijri import is_holiday_today, get_upcoming_holidays
        today_holiday = is_holiday_today()
        if today_holiday:
            today_card = BoxLayout(orientation='vertical', spacing=dp(4), size_hint_y=None, height=dp(70))
            with today_card.canvas.before:
                Color(*THEME_COLORS['secondary'], 0.15)
                today_card.bg = RoundedRectangle(pos=today_card.pos, size=today_card.size, radius=[dp(12)])
                today_card.bind(pos=lambda *a: setattr(today_card.bg, 'pos', today_card.pos),
                              size=lambda *a: setattr(today_card.bg, 'size', today_card.size))

            today_card.add_widget(Label(
                text=ar(f'🎉 اليوم عطلة: {today_holiday.name}'),
                font_size=sp(14),
                bold=True,
                color=THEME_COLORS['secondary'],
                halign='center',
                size_hint_y=None,
                height=dp(30),
            ))
            today_card.add_widget(Label(
                text=ar(f'{today_holiday.hijri_date} ({today_holiday.type == "hijri" and "هجرية" or "ميلادية"})'),
                font_size=sp(12),
                color=THEME_COLORS['on_surface_variant'],
                halign='center',
                size_hint_y=None,
                height=dp(24),
            ))
            container.add_widget(today_card)

        # العطل القادمة
        upcoming = get_upcoming_holidays(5)
        if upcoming:
            upcoming_label = Label(
                text=ar('العطل القادمة:'),
                font_size=sp(13),
                bold=True,
                color=THEME_COLORS['on_surface_variant'],
                halign='right',
                size_hint_y=None,
                height=dp(30),
            )
            container.add_widget(upcoming_label)

            for h in upcoming:
                h_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
                h_row.add_widget(Label(
                    text=ar(f'{h.name} - {h.date}'),
                    font_size=sp(12),
                    color=THEME_COLORS['on_surface'],
                    halign='right',
                ))
                h_row.add_widget(Label(
                    text=ar(h.hijri_date),
                    font_size=sp(11),
                    color=THEME_COLORS['on_surface_variant'],
                    halign='left',
                ))
                container.add_widget(h_row)

        card.content_area.add_widget(container)
        self.content.add_widget(card)

    def _show_holidays(self, *args):
        """عرض عطل السنة كاملة"""
        from kivy.uix.popup import Popup
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.metrics import dp, sp
        from hijri import get_morocco_holidays
        from datetime import date

        holidays = get_morocco_holidays(date.today().year)

        content = BoxLayout(orientation='vertical', spacing=dp(4), size_hint_y=None, padding=dp(8))
        content.bind(minimum_height=content.setter('height'))

        for h in holidays:
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), padding=dp(8))

            type_icon = '📅' if h.type == 'fixed' else '🌙'
            row.add_widget(Label(
                text=ar(f'{type_icon} {h.name}'),
                font_size=sp(12),
                color=THEME_COLORS['on_surface'],
                size_hint_x=None,
                width=dp(180),
                halign='right',
            ))

            row.add_widget(Label(
                text=ar(f'{h.date} ({h.hijri_date})'),
                font_size=sp(11),
                color=THEME_COLORS['on_surface_variant'],
                halign='left',
            ))

            with row.canvas.before:
                Color(*THEME_COLORS['surface_variant'])
                row.bg = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(8)])
                row.bind(pos=lambda *a: setattr(row.bg, 'pos', row.pos),
                         size=lambda *a: setattr(row.bg, 'size', row.size))

            content.add_widget(row)

        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll.add_widget(content)

        popup = Popup(
            title=ar(f'عطل المغرب {date.today().year}'),
            content=scroll,
            size_hint=(0.95, 0.9),
            background_color=THEME_COLORS['surface'],
        )
        popup.open()

    def _build_data_section(self):
        """إدارة البيانات"""
        card = AnimatedCard(title=ar('💾 البيانات'), subtitle='', size_hint_y=None)
        card.content_area.bind(minimum_height=card.content_area.setter('height'))

        container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        container.bind(minimum_height=container.setter('height'))

        # تصدير
        export_btn = Button(
            text=ar('📤 تصدير نسخة احتياطية (JSON)'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        export_btn.bind(on_press=self._export_data)
        container.add_widget(export_btn)

        # استيراد
        import_btn = Button(
            text=ar('📥 استيراد نسخة احتياطية'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        import_btn.bind(on_press=self._import_data)
        container.add_widget(import_btn)

        # مسح البيانات
        wipe_btn = Button(
            text=ar('🗑️ مسح جميع البيانات'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=[1, 0.2, 0.2, 0.1],
            color=THEME_COLORS['error'],
        )
        wipe_btn.bind(on_press=self._confirm_wipe)
        container.add_widget(wipe_btn)

        # نسخ احتياطية سابقة
        backups_label = Label(
            text=ar('النسخ الاحتياطية السابقة:'),
            font_size=sp(13),
            bold=True,
            color=THEME_COLORS['on_surface_variant'],
            halign='right',
            size_hint_y=None,
            height=dp(30),
        )
        container.add_widget(backups_label)

        self.backups_container = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None)
        self.backups_container.bind(minimum_height=self.backups_container.setter('height'))
        container.add_widget(self.backups_container)

        card.content_area.add_widget(container)
        self.content.add_widget(card)

        self._refresh_backups_list()

    def _build_about_section(self):
        """حول التطبيق"""
        card = AnimatedCard(title=ar('ℹ️ حول مستقبل'), subtitle='', size_hint_y=None, height=dp(200))
        container = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(16))

        about_text = f"""
{ar('مستقبل - نظام حياة ذكي متكامل')}
{ar('الإصدار: 1.2.0')}
{ar('المطور: محمد القادري')}
{ar('التواصل: 06 80 89 83 84')}
{ar('العنوان: حي العراسي رقم 94 - الناظور، المغرب')}
{ar('© 2025 جميع الحقوق محفوظة')}

{ar('ميزات:')}
{ar('• مالية إسلامية ذكية مع حساب الزكاة')}
{ar('• مواقيت صلاة فلكية دقيقة (بدون إنترنت)')}
{ar('• أهداف وعادات مع تتبع السلسلة')}
{ar('• تنسيق عائلي وفريق')}
{ar('• ذكاء اصطناعي محلي 100%')}
{ar('• تشفير AES-256-GCM للبيانات')}
{ar('• يعمل أوفلاين بالكامل - خصوصية تامة')}
        """

        about_label = Label(
            text=ar(about_text.strip()),
            font_size=sp(11),
            color=THEME_COLORS['on_surface_variant'],
            halign='right',
            valign='top',
            line_height=1.5,
        )
        about_label.bind(size=lambda *x: setattr(about_label, 'text_size', (about_label.width, None)))

        container.add_widget(about_label)
        card.content_area.add_widget(container)
        self.content.add_widget(card)

    def _update_setting(self, key, value):
        """تحديث إعداد"""
        self.app.state.settings[key] = value
        self.app.save_state()
        self.app.show_toast(ar(f'تم تحديث {key}'))

    def _refresh_backups_list(self):
        """تحديث قائمة النسخ الاحتياطية"""
        self.backups_container.clear_widgets()
        backups = encrypted_storage.list_backups()

        if not backups:
            empty = Label(
                text=ar('لا توجد نسخ احتياطية'),
                font_size=sp(12),
                color=THEME_COLORS['on_surface_variant'],
                halign='center',
                size_hint_y=None,
                height=dp(40),
            )
            self.backups_container.add_widget(empty)
            return

        for backup in backups[:10]:
            row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
            row.add_widget(Label(
                text=ar(f"{backup['name']} ({backup['size']} بايت)"),
                font_size=sp(11),
                color=THEME_COLORS['on_surface'],
                halign='right',
            ))
            restore_btn = Button(
                text=ar('استعادة'),
                font_size=sp(11),
                size_hint_x=None,
                width=dp(80),
                background_color=THEME_COLORS['primary'],
                color=THEME_COLORS['on_primary'],
            )
            restore_btn.bind(on_press=lambda *a, p=backup['path']: self._restore_backup(p))
            row.add_widget(restore_btn)
            self.backups_container.add_widget(row)

    def _export_data(self, *args):
        """تصدير البيانات"""
        try:
            from datetime import date
            filename = f'mustaqbal-backup-{date.today()}.json'
            path = self.app.get_external_files_dir() / filename
            state = self.app.state
            success = encrypted_storage.export_unencrypted(state, path)
            if success:
                self.app.show_toast(ar(f'تم التصدير إلى: {path}'))
            else:
                self.app.show_toast(ar('فشل التصدير'))
        except Exception as e:
            self.app.show_toast(ar(f'خطأ: {str(e)[:50]}'))

    def _import_data(self, *args):
        """استيراد البيانات"""
        # على أندرويد، نحتاج FileChooser
        content = BoxLayout(orientation='vertical')
        chooser = FileChooserListView(filters=['*.json'], path=self.app.get_external_files_dir())
        content.add_widget(chooser)

        btn_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('استيراد'), background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)

        popup = Popup(title=ar('اختر ملف JSON'), content=content, size_hint=(0.95, 0.9))

        def do_import(*a):
            selection = chooser.selection
            if selection:
                from pathlib import Path
                imported = encrypted_storage.import_unencrypted(Path(selection[0]))
                if imported:
                    self.app.state = imported
                    self.app.save_state()
                    self.app.show_toast(ar('تم الاستيراد بنجاح'))
                    self.app.refresh_all()
                else:
                    self.app.show_toast(ar('ملف غير صالح'))
                popup.dismiss()

        confirm.bind(on_press=do_import)
        cancel.bind(on_press=popup.dismiss)
        popup.open()

    def _confirm_wipe(self, *args):
        """تأكيد مسح البيانات"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(
            text=ar('⚠️ هذا سيحذف جميع بياناتك نهائياً!\nلا يمكن التراجع. هل أنت متأكد؟'),
            font_size=sp(14),
            color=THEME_COLORS['on_surface'],
            halign='center',
        ))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('مسح نهائي'), background_color=THEME_COLORS['error'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('تأكيد المسح'), content=content, size_hint=(0.8, 0.4))

        def do_wipe(*a):
            encrypted_storage.wipe()
            self.app.state = self.app.create_empty_state()
            self.app.save_state()
            self.app.show_toast(ar('تم مسح جميع البيانات'))
            popup.dismiss()
            self.app.refresh_all()

        cancel.bind(on_press=popup.dismiss)
        confirm.bind(on_press=do_wipe)
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)
        popup.open()

    def _restore_backup(self, path):
        """استعادة نسخة احتياطية"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(
            text=ar('استعادة هذه النسخة الاحتياطية؟\nسيتم استبدال البيانات الحالية.'),
            font_size=sp(14),
            color=THEME_COLORS['on_surface'],
            halign='center',
        ))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('استعادة'), background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('تأكيد الاستعادة'), content=content, size_hint=(0.8, 0.4))

        def do_restore(*a):
            from pathlib import Path
            restored = encrypted_storage.restore_backup(Path(path))
            if restored:
                self.app.state = restored
                self.app.save_state()
                self.app.show_toast(ar('تمت الاستعادة'))
                self.app.refresh_all()
            else:
                self.app.show_toast(ar('فشل الاستعادة'))
            popup.dismiss()

        cancel.bind(on_press=popup.dismiss)
        confirm.bind(on_press=do_restore)
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)
        popup.open()