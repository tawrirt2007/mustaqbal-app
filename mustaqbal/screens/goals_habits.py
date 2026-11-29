"""
شاشة الأهداف والعادات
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
from mustaqbal.utils.arabic import ar, ar_currency
from mustaqbal.constants import THEME_COLORS
from mustaqbal.models.dataclasses import Goal, Habit


class GoalsHabitsScreen(BaseScreen):
    """شاشة الأهداف والعادات"""

    def __init__(self, app_instance, **kwargs):
        super().__init__(app_instance, **kwargs)
        self.name = 'goals_habits'
        self._tab = 'goals'  # goals, habits
        self._build_ui()

    def _build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # تبويبات
        tab_bar = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(4), padding=dp(16))

        self.goals_tab_btn = Button(
            text=ar('🎯 أهداف'),
            font_size=sp(14),
            bold=True,
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        self.habits_tab_btn = Button(
            text=ar('🌿 عادات'),
            font_size=sp(14),
            bold=True,
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )

        self.goals_tab_btn.bind(on_press=lambda *a: self._switch_tab('goals'))
        self.habits_tab_btn.bind(on_press=lambda *a: self._switch_tab('habits'))

        tab_bar.add_widget(self.goals_tab_btn)
        tab_bar.add_widget(self.habits_tab_btn)
        main_layout.add_widget(tab_bar)

        # محتوى التبويبات
        self.content_area = BoxLayout(orientation='vertical')
        main_layout.add_widget(self.content_area)

        self.add_widget(main_layout)

        # بناء التبويب الأول
        self._build_goals_tab()
        self._build_habits_tab()

    def _switch_tab(self, tab):
        self._tab = tab
        if tab == 'goals':
            self.goals_tab_btn.background_color = THEME_COLORS['primary']
            self.goals_tab_btn.color = THEME_COLORS['on_primary']
            self.habits_tab_btn.background_color = THEME_COLORS['surface_variant']
            self.habits_tab_btn.color = THEME_COLORS['on_surface']
            self.content_area.clear_widgets()
            self.content_area.add_widget(self.goals_scroll)
        else:
            self.goals_tab_btn.background_color = THEME_COLORS['surface_variant']
            self.goals_tab_btn.color = THEME_COLORS['on_surface']
            self.habits_tab_btn.background_color = THEME_COLORS['primary']
            self.habits_tab_btn.color = THEME_COLORS['on_primary']
            self.content_area.clear_widgets()
            self.content_area.add_widget(self.habits_scroll)

    def _build_goals_tab(self):
        """بناء تبويب الأهداف"""
        self.goals_scroll = ScrollView(do_scroll_x=False, do_scroll_y=True, bar_width=dp(4))

        self.goals_container = BoxLayout(
            orientation='vertical',
            spacing=dp(12),
            padding=dp(16),
            size_hint_y=None,
        )
        self.goals_container.bind(minimum_height=self.goals_container.setter('height'))
        self.goals_scroll.add_widget(self.goals_container)

        # زر إضافة هدف
        add_btn = Button(
            text=ar('+ هدف جديد'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        add_btn.bind(on_press=self._show_add_goal)
        self.goals_container.add_widget(add_btn)

    def _build_habits_tab(self):
        """بناء تبويب العادات"""
        self.habits_scroll = ScrollView(do_scroll_x=False, do_scroll_y=True, bar_width=dp(4))

        self.habits_container = BoxLayout(
            orientation='vertical',
            spacing=dp(12),
            padding=dp(16),
            size_hint_y=None,
        )
        self.habits_container.bind(minimum_height=self.habits_container.setter('height'))
        self.habits_scroll.add_widget(self.habits_container)

    def refresh(self):
        """تحديث البيانات"""
        self._refresh_goals()
        self._refresh_habits()

    def _refresh_goals(self):
        """تحديث قائمة الأهداف"""
        self.goals_container.clear_widgets()

        # زر إضافة
        add_btn = Button(
            text=ar('+ هدف جديد'),
            font_size=sp(14),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        add_btn.bind(on_press=self._show_add_goal)
        self.goals_container.add_widget(add_btn)

        if not self.app.state.goals:
            empty = Label(
                text=ar('لا توجد أهداف بعد\nاضغط "+ هدف جديد" للبدء'),
                font_size=sp(14),
                color=THEME_COLORS['on_surface_variant'],
                halign='center',
                size_hint_y=None,
                height=dp(80),
            )
            self.goals_container.add_widget(empty)
            return

        for goal in self.app.state.goals:
            self.goals_container.add_widget(self._create_goal_widget(goal))

    def _create_goal_widget(self, goal):
        """إنشاء ويدجت هدف"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from kivy.uix.widget import Widget
        from kivy.graphics import Color, RoundedRectangle
        from kivy.metrics import dp, sp

        card = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None, padding=dp(12))
        card.bind(minimum_height=card.setter('height'))

        with card.canvas.before:
            Color(*THEME_COLORS['surface'])
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
            card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                      size=lambda *a: setattr(card.bg, 'size', card.size))

        # رأس الهدف
        header = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(8))
        title_label = Label(
            text=ar(goal.title),
            font_size=sp(15),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_x=None,
            width=dp(200),
        )
        pct_label = Label(
            text=f'{goal.progress_percent:.0f}%',
            font_size=sp(14),
            bold=True,
            color=THEME_COLORS['primary'],
            halign='left',
        )
        header.add_widget(title_label)
        header.add_widget(pct_label)
        card.add_widget(header)

        # شريط التقدم
        progress_bar = BoxLayout(size_hint_y=None, height=dp(10))
        with progress_bar.canvas.before:
            Color(*THEME_COLORS['surface_variant'])
            progress_bar.bg = RoundedRectangle(pos=progress_bar.pos, size=progress_bar.size, radius=[dp(5)])
            progress_bar.bind(pos=lambda *a: setattr(progress_bar.bg, 'pos', progress_bar.pos),
                              size=lambda *a: setattr(progress_bar.bg, 'size', progress_bar.size))

        progress_fill = Widget(size_hint_x=goal.progress_percent / 100)
        with progress_fill.canvas:
            Color(*THEME_COLORS['primary'])
            progress_fill.rect = RoundedRectangle(pos=progress_fill.pos, size=progress_fill.size, radius=[dp(5)])
            progress_fill.bind(pos=lambda *a: setattr(progress_fill.rect, 'pos', progress_fill.pos),
                               size=lambda *a: setattr(progress_fill.rect, 'size', progress_fill.size))

        progress_bar.add_widget(progress_fill)
        card.add_widget(progress_bar)

        # معلومات الهدف
        info_row = BoxLayout(size_hint_y=None, height=dp(24), spacing=dp(16))

        current_text = ar(f'المحقق: {ar_currency(goal.current_amount, self.app.finance.currency)}')
        target_text = ar(f'الهدف: {ar_currency(goal.target_amount, self.app.finance.currency)}')
        remaining_text = ar(f'المتبقي: {ar_currency(goal.remaining_amount, self.app.finance.currency)}')

        info1 = Label(text=current_text, font_size=sp(11), color=THEME_COLORS['on_surface_variant'], halign='right', size_hint_x=None, width=dp(120))
        info2 = Label(text=target_text, font_size=sp(11), color=THEME_COLORS['on_surface_variant'], halign='right', size_hint_x=None, width=dp(120))
        info3 = Label(text=remaining_text, font_size=sp(11), color=THEME_COLORS['on_surface_variant'], halign='right', size_hint_x=None, width=dp(120))

        if goal.days_remaining is not None:
            days_text = ar(f'{goal.days_remaining} يوم متبقي' if goal.days_remaining > 0 else 'انتهى الموعد')
            info3.text = days_text
            info3.color = THEME_COLORS['error'] if goal.days_remaining <= 0 else THEME_COLORS['warning']

        info_row.add_widget(info1)
        info_row.add_widget(info2)
        info_row.add_widget(info3)
        card.add_widget(info_row)

        # زر إضافة مبلغ
        add_amount_btn = Button(
            text=ar('+ إضافة مبلغ'),
            font_size=sp(12),
            size_hint_y=None,
            height=dp(36),
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        add_amount_btn.bind(on_press=lambda *a: self._show_add_to_goal(goal))
        card.add_widget(add_amount_btn)

        # زر القائمة
        menu_btn = Button(
            text='⋮',
            font_size=sp(18),
            size_hint_y=None,
            height=dp(36),
            background_color=[0, 0, 0, 0],
            color=THEME_COLORS['on_surface_variant'],
        )
        menu_btn.bind(on_press=lambda *a: self._show_goal_menu(goal))

        # وضع الزر في الزاوية
        menu_row = BoxLayout()
        menu_row.add_widget(Widget())
        menu_row.add_widget(menu_btn)
        card.add_widget(menu_row)

        # خلفية البطاقة
        with card.canvas.before:
            Color(*THEME_COLORS['surface'])
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
            card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                      size=lambda *a: setattr(card.bg, 'size', card.size))

        return card

    def _show_add_goal(self, *args):
        """نافذة إضافة هدف"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.textinput import TextInput
        from kivy.uix.spinner import Spinner
        from kivy.uix.button import Button
        from kivy.uix.label import Label
        from kivy.metrics import dp, sp

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20), size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))

        content.add_widget(Label(text=ar('عنوان الهدف:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        title_input = TextInput(hint_text=ar('مثال: حج، سيارة، طوارئ'), multiline=False, font_size=sp(14), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
        content.add_widget(title_input)

        content.add_widget(Label(text=ar('المبلغ المستهدف:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        target_input = TextInput(hint_text=ar('10000'), input_filter='float', multiline=False, font_size=sp(14), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
        content.add_widget(target_input)

        content.add_widget(Label(text=ar('المبلغ الحالي:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        current_input = TextInput(hint_text=ar('0'), input_filter='float', multiline=False, font_size=sp(14), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
        content.add_widget(current_input)

        content.add_widget(Label(text=ar('تاريخ الاستحقاق:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        deadline_input = TextInput(hint_text=ar('YYYY-MM-DD (اختياري)'), multiline=False, font_size=sp(14), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
        content.add_widget(deadline_input)

        content.add_widget(Label(text=ar('النوع:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        category_spinner = Spinner(
            text=ar('عام'),
            values=[ar('طوارئ'), ar('حج'), ar('استثمار'), ar('شراء'), ar('تعليم'), ar('عام')],
            font_size=sp(14),
        )
        content.add_widget(category_spinner)

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        save = Button(text=ar('إنشاء'), bold=True, background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
        btn_row.add_widget(cancel)
        btn_row.add_widget(save)
        content.add_widget(btn_row)

        popup = Popup(title=ar('هدف جديد'), content=content, size_hint=(0.95, 0.85))

        def do_save(*a):
            try:
                target = float(target_input.text)
                current = float(current_input.text) if current_input.text else 0
            except ValueError:
                self.app.show_toast(ar('مبالغ غير صالحة'))
                return

            if not title_input.text.strip():
                self.app.show_toast(ar('أدخل عنوان الهدف'))
                return

            cat_map = {ar('طوارئ'): 'emergency', ar('حج'): 'hajj', ar('استثمار'): 'investment', ar('شراء'): 'purchase', ar('تعليم'): 'education', ar('عام'): 'general'}

            from mustaqbal.models.dataclasses import Goal
            goal = Goal(
                title=title_input.text.strip(),
                target_amount=target,
                current_amount=current,
                deadline=deadline_input.text if deadline_input.text else '',
                category=cat_map.get(category_spinner.text, 'general'),
            )

            self.app.state.goals.insert(0, goal)
            self.app.save_state()
            self._refresh_goals()
            popup.dismiss()
            self.app.show_toast(ar('تم إنشاء الهدف'))

        save.bind(on_press=do_save)
        cancel.bind(on_press=popup.dismiss)

        popup.open()

    def _show_add_to_goal(self, goal):
        """إضافة مبلغ لهدف"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.textinput import TextInput
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(text=ar(f'إضافة لـ: {goal.title}'), font_size=sp(16), color=THEME_COLORS['on_surface']))
        content.add_widget(Label(text=ar(f'المتبقي: {ar_currency(goal.remaining_amount, self.app.finance.currency)}'), font_size=sp(14), color=THEME_COLORS['primary']))

        amount_input = TextInput(hint_text=ar('المبلغ'), input_filter='float', multiline=False, font_size=sp(16), background_color=THEME_COLORS['surface'], foreground_color=THEME_COLORS['on_surface'])
        content.add_widget(amount_input)

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        save = Button(text=ar('إضافة'), bold=True, background_color=THEME_COLORS['primary'], color=THEME_COLORS['on_primary'])
        btn_row.add_widget(cancel)
        btn_row.add_widget(save)
        content.add_widget(btn_row)

        popup = Popup(title=ar('إضافة للهدف'), content=content, size_hint=(0.8, 0.4))

        def do_add(*a):
            try:
                amount = float(amount_input.text)
            except ValueError:
                self.app.show_toast(ar('مبلغ غير صالح'))
                return

            goal.current_amount += amount
            goal.updated_at = self.app.now_iso
            if goal.current_amount >= goal.target_amount and not goal.is_completed:
                goal.is_completed = True
                goal.completed_at = self.app.now_iso

            self.app.save_state()
            self._refresh_goals()
            popup.dismiss()
            self.app.show_toast(ar('تمت الإضافة'))

        save.bind(on_press=do_add)
        cancel.bind(on_press=popup.dismiss)
        popup.open()

    def _show_goal_menu(self, goal):
        """قائمة خيارات الهدف"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button

        content = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(16))

        edit = Button(text=ar('✏️ تعديل'), size_hint_y=None, height=dp(50), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        delete = Button(text=ar('🗑️ حذف'), size_hint_y=None, height=dp(50), background_color=[1, 0.2, 0.2, 0.1], color=THEME_COLORS['error'])

        popup = Popup(title=ar('خيارات'), content=content, size_hint=(0.7, 0.4))

        def do_edit(*a):
            popup.dismiss()
            # TODO: تعديل الهدف
            self.app.show_toast(ar('قريباً'))

        def do_delete(*a):
            popup.dismiss()
            self._confirm_delete_goal(goal)

        edit.bind(on_press=do_edit)
        delete.bind(on_press=do_delete)
        content.add_widget(edit)
        content.add_widget(delete)
        popup.open()

    def _confirm_delete_goal(self, goal):
        """تأكيد حذف الهدف"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(text=ar(f'حذف الهدف: {goal.title}؟'), font_size=sp(14), color=THEME_COLORS['on_surface'], halign='center'))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('حذف'), background_color=THEME_COLORS['error'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('تأكيد'), content=content, size_hint=(0.8, 0.4))

        def do_delete(*a):
            self.app.state.goals = [g for g in self.app.state.goals if g.id != goal.id]
            self.app.save_state()
            self._refresh_goals()
            popup.dismiss()
            self.app.show_toast(ar('تم الحذف'))

        cancel.bind(on_press=popup.dismiss)
        confirm.bind(on_press=do_delete)
        btn_row.add_widget(cancel)
        btn_row.add_widget(confirm)
        content.add_widget(btn_row)
        popup.open()

    def _refresh_habits(self):
        """تحديث العادات"""
        self.habits_container.clear_widgets()

        today = self.app.today_str

        if not self.app.state.habits:
            # إنشاء عادات افتراضية
            default_habits = [
                {'id': 'prayer', 'name': 'الصلاة', 'icon': '🕌', 'target': 5, 'unit': 'صلاة'},
                {'id': 'quran', 'name': 'قراءة قرآن', 'icon': '📖', 'target': 1, 'unit': 'جزء'},
                {'id': 'water', 'name': 'شرب الماء', 'icon': '💧', 'target': 8, 'unit': 'كوب'},
                {'id': 'walk', 'name': 'مشي', 'icon': '🚶', 'target': 30, 'unit': 'دقيقة'},
            ]
            for h in default_habits:
                habit = Habit(**h)
                habit.completed_dates = [today] if h['id'] in ['prayer', 'water'] else []
                habit.streak = 15 if h['id'] == 'prayer' else (3 if h['id'] == 'water' else 0)
                self.app.state.habits.append(habit)
            self.app.save_state()

        for habit in self.app.state.habits:
            self.habits_container.add_widget(self._create_habit_widget(habit))

    def _create_habit_widget(self, habit):
        """إنشاء ويدجت عادة"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from kivy.uix.widget import Widget
        from kivy.graphics import Color, RoundedRectangle
        from kivy.metrics import dp, sp

        today = self.app.today_str
        is_done = today in habit.completed_dates

        card = BoxLayout(orientation='horizontal', spacing=dp(12), size_hint_y=None, height=dp(70))

        with card.canvas.before:
            Color(*THEME_COLORS['success'] if is_done else THEME_COLORS['surface_variant'], 0.8)
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
            card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                      size=lambda *a: setattr(card.bg, 'size', card.size))

        # أيقونة
        icon_label = Label(
            text=habit.icon,
            font_size=sp(28),
            size_hint=(None, None),
            size=(dp(60), dp(60)),
            halign='center',
            valign='middle',
        )

        # معلومات
        info_col = BoxLayout(orientation='vertical', spacing=dp(2))

        name_label = Label(
            text=ar(habit.name),
            font_size=sp(15),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            size_hint_y=None,
            height=dp(24),
        )

        progress_text = ar(f'{len([d for d in habit.completed_dates if d <= today])} / {habit.target} {habit.unit} اليوم')
        progress_label = Label(
            text=progress_text,
            font_size=sp(11),
            color=THEME_COLORS['on_surface_variant'],
            halign='right',
            size_hint_y=None,
            height=dp(18),
        )

        streak_label = Label(
            text=ar(f'🔥 سلسلة: {habit.streak} يوم'),
            font_size=sp(11),
            color=THEME_COLORS['secondary'],
            halign='right',
            size_hint_y=None,
            height=dp(18),
        )

        info_col.add_widget(name_label)
        info_col.add_widget(progress_label)
        info_col.add_widget(streak_label)

        # زر إكمال
        toggle_btn = Button(
            text=ar('✅ مكتمل' if is_done else '⭕ إنجاز'),
            font_size=sp(12),
            bold=True,
            size_hint=(None, None),
            size=(dp(100), dp(44)),
            background_color=THEME_COLORS['success'] if is_done else THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        toggle_btn.bind(on_press=lambda *a: self._toggle_habit(habit))

        card.add_widget(icon_label)
        card.add_widget(info_col)
        card.add_widget(toggle_btn)

        with card.canvas.before:
            Color(*THEME_COLORS['surface'])
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
            card.bind(pos=lambda *a: setattr(card.bg, 'pos', card.pos),
                      size=lambda *a: setattr(card.bg, 'size', card.size))

        return card

    def _toggle_habit(self, habit):
        """تبديل حالة العادة"""
        today = self.app.today_str
        habit.toggle_today()
        habit.updated_at = self.app.now_iso
        self.app.save_state()
        self._refresh_habits()
        self.app.show_toast(ar(f'{"أُلغي" if today not in habit.completed_dates else "تم"} {habit.name}'))