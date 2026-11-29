"""
شاشة المعاملات المالية الكاملة
"""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.metrics import dp, sp
from kivy.clock import Clock

from mustaqbal.screens.base import BaseScreen
from mustaqbal.widgets.animated_card import AnimatedCard
from mustaqbal.utils.arabic import ar, ar_currency
from mustaqbal.constants import THEME_COLORS, TransactionCategory, TransactionType
from mustaqbal.models.dataclasses import Transaction


class TransactionsScreen(BaseScreen):
    """شاشة المعاملات"""

    def __init__(self, app_instance, **kwargs):
        super().__init__(app_instance, **kwargs)
        self.name = 'transactions'
        self._filter_type = 'all'  # all, income, expense
        self._filter_category = 'all'
        self._build_ui()

    def _build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # شريط التصفية
        filter_bar = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10), padding=dp(10))

        self.filter_type_spinner = Spinner(
            text=ar('الكل'),
            values=[ar('الكل'), ar('دخل'), ar('مصروف')],
            size_hint_x=None,
            width=dp(100),
            font_size=sp(13),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        self.filter_type_spinner.bind(text=self._on_filter_type_change)

        self.filter_category_spinner = Spinner(
            text=ar('جميع التصنيفات'),
            values=[ar('جميع التصنيفات')] + [ar(cat.label_ar) for cat in TransactionCategory],
            size_hint_x=None,
            width=dp(150),
            font_size=sp(13),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        self.filter_category_spinner.bind(text=self._on_filter_category_change)

        filter_bar.add_widget(Label(text=ar('النوع:'), size_hint_x=None, width=dp(50), font_size=sp(13), color=THEME_COLORS['on_surface']))
        filter_bar.add_widget(self.filter_type_spinner)
        filter_bar.add_widget(Label(text=ar('التصنيف:'), size_hint_x=None, width=dp(80), font_size=sp(13), color=THEME_COLORS['on_surface']))
        filter_bar.add_widget(self.filter_category_spinner)

        main_layout.add_widget(filter_bar)

        # قائمة المعاملات
        self.scroll = ScrollView(do_scroll_x=False, do_scroll_y=True, bar_width=dp(4))
        self.transactions_container = BoxLayout(
            orientation='vertical',
            spacing=dp(8),
            padding=dp(16),
            size_hint_y=None,
        )
        self.transactions_container.bind(minimum_height=self.transactions_container.setter('height'))
        self.scroll.add_widget(self.transactions_container)
        main_layout.add_widget(self.scroll)

        # زر إضافة معاملة عائم
        from kivy.uix.floatlayout import FloatLayout
        from kivy.uix.button import Button

        float_layout = FloatLayout()
        self.add_btn = Button(
            text=ar('+ معاملة'),
            font_size=sp(16),
            bold=True,
            size_hint=(None, None),
            size=(dp(160), dp(50)),
            pos_hint={'right': 0.95, 'y': 0.05},
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        self.add_btn.bind(on_press=self._show_add_transaction)
        with self.add_btn.canvas.before:
            from kivy.graphics import Color, RoundedRectangle
            Color(*THEME_COLORS['primary'])
            self.add_btn.bg = RoundedRectangle(pos=self.add_btn.pos, size=self.add_btn.size, radius=[dp(25)])
            self.add_btn.bind(pos=lambda *a: setattr(self.add_btn.bg, 'pos', self.add_btn.pos),
                              size=lambda *a: setattr(self.add_btn.bg, 'size', self.add_btn.size))

        float_layout.add_widget(self.add_btn)
        main_layout.add_widget(float_layout)

        self.add_widget(main_layout)

    def _on_filter_type_change(self, spinner, text):
        mapping = {ar('الكل'): 'all', ar('دخل'): 'income', ar('مصروف'): 'expense'}
        self._filter_type = mapping.get(text, 'all')
        self.refresh()

    def _on_filter_category_change(self, spinner, text):
        if text == ar('جميع التصنيفات'):
            self._filter_category = 'all'
        else:
            # إيجاد التصنيف بالعربي
            for cat in TransactionCategory:
                if ar(cat.label_ar) == text:
                    self._filter_category = cat.value
                    break
        self.refresh()

    def _show_add_transaction(self, *args):
        """إظهار نافذة إضافة معاملة"""
        self._show_transaction_popup()

    def _show_transaction_popup(self, transaction=None):
        """نافذة إضافة/تعديل معاملة"""
        is_edit = transaction is not None

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20), size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))

        # النوع
        type_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        type_row.add_widget(Label(text=ar('النوع:'), size_hint_x=None, width=dp(80), font_size=sp(14), color=THEME_COLORS['on_surface']))
        type_spinner = Spinner(
            text=ar('مصروف') if not is_edit else (ar('دخل') if transaction.type == 'income' else ar('مصروف')),
            values=[ar('مصروف'), ar('دخل')],
            size_hint_x=None,
            width=dp(120),
            font_size=sp(14),
        )
        type_row.add_widget(type_spinner)
        content.add_widget(type_row)

        # المبلغ
        amount_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        amount_row.add_widget(Label(text=ar('المبلغ:'), size_hint_x=None, width=dp(80), font_size=sp(14), color=THEME_COLORS['on_surface']))
        amount_input = TextInput(
            text=str(transaction.amount) if is_edit else '',
            hint_text=ar('0.00'),
            input_filter='float',
            multiline=False,
            font_size=sp(14),
            size_hint_x=None,
            width=dp(120),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
        )
        amount_row.add_widget(amount_input)
        content.add_widget(amount_row)

        # التاريخ
        date_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        date_row.add_widget(Label(text=ar('التاريخ:'), size_hint_x=None, width=dp(80), font_size=sp(14), color=THEME_COLORS['on_surface']))
        from kivy.uix.textinput import TextInput
        date_input = TextInput(
            text=transaction.date if is_edit else str(self.app.today),
            hint_text=ar('YYYY-MM-DD'),
            multiline=False,
            font_size=sp(14),
            size_hint_x=None,
            width=dp(120),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
        )
        date_row.add_widget(date_input)
        content.add_widget(date_row)

        # التصنيف
        cat_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        cat_row.add_widget(Label(text=ar('التصنيف:'), size_hint_x=None, width=dp(80), font_size=sp(14), color=THEME_COLORS['on_surface']))
        cat_spinner = Spinner(
            text=ar(transaction.category) if is_edit else ar('أخرى'),
            values=[ar(cat.label_ar) for cat in TransactionCategory],
            size_hint_x=None,
            width=dp(120),
            font_size=sp(14),
        )
        cat_row.add_widget(cat_spinner)
        content.add_widget(cat_row)

        # الوصف
        desc_row = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(80), spacing=dp(4))
        desc_row.add_widget(Label(text=ar('الوصف:'), size_hint_y=None, height=dp(24), font_size=sp(14), color=THEME_COLORS['on_surface']))
        desc_input = TextInput(
            text=transaction.description if is_edit else '',
            hint_text=ar('مثال: غداء عمل'),
            multiline=True,
            font_size=sp(14),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
        )
        desc_row.add_widget(desc_input)
        content.add_widget(desc_row)

        # الحساب
        acc_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        acc_row.add_widget(Label(text=ar('الحساب:'), size_hint_x=None, width=dp(80), font_size=sp(14), color=THEME_COLORS['on_surface']))
        acc_input = TextInput(
            text=transaction.account if is_edit else 'نقدي',
            hint_text=ar('نقدي / بنكي / آبل باي'),
            multiline=False,
            font_size=sp(14),
            background_color=THEME_COLORS['surface'],
            foreground_color=THEME_COLORS['on_surface'],
        )
        acc_row.add_widget(acc_input)
        content.add_widget(acc_row)

        # أزرار
        btn_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        cancel_btn = Button(
            text=ar('إلغاء'),
            font_size=sp(14),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        save_btn = Button(
            text=ar('حفظ') if not is_edit else ar('تحديث'),
            font_size=sp(14),
            bold=True,
            background_color=THEME_COLORS['primary'],
            color=THEME_COLORS['on_primary'],
        )
        btn_row.add_widget(cancel_btn)
        btn_row.add_widget(save_btn)
        content.add_widget(btn_row)

        popup = Popup(
            title=ar('تعديل معاملة' if is_edit else 'معاملة جديدة'),
            content=content,
            size_hint=(0.95, 0.9),
            auto_dismiss=False,
            background_color=THEME_COLORS['surface'],
        )

        def save(*args):
            try:
                amount = float(amount_input.text)
                if amount <= 0:
                    self.app.show_toast(ar('المبلغ يجب أن يكون أكبر من صفر'))
                    return
            except ValueError:
                self.app.show_toast(ar('مبلغ غير صالح'))
                return

            txn_type = 'income' if type_spinner.text == ar('دخل') else 'expense'
            cat_map = {ar(cat.label_ar): cat.value for cat in TransactionCategory}
            category = cat_map.get(cat_spinner.text, 'other')

            txn = Transaction(
                id=transaction.id if is_edit else None,
                type=txn_type,
                amount=amount,
                date=date_input.text,
                category=category,
                description=desc_input.text,
                account=acc_input.text,
            )

            if is_edit:
                # تحديث المعاملة الموجودة
                for i, t in enumerate(self.app.state.transactions):
                    if t.id == transaction.id:
                        self.app.state.transactions[i] = txn
                        break
            else:
                self.app.state.transactions.insert(0, txn)

            self.app.save_state()
            self.refresh()
            popup.dismiss()
            self.app.show_toast(ar('تم الحفظ بنجاح'))

        save_btn.bind(on_press=save)
        cancel_btn.bind(on_press=popup.dismiss)

        popup.open()

    def refresh(self):
        """تحديث قائمة المعاملات"""
        self.transactions_container.clear_widgets()

        # تصفية المعاملات
        filtered = self.app.state.transactions

        if self._filter_type != 'all':
            filtered = [t for t in filtered if t.type == self._filter_type]

        if self._filter_category != 'all':
            filtered = [t for t in filtered if t.category == self._filter_category]

        if not filtered:
            empty = Label(
                text=ar('لا توجد معاملات تطابق الفلترة'),
                font_size=sp(14),
                color=THEME_COLORS['on_surface_variant'],
                size_hint_y=None,
                height=dp(60),
            )
            self.transactions_container.add_widget(empty)
            return

        # أيقونات وأسماء الفئات
        cat_icons = {
            'salary': '💰', 'food': '🍽️', 'transport': '🚌',
            'shopping': '🛍️', 'bills': '📄', 'health': '🏥',
            'education': '📚', 'charity': '🤲', 'investment': '📈', 'other': '📦'
        }
        cat_names = {
            'salary': 'راتب', 'food': 'طعام', 'transport': 'تنقل',
            'shopping': 'تسوق', 'bills': 'فواتير', 'health': 'صحة',
            'education': 'تعليم', 'charity': 'صدقة', 'investment': 'استثمار', 'other': 'أخرى'
        }

        for txn in filtered:
            txn_widget = self._create_transaction_widget(txn, cat_icons, cat_names)
            self.transactions_container.add_widget(txn_widget)

    def _create_transaction_widget(self, txn, cat_icons, cat_names):
        """إنشاء ويدجت معاملة"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from kivy.uix.widget import Widget
        from kivy.graphics import Color, RoundedRectangle, Line
        from kivy.metrics import dp, sp

        row = BoxLayout(orientation='horizontal', spacing=dp(12), size_hint_y=None, height=dp(64))

        # أيقونة الفئة
        icon = cat_icons.get(txn.category, '📦')
        bg_color = THEME_COLORS['success'] if txn.type == 'income' else THEME_COLORS['error']

        icon_widget = Label(
            text=icon,
            font_size=sp(22),
            color=bg_color,
            size_hint=(None, None),
            size=(dp(44), dp(44)),
            halign='center',
            valign='middle',
        )
        with icon_widget.canvas.before:
            Color(*bg_color, 0.15)
            icon_widget.bg = RoundedRectangle(pos=icon_widget.pos, size=icon_widget.size, radius=[dp(10)])
            icon_widget.bind(pos=lambda *a: setattr(icon_widget.bg, 'pos', icon_widget.pos),
                             size=lambda *a: setattr(icon_widget.bg, 'size', icon_widget.size))

        row.add_widget(icon_widget)

        # معلومات المعاملة
        info_col = BoxLayout(orientation='vertical', spacing=dp(2))

        name_label = Label(
            text=ar(txn.description or cat_names.get(txn.category, 'معاملة')),
            font_size=sp(14),
            bold=True,
            color=THEME_COLORS['on_surface'],
            halign='right',
            valign='middle',
            size_hint_y=None,
            height=dp(24),
            text_size=(None, None),
        )
        name_label.bind(size=lambda *x: setattr(name_label, 'text_size', (name_label.width, None)))

        meta_parts = []
        if txn.category:
            meta_parts.append(cat_names.get(txn.category, txn.category))
        if txn.account:
            meta_parts.append(txn.account)
        meta_parts.append(txn.date)

        meta_label = Label(
            text=ar(' · '.join(meta_parts)),
            font_size=sp(11),
            color=THEME_COLORS['on_surface_variant'],
            halign='right',
            valign='middle',
            size_hint_y=None,
            height=dp(18),
            text_size=(None, None),
        )
        meta_label.bind(size=lambda *x: setattr(meta_label, 'text_size', (meta_label.width, None)))

        info_col.add_widget(name_label)
        info_col.add_widget(meta_label)
        row.add_widget(info_col)

        # المبلغ
        amount_label = Label(
            text=f'{"+" if txn.type == "income" else "-"}{ar_currency(txn.amount, self.app.finance.currency)}',
            font_size=sp(14),
            bold=True,
            color=bg_color,
            halign='left',
            valign='middle',
            size_hint=(None, None),
            size=(dp(120), dp(64)),
            text_size=(None, None),
        )
        amount_label.bind(size=lambda *x: setattr(amount_label, 'text_size', (amount_label.width, None)))

        row.add_widget(amount_label)

        # زر القائمة (تعديل/حذف)
        menu_btn = Button(
            text='⋮',
            font_size=sp(20),
            color=THEME_COLORS['on_surface_variant'],
            size_hint=(None, None),
            size=(dp(44), dp(44)),
            background_color=[0, 0, 0, 0],
        )
        menu_btn.bind(on_press=lambda *a: self._show_transaction_menu(txn))
        row.add_widget(menu_btn)

        # خلفية الصف
        with row.canvas.before:
            Color(*THEME_COLORS['surface_variant'], 0.5)
            row.bg = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(12)])
            row.bind(pos=lambda *a: setattr(row.bg, 'pos', row.pos),
                     size=lambda *a: setattr(row.bg, 'size', row.size))

        return row

    def _show_transaction_menu(self, txn):
        """قائمة خيارات المعاملة"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button

        content = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(16))

        edit_btn = Button(
            text=ar('✏️ تعديل'),
            font_size=sp(16),
            size_hint_y=None,
            height=dp(50),
            background_color=THEME_COLORS['surface_variant'],
            color=THEME_COLORS['on_surface'],
        )
        delete_btn = Button(
            text=ar('🗑️ حذف'),
            font_size=sp(16),
            size_hint_y=None,
            height=dp(50),
            background_color=[1, 0.2, 0.2, 0.1],
            color=THEME_COLORS['error'],
        )

        popup = Popup(title=ar('خيارات'), content=content, size_hint=(0.7, 0.4), auto_dismiss=True)

        def do_edit(*a):
            popup.dismiss()
            self._show_transaction_popup(txn)

        def do_delete(*a):
            popup.dismiss()
            self._confirm_delete(txn)

        edit_btn.bind(on_press=do_edit)
        delete_btn.bind(on_press=do_delete)

        content.add_widget(edit_btn)
        content.add_widget(delete_btn)
        popup.open()

    def _confirm_delete(self, txn):
        """تأكيد الحذف"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        content = BoxLayout(orientation='vertical', spacing=dp(16), padding=dp(20))
        content.add_widget(Label(
            text=ar(f'هل تريد حذف هذه المعاملة؟\n{txn.description or "معاملة"} - {ar_currency(txn.amount, self.app.finance.currency)}'),
            font_size=sp(14),
            color=THEME_COLORS['on_surface'],
            halign='center',
        ))

        btn_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        cancel = Button(text=ar('إلغاء'), background_color=THEME_COLORS['surface_variant'], color=THEME_COLORS['on_surface'])
        confirm = Button(text=ar('حذف'), background_color=THEME_COLORS['error'], color=THEME_COLORS['on_primary'])

        popup = Popup(title=ar('تأكيد الحذف'), content=content, size_hint=(0.8, 0.4))

        def do_delete(*a):
            self.app.state.transactions = [t for t in self.app.state.transactions if t.id != txn.id]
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