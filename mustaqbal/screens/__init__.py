"""
شاشات التطبيق
"""

from .base import BaseScreen
from .dashboard import DashboardScreen
from .transactions import TransactionsScreen
from .prayers import PrayersScreen
from .goals_habits import GoalsHabitsScreen
from .family import FamilyScreen
from .settings import SettingsScreen

__all__ = [
    'BaseScreen',
    'DashboardScreen', 'TransactionsScreen', 'PrayersScreen',
    'GoalsHabitsScreen', 'FamilyScreen', 'SettingsScreen',
]