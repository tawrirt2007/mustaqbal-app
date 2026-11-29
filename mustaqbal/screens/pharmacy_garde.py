"""
شاشة صيدليات الحراسة - الناظور
"""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.metrics import dp, sp
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle

from mustaqbal.screens.base import BaseScreen
from mustaqbal.widgets.animated_card import AnimatedCard
from mustaqbal.utils.arabic import ar
from mustaqbal.constants import THEME_COLORS, NADOR_PHARMACIES
from mustaqbal.pharmacy_garde import (
    pharmacy_garde_manager, get_current_garde_pharmacy,
    get_upcoming_garde_pharmacies, get_all_pharmacies, Pharmacy
)


class PharmacyGardeScreen(BaseScreen):
    """شاشة صيدليات الحراسة"""

    def __init__(self, app_instance, **kwargs):
        super().__init__(app_instance, **kwargs)
        self.name = 'pharmacy_garde'
        self._update_clock = None
        self._build_ui()
        self._start_clock()

    def _build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # رأس
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(16), spacing=dp(10))
        header.add_widget(Label(
            text=ar('🏥 صيدليات الحراسة - الناظور'),
            font_size=sp(18),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_x=None,
            width=dp(280),
        ))

        refresh_btn = Button(
            text=ar('🔄 تحديث'),
            font_size=sp(12),
            size_hint=(None, None),
            size=(dp(80), dp(40)),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        refresh_btn.bind(on_press=self._refresh)
        header.add_widget(refresh_btn)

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

        self.add_widget(main_layout)

        # بناء الواجهة
        self._build_current_garde()
        self._build_upcoming_gardes()
        self._build_all_pharmacies()
        self._build_settings()

    def _build_current_garde(self):
        """الصيدلية الحالية"""
        self.current_card = AnimatedCard(title=ar('🏥 الصيدلية الحالية'), subtitle='', size_hint_y=None)
        self.current_card.content_area.bind(minimum_height=self.current_card.content_area.setter('height'))

        self.current_container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        self.current_container.bind(minimum_height=self.current_container.setter('height'))
        self.current_card.content_area.add_widget(self.current_container)
        self.content.add_widget(self.current_card)

    def _build_upcoming_gardes(self):
        """الصيدليات القادمة"""
        self.upcoming_card = AnimatedCard(title=ar('📅 الحراسات القادمة'), subtitle='', size_hint_y=None)
        self.upcoming_card.content_area.bind(minimum_height=self.upcoming_card.content_area.setter('height'))

        self.upcoming_container = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(8), size_hint_y=None)
        self.upcoming_container.bind(minimum_height=self.upcoming_container.setter('height'))
        self.upcoming_card.content_area.add_widget(self.upcoming_container)
        self.content.add_widget(self.upcoming_card)

    def _build_all_pharmacies(self):
        """جميع الصيدليات"""
        self.all_card = AnimatedCard(title=ar('📋 جميع صيدليات الناظور'), subtitle='', size_hint_y=None)
        self.all_card.content_area.bind(minimum_height=self.all_card.content_area.setter('height'))

        self.all_container = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(8), size_hint_y=None)
        self.all_container.bind(minimum_height=self.all_container.setter('height'))
        self.all_card.content_area.add_widget(self.all_container)
        self.content.add_widget(self.all_card)

    def _build_settings(self):
        """إعدادات الدوران"""
        card = AnimatedCard(title=ar('⚙️ إعدادات الدوران'), subtitle='', size_hint_y=None)
        card.content_area.bind(minimum_height=card.content_area.setter('height'))

        container = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(8), size_hint_y=None)
        container.bind(minimum_height=container.setter('height'))

        # نوع الدوران
        rot_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        rot_row.add_widget(Label(text=ar('نوع الدوران:'), size_hint_x=None, width=dp(120), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        self.rotation_spinner = Spinner(
            text=self._get_rotation_text(pharmacy_garde_manager.config.get('rotation_type', 'weekly')),
            values=[ar('أسبوعي'), ar('يومي'), ar('شهري')],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        self.rotation_spinner.bind(text=self._on_rotation_change)
        rot_row.add_widget(self.rotation_spinner)
        container.add_widget(rot_row)

        # يوم التغيير
        day_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        day_row.add_widget(Label(text=ar('يوم التغيير:'), size_hint_x=None, width=dp(120), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        self.day_spinner = Spinner(
            text=self._get_day_text(pharmacy_garde_manager.config.get('change_day', 0)),
            values=[ar('الأحد'), ar('الإثنين'), ar('الثلاثاء'), ar('الأربعاء'), ar('الخميس'), ar('الجمعة'), ar('السبت')],
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        self.day_spinner.bind(text=self._on_day_change)
        day_row.add_widget(self.day_spinner)
        container.add_widget(day_row)

        # ساعة التغيير
        hour_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        hour_row.add_widget(Label(text=ar('ساعة التغيير:'), size_hint_x=None, width=dp(120), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='right'))
        self.hour_input = TextInput(
            text=str(pharmacy_garde_manager.config.get('change_hour', 20)),
            input_filter='int',
            multiline=False,
            font_size=sp(14),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
            size_hint_x=None,
            width=dp(80),
        )
        self.hour_input.bind(text=self._on_hour_change)
        hour_row.add_widget(self.hour_input)
        hour_row.add_widget(Label(text=ar('(نظام 24 ساعة)'), font_size=sp(12), color=THEME_COLORS['on_surface_variant']))
        container.add_widget(hour_row)

        # أزرار إدارة الصيدليات
        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        add_btn = Button(text=ar('➕ إضافة صيدلية'), background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
        add_btn.bind(on_press=self._show_add_pharmacy)
        edit_btn = Button(text=ar('✏️ تعديل قائمة'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        edit_btn.bind(on_press=self._show_edit_pharmacies)
        reset_btn = Button(text=ar('🔄 استعادة الافتراضي'), background_color=[1, 0.5, 0, 0.1], color=THEME_COLORS['warning'])
        reset_btn.bind(on_press=self._reset_to_default)
        btn_row.add_widget(add_btn)
        btn_row.add_widget(edit_btn)
        btn_row.add_widget(reset_btn)
        container.add_widget(btn_row)

        card = AnimatedCard(title=ar('⚙️ إعدادات الدوران'), subtitle='', size_hint_y=None)
        card.content_area.add_widget(container)
        self.content.add_widget(card)

    def _start_clock(self):
        """بدء ساعة تحديث تلقائي"""
        self._refresh()
        self._update_clock = Clock.schedule_interval(lambda dt: self._refresh(), 60)  # كل دقيقة

    def on_leave(self, *args):
        """عند مغادرة الشاشة"""
        if self._update_clock:
            self._update_clock.cancel()

    def _refresh(self, *args):
        """تحديث جميع البيانات"""
        self._update_current_garde()
        self._update_upcoming_gardes()
        self._update_all_pharmacies()

    def _update_current_garde(self):
        """تحديث الصيدلية الحالية"""
        self.current_container.clear_widgets()

        garde = get_current_garde_pharmacy()
        if not garde:
            self.current_container.add_widget(Label(
                text=ar('لا توجد بيانات صيدليات'),
                font_size=sp(14),
                color=THEME_COLORS['on_surface_variant'],
                halign='center',
                size_hint_y=None,
                height=dp(60),
            ))
            return

        ph = garde.pharmacy

        # بطاقة الصيدلية الرئيسية
        main_card = BoxLayout(orientation='horizontal', spacing=dp(12), size_hint_y=None, height=dp(100))

        with main_card.canvas.before:
            Color(*THEME_COLORS['primary'], 0.1)
            main_card.bg = RoundedRectangle(pos=main_card.pos, size=main_card.size, radius=[dp(16)])
            main_card.bind(pos=lambda *a: setattr(main_card.bg, 'pos', main_card.pos),
                          size=lambda *a: setattr(main_card.bg, 'size', main_card.size))

        # أيقونة/مؤشر الحالة
        status_box = BoxLayout(orientation='vertical', size_hint_x=None, width=dp(80))
        with status_box.canvas.before:
            Color(*THEME_COLORS['success'])
            status_box.bg = RoundedRectangle(pos=(status_box.x + dp(20), status_box.y + dp(20)), size=(dp(40), dp(40)), radius=[dp(20)])
            status_box.bind(pos=lambda *a: setattr(status_box.bg, 'pos', (status_box.x + dp(20), status_box.y + dp(20))))
        status_box.add_widget(Label(text='🟢', font_size=sp(24), halign='center', valign='middle'))
        main_card.add_widget(status_box)

        # معلومات الصيدلية
        info_col = BoxLayout(orientation='vertical', spacing=dp(4))

        name_label = Label(
            text=ar(ph.name),
            font_size=sp(18),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_y=None,
            height=dp(30),
        )

        address_label = Label(
            text=ar(f'📍 {ph.address}'),
            font_size=sp(12),
            color=THEME_COLORS['on_surface_variant'],
            halign='right',
            size_hint_y=None,
            height=dp(22),
        )

        phone_btn = Button(
            text=ar(f'📞 {ph.phone}'),
            font_size=sp(12),
            bold=False,
            background_color=[0, 0, 0, 0],
            color=THEME_COLORS['primary'],
            size_hint_y=None,
            height=dp(24),
            halign='right',
        )
        phone_btn.bind(on_press=lambda *a: self._call_pharmacy(ph.phone))

        info_col.add_widget(name_label)
        info_col.add_widget(address_label)
        info_col.add_widget(phone_btn)
        main_card.add_widget(info_col)

        # وقت الانتهاء
        time_col = BoxLayout(orientation='vertical', size_hint_x=None, width=dp(100))
        from datetime import datetime
        now = datetime.now()
        remaining = garde.end - now
        hours = int(remaining.total_seconds() / 3600)
        minutes = int((remaining.total_seconds() % 3600) / 60)

        end_label = Label(
            text=ar(f'تنتهي في:\n{hours}س {minutes}د'),
            font_size=sp(11),
            color=THEME_COLORS['warning'],
            halign='left',
            valign='middle',
            size_hint_y=None,
            height=dp(40),
        )
        period_label = Label(
            text=ar(f'حتى {garde.end.strftime("%a %d/%m %H:%M")}'),
            font_size=sp(10),
            color=THEME_COLORS['on_surface_variant'],
            halign='left',
            size_hint_y=None,
            height=dp(20),
        )
        time_col.add_widget(end_label)
        time_col.add_widget(period_label)
        main_card.add_widget(time_col)

        self.current_container.add_widget(main_card)

        # زر الاتصال السريع
        call_btn = Button(
            text=ar('📞 اتصل الآن'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(48),
            background_color=THEME_COLORS['success'],
            color=THEME_COLORS['on_primary'],
        )
        call_btn.bind(on_press=lambda *a: self._call_pharmacy(ph.phone))
        self.current_container.add_widget(call_btn)

    def _update_upcoming_gardes(self):
        """تحديث الحراسات القادمة"""
        self.upcoming_container.clear_widgets()

        gardes = get_upcoming_garde_pharmacies(4)
        if not gardes:
            return

        for i, garde in enumerate(gardes):
            ph = garde.pharmacy
            row = BoxLayout(orientation='horizontal', spacing=dp(10), size_hint_y=None, height=dp(70))

            with row.canvas.before:
                Color(*THEME_COLORS['surface_variant'])
                row.bg = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(12)])
                row.bind(pos=lambda *a: setattr(row.bg, 'pos', row.pos),
                         size=lambda *a: setattr(row.bg, 'size', row.size))

            # رقم الترتيب
            num_label = Label(
                text=ar(f'{i+1}'),
                font_size=sp(20),
                bold=True,
                color=THEME_COLORS['primary'],
                size_hint_x=None,
                width=dp(40),
                halign='center',
            )

            # معلومات
            info_col = BoxLayout(orientation='vertical', spacing=dp(2))

            name_label = Label(
                text=ar(ph.name),
                font_size=sp(14),
                bold=True,
                color=THEME_COLORS['on_surface'],
                halign='right',
                size_hint_y=None,
                height=dp(24),
            )

            period_label = Label(
                text=ar(f'{garde.start.strftime("%a %d/%m")} - {garde.end.strftime("%a %d/%m")}'),
                font_size=sp(11),
                color=THEME_COLORS['on_surface_variant'],
                halign='right',
                size_hint_y=None,
                height=dp(20),
            )

            address_label = Label(
                text=ar(ph.address[:40] + ('...' if len(ph.address) > 40 else '')),
                font_size=sp(10),
                color=THEME_COLORS['on_surface_variant'],
                halign='right',
                size_hint_y=None,
                height=dp(18),
            )

            info_col.add_widget(name_label)
            info_col.add_widget(period_label)
            info_col.add_widget(address_label)

            # زر اتصال
            call_btn = Button(
                text=ar('📞'),
                font_size=sp(16),
                size_hint=(None, None),
                size=(dp(44), dp(44)),
                background_color=THEME_COLORS['primary'],
                color=THEME_COLORS['on_primary'],
            )
            call_btn.bind(on_press=lambda *a, p=ph.phone: self._call_pharmacy(p))

            row.add_widget(num_label)
            row.add_widget(info_col)
            row.add_widget(call_btn)
            self.upcoming_container.add_widget(row)

    def _update_all_pharmacies(self):
        """تحديث قائمة جميع الصيدليات"""
        self.all_container.clear_widgets()

        pharmacies = get_all_pharmacies()
        for ph in pharmacies:
            row = BoxLayout(orientation='horizontal', spacing=dp(10), size_hint_y=None, height=dp(60))

            with row.canvas.before:
                Color(*THEME_COLORS['surface'])
                row.bg = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(10)])
                row.bind(pos=lambda *a: setattr(row.bg, 'pos', row.pos),
                         size=lambda *a: setattr(row.bg, 'size', row.size))

            row.add_widget(Label(
                text=ar(f'{ph.name}'),
                font_size=sp(13),
                bold=True,
                color=THEME_COLORS['on_surface'],
                halign='right',
                size_hint_x=None,
                width=dp(140),
            ))

            row.add_widget(Label(
                text=ar(ph.address[:30] + ('...' if len(ph.address) > 30 else '')),
                font_size=sp(11),
                color=THEME_COLORS['on_surface_variant'],
                halign='right',
                size_hint_x=None,
                width=dp(180),
            ))

            call_btn = Button(
                text=ar(f'📞 {ph.phone}'),
                font_size=sp(11),
                size_hint=(None, None),
                size=(dp(100), dp(36)),
                background_color=THEME_COLORS['primary'],
                color=THEME_COLORS['on_primary'],
            )
            call_btn.bind(on_press=lambda *a, p=ph.phone: self._call_pharmacy(p))
            row.add_widget(call_btn)

            self.all_container.add_widget(row)

    def _call_pharmacy(self, phone: str):
        """الاتصال بالصيدلية"""
        try:
            from plyer import call
            call.makecall(phone)
        except Exception:
            self.app.show_toast(ar(f'الاتصال بـ {phone}'))

    def _get_rotation_text(self, rot_type: str) -> str:
        mapping = {'weekly': ar('أسبوعي'), 'daily': ar('يومي'), 'monthly': ar('شهري')}
        return mapping.get(rot_type, ar('أسبوعي'))

    def _get_day_text(self, day: int) -> str:
        days = [ar('الأحد'), ar('الإثنين'), ar('الثلاثاء'), ar('الأربعاء'), ar('الخميس'), ar('الجمعة'), ar('السبت')]
        return days[day] if 0 <= day <= 6 else ar('الأحد')

    def _on_rotation_change(self, spinner, text):
        mapping = {ar('أسبوعي'): 'weekly', ar('يومي'): 'daily', ar('شهري'): 'monthly'}
        pharmacy_garde_manager.update_config({'rotation_type': mapping.get(text, 'weekly')})
        self._refresh()

    def _on_day_change(self, spinner, text):
        days = {ar('الأحد'): 0, ar('الإثنين'): 1, ar('الثلاثاء'): 2, ar('الأربعاء'): 3, ar('الخميس'): 4, ar('الجمعة'): 5, ar('السبت'): 6}
        pharmacy_garde_manager.update_config({'change_day': days.get(text, 0)})
        self._refresh()

    def _on_hour_change(self, instance, text):
        try:
            hour = int(text) if text else 20
            if 0 <= hour <= 23:
                pharmacy_garde_manager.update_config({'change_hour': hour})
                self._refresh()
        except ValueError:
            pass

    def _show_add_pharmacy(self, *args):
        """نافذة إضافة صيدلية"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.textinput import TextInput
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(20), size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))

        fields = {}
        for label, hint, key in [
            (ar('الاسم:'), ar('صيدلية...'), 'name'),
            (ar('العنوان:'), ar('العنوان الكامل...'), 'address'),
            (ar('الهاتف:'), ar('05 XX XX XX XX'), 'phone'),
            (ar('خط العرض:'), ar('35.1681'), 'lat'),
            (ar('خط الطول:'), ar('-2.9335'), 'lon'),
        ]:
            content.add_widget(Label(text=label, size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
            inp = TextInput(hint_text=hint, multiline=False, font_size=sp(14), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
            fields[key] = inp
            content.add_widget(inp)

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        save = Button(text=ar('إضافة'), bold=True, background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
        btn_row.add_widget(cancel)
        btn_row.add_widget(save)
        content.add_widget(btn_row)

        popup = Popup(title=ar('إضافة صيدلية'), content=content, size_hint=(0.95, 0.85))

        def do_save(*a):
            try:
                lat = float(fields['lat'].text)
                lon = float(fields['lon'].text)
            except ValueError:
                self.app.show_toast(ar('إحداثيات غير صحيحة'))
                return

            ph = Pharmacy(
                id=0,
                name=fields['name'].text.strip(),
                address=fields['address'].text.strip(),
                phone=fields['phone'].text.strip(),
                lat=lat,
                lon=lon,
            )

            if not ph.name or not ph.address or not ph.phone:
                self.app.show_toast(ar('جميع الحقول مطلوبة'))
                return

            pharmacy_garde_manager.add_pharmacy(ph)
            self._refresh()
            popup.dismiss()
            self.app.show_toast(ar('تمت الإضافة'))

        save.bind(on_press=do_save)
        cancel.bind(on_press=popup.dismiss)
        popup.open()

    def _show_edit_pharmacies(self, *args):
        """نافذة تعديل قائمة الصيدليات"""
        from kivy.uix.popup import Popup
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button

        pharmacies = get_all_pharmacies()

        content = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None, padding=dp(8))
        content.bind(minimum_height=content.setter('height'))

        for ph in pharmacies:
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(8))

            row.add_widget(Label(
                text=ar(f'{ph.name} - {ph.phone}'),
                font_size=sp(13),
                color=THEME_COLORS['on_surface'],
                halign='right',
            ))

            edit_btn = Button(text=ar('✏️'), size_hint_x=None, width=dp(50), background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
            edit_btn.bind(on_press=lambda *a, p=ph: self._edit_pharmacy(p))
            delete_btn = Button(text=ar('🗑️'), size_hint_x=None, width=dp(50), background_color=[1, 0.2, 0.2, 0.1], color=THEME_COLORS['error'])
            delete_btn.bind(on_press=lambda *a, pid=ph.id: self._delete_pharmacy(pid))

            row.add_widget(edit_btn)
            row.add_widget(delete_btn)

            with row.canvas.before:
                Color(*THEME_COLORS['surface'])
                row.bg = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(10)])
                row.bind(pos=lambda *a: setattr(row.bg, 'pos', row.pos),
                         size=lambda *a: setattr(row.bg, 'size', row.size))

            content.add_widget(row)

        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll.add_widget(content)

        popup = Popup(title=ar('تعديل الصيدليات'), content=scroll, size_hint=(0.95, 0.8))
        popup.open()

    def _edit_pharmacy(self, pharmacy: Pharmacy):
        """تعديل صيدلية"""
        # مشابه لـ _show_add_pharmacy لكن مع قيم افتراضية
        self.app.show_toast(ar('قيد التطوير'))

    def _delete_pharmacy(self, pharmacy_id: int):
        """حذف صيدلية"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(text=ar('هل تريد حذف هذه الصيدلية؟'), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='center'))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('حذف'), background_color=THEME_COLORS['error'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('تأكيد الحذف'), content=content, size_hint=(0.8, 0.4))

        def do_delete(*a):
            pharmacy_garde_manager.delete_pharmacy(pharmacy_id)
            self._refresh()
            popup.dismiss()
            self.app.show_toast(ar('تم الحذف'))

        cancel.bind(on_press=popup.dismiss)
        confirm.bind(on_press=do_delete)
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)
        popup.open()

    def _reset_to_default(self, *args):
        """استعادة الصيدليات الافتراضية"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(text=ar('استعادة قائمة الصيدليات الافتراضية للناظور؟\nسيتم حذف أي تعديلات قمت بها.'), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='center'))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('استعادة'), background_color=THEME_COLORS['warning'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('استعادة الافتراضي'), content=content, size_hint=(0.8, 0.4))

        def do_reset(*a):
            from mustaqbal.constants import NADOR_PHARMACIES
            pharmacy_garde_manager.pharmacies = [Pharmacy(**p) for p in NADOR_PHARMACIES]
            pharmacy_garde_manager.save_custom_data()
            self._refresh()
            popup.dismiss()
            self.app.show_toast(ar('تمت الاستعادة'))

        cancel.bind(on_press=popup.dismiss)
        confirm.bind(on_press=do_reset)
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)
        popup.open()