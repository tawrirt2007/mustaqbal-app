"""
شاشة العائلة والفريق
"""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle

from mustaqbal.screens.base import BaseScreen
from mustaqbal.widgets.animated_card import AnimatedCard
from mustaqbal.utils.arabic import ar
from mustaqbal.constants import THEME_COLORS, MemberRole
from mustaqbal.models.dataclasses import Member


class FamilyScreen(BaseScreen):
    """شاشة العائلة والفريق"""

    def __init__(self, app_instance, **kwargs):
        super().__init__(app_instance, **kwargs)
        self.name = 'family'
        self._build_ui()

    def _build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # رأس مع زر إضافة
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(16), spacing=dp(10))
        header.add_widget(Label(
            text=ar('👥 العائلة والفريق'),
            font_size=sp(20),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_x=None,
            width=dp(200),
        ))

        add_btn = Button(
            text=ar('+ عضو'),
            font_size=sp(14),
            bold=True,
            size_hint=(None, None),
            size=(dp(80), dp(40)),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        add_btn.bind(on_press=self._show_add_member)
        header.add_widget(add_btn)

        main_layout.add_widget(header)

        # قائمة الأعضاء
        self.scroll = ScrollView(do_scroll_x=False, do_scroll_y=True, bar_width=dp(4))
        self.members_container = BoxLayout(
            orientation='vertical',
            spacing=dp(12),
            padding=dp(16),
            size_hint_y=None,
        )
        self.members_container.bind(minimum_height=self.members_container.setter('height'))
        self.scroll.add_widget(self.members_container)
        main_layout.add_widget(self.scroll)

        # بطاقة ميزانية مشتركة (قريباً)
        shared_card = AnimatedCard(
            title=ar('💰 ميزانية مشتركة'),
            subtitle=ar('قريباً: تتبع مصروفات العائلة معاً'),
            size_hint_y=None,
            height=dp(80),
        )
        main_layout.add_widget(shared_card)

        self.add_widget(main_layout)

    def refresh(self):
        """تحديث قائمة الأعضاء"""
        self.members_container.clear_widgets()

        if not self.app.state.members:
            empty = Label(
                text=ar('لا يوجد أعضاء بعد\nاضغط "+ عضو" لإضافة أول فرد'),
                font_size=sp(14),
                color=THEME_COLORS['on_surface_variant'],
                halign='center',
                size_hint_y=None,
                height=dp(80),
            )
            self.members_container.add_widget(empty)
            return

        for member in self.app.state.members:
            self.members_container.add_widget(self._create_member_widget(member))

    def _create_member_widget(self, member):
        """إنشاء ويدجت عضو"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from kivy.uix.widget import Widget
        from kivy.graphics import Color, RoundedRectangle
        from kivy.metrics import dp, sp

        role_map = {r.value: r for r in MemberRole}
        role = role_map.get(member.role, MemberRole.OTHER)

        card = BoxLayout(orientation='horizontal', spacing=dp(12), size_hint_y=None, height=dp(70))

        with card.canvas.before:
            Color(*THEME_COLORS['surface'])
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
            card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                      size=lambda *a: setattr(card.bg, 'size', card.size))

        # صورة رمزية
        avatar = Label(
            text=member.initial,
            font_size=sp(24),
            bold=True,
            color=THEME_COLORS['bg_deep'],
            size_hint=(None, None),
            size=(dp(50), dp(50)),
            halign='center',
            valign='middle',
        )
        with avatar.canvas.before:
            Color(*[int(member.avatar_color.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)], 1)
            avatar.bg = RoundedRectangle(pos=avatar.pos, size=avatar.size, radius=[dp(25)])
            avatar.bind(pos=lambda *a: setattr(avatar.bg, 'pos', avatar.pos),
                        size=lambda *a: setattr(avatar.bg, 'size', avatar.size))

        card.add_widget(avatar)

        # معلومات
        info_col = BoxLayout(orientation='vertical', spacing=dp(2))

        name_label = Label(
            text=ar(member.name),
            font_size=sp(15),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_y=None,
            height=dp(24),
        )

        role_label = Label(
            text=f'{role.icon} {ar(role.label_ar)}',
            font_size=sp(11),
            color=THEME_COLORS['on_surface_variant'],
            halign='right',
            size_hint_y=None,
            height=dp(18),
        )

        status_color = THEME_COLORS['success'] if member.is_online else THEME_COLORS['on_surface_variant']
        status_label = Label(
            text=ar('🟢 أونلاين' if member.is_online else '⚫ أوفلاين'),
            font_size=sp(11),
            color=status_color,
            halign='right',
            size_hint_y=None,
            height=dp(18),
        )

        info_col.add_widget(name_label)
        info_col.add_widget(role_label)
        info_col.add_widget(status_label)

        # زر القائمة
        menu_btn = Button(
            text='⋮',
            font_size=sp(18),
            size_hint=(None, None),
            size=(dp(44), dp(44)),
            background_color=[0, 0, 0, 0],
            color=THEME_COLORS['on_surface_variant'],
        )
        menu_btn.bind(on_press=lambda *a: self._show_member_menu(member))

        card.add_widget(avatar)
        card.add_widget(info_col)
        card.add_widget(menu_btn)

        with card.canvas.before:
            Color(*THEME_COLORS['surface'])
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
            card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                      size=lambda *a: setattr(card.bg, 'size', card.size))

        return card

    def _show_add_member(self, *args):
        """نافذة إضافة عضو"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.textinput import TextInput
        from kivy.uix.spinner import Spinner
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20), size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))

        content.add_widget(Label(text=ar('الاسم:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        name_input = TextInput(hint_text=ar('أحمد'), multiline=False, font_size=sp(14), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
        content.add_widget(name_input)

        content.add_widget(Label(text=ar('الدور:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        role_spinner = Spinner(
            text=ar('زوج/ة'),
            values=[ar(r.label_ar) for r in MemberRole],
            font_size=sp(14),
        )
        content.add_widget(role_spinner)

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        save = Button(text=ar('إضافة'), bold=True, background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
        btn_row.add_widget(cancel)
        btn_row.add_widget(save)
        content.add_widget(btn_row)

        popup = Popup(title=ar('عضو جديد'), content=content, size_hint=(0.8, 0.5))

        def do_save(*a):
            if not name_input.text.strip():
                self.app.show_toast(ar('أدخل الاسم'))
                return

            role_map = {ar(r.label_ar): r.value for r in MemberRole}

            new_member = Member(
                name=name_input.text.strip(),
                role=role_map.get(role_spinner.text, 'other'),
                avatar_color=THEME_COLORS['primary'],
            )

            self.app.state.members.append(new_member)
            self.app.save_state()
            self.refresh()
            popup.dismiss()
            self.app.show_toast(ar('تم إضافة العضو'))

        save.bind(on_press=do_save)
        cancel.bind(on_press=popup.dismiss)
        popup.open()

    def _show_member_menu(self, member):
        """قائمة خيارات العضو"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button

        content = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(16))

        edit = Button(text=ar('✏️ تعديل'), size_hint_y=None, height=dp(50), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        delete = Button(text=ar('🗑️ حذف'), size_hint_y=None, height=dp(50), background_color=[1, 0.2, 0.2, 0.1], color=THEME_COLORS['error'])

        popup = Popup(title=ar('خيارات'), content=content, size_hint=(0.7, 0.4))

        def do_delete(*a):
            popup.dismiss()
            self._confirm_delete_member(member)

        edit.bind(on_press=lambda *a: (popup.dismiss(), self.app.show_toast(ar('قريباً'))))
        delete.bind(on_press=do_delete)
        content.add_widget(edit)
        content.add_widget(delete)
        popup.open()

    def _confirm_delete_member(self, member):
        """تأكيد حذف عضو"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(text=ar(f'حذف {member.name}؟'), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='center'))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('حذف'), background_color=THEME_COLORS['error'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('تأكيد'), content=content, size_hint=(0.8, 0.4))

        def do_delete(*a):
            self.app.state.members = [m for m in self.app.state.members if m.id != member.id]
            self.app.save_state()
            self.refresh()
            popup.dismiss()
            self.app.show_toast(ar('تم الحذف'))

        cancel.bind(on_press=popup.dismiss)
        confirm.bind(on_press=do_delete)
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)
        popup.open()