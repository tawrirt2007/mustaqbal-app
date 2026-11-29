"""
مستقبل (Mustaqbal) - نظام حياة ذكي متكامل
حزمة التطبيق الرئيسية
"""

__version__ = '1.2.0'
__author__ = 'محمد القادري'
__contact__ = '06 80 89 83 84'
__location__ = 'حي العراسي رقم 94 - الناظور، المغرب'
__copyright__ = '© 2025 جميع الحقوق محفوظة'
__license__ = 'Proprietary - جميع الحقوق محفوظة للمطور'

# تصدير الفئات الرئيسية
from .app import MustaqbalApp
from .core.storage import EncryptedStorage, encrypted_storage
from .core.crypto import CryptoManager, crypto_manager
from .core.prayer import PrayerTimesCalculator, get_prayer_times_for_city
from .core.hijri import HijriCalendar, get_today_hijri, format_hijri_date
from .core.finance import FinanceCalculator
from .core.ai_insight import AIInsightEngine
from .models.dataclasses import (
    AppState, Transaction, Goal, Habit, Member,
    PrayerTimes, FinancialSummary, AIInsight
)

__all__ = [
    'MustaqbalApp',
    'EncryptedStorage', 'encrypted_storage',
    'CryptoManager', 'crypto_manager',
    'PrayerTimesCalculator', 'get_prayer_times_for_city',
    'HijriCalendar', 'get_today_hijri', 'format_hijri_date',
    'FinanceCalculator',
    'AIInsightEngine',
    'AppState', 'Transaction', 'Goal', 'Habit', 'Member',
    'PrayerTimes', 'FinancialSummary', 'AIInsight',
]