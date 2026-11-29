"""
نظام صيدليات الحراسة (الطارئة) - الناظور
دوران أسبوعي/يومي حسب التكوين
"""

from datetime import date, datetime, timedelta
from dataclasses import dataclass
from typing import List, Optional, Dict
import json
from pathlib import Path

from mustaqbal.constants import NADOR_PHARMACIES, PHARMACY_GARDE_CONFIG
from mustaqbal.utils.helpers import get_app_data_dir


@dataclass
class Pharmacy:
    """نموذج صيدلية"""
    id: int
    name: str
    address: str
    phone: str
    lat: float
    lon: float

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'phone': self.phone,
            'lat': self.lat,
            'lon': self.lon,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Pharmacy':
        return cls(**data)


@dataclass
class GardePeriod:
    """فترة حراسة"""
    pharmacy: Pharmacy
    start: datetime
    end: datetime
    is_current: bool = False


class PharmacyGardeManager:
    """مدير صيدليات الحراسة"""

    def __init__(self):
        self.pharmacies: List[Pharmacy] = [Pharmacy(**p) for p in NADOR_PHARMACIES]
        self.config = PHARMACY_GARDE_CONFIG.copy()
        self._custom_pharmacies_file = get_app_data_dir() / 'pharmacies_custom.json'
        self._load_custom_pharmacies()

    def _load_custom_pharmacies(self):
        """تحميل صيدليات مخصصة من المستخدم"""
        if self._custom_pharmacies_file.exists():
            try:
                with open(self._custom_pharmacies_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get('pharmacies'):
                        self.pharmacies = [Pharmacy.from_dict(p) for p in data['pharmacies']]
                    if data.get('config'):
                        self.config.update(data['config'])
            except Exception:
                pass

    def save_custom_data(self, pharmacies: List = None, config: Dict = None):
        """حفظ بيانات مخصصة"""
        if pharmacies:
            self.pharmacies = pharmacies
        if config:
            self.config.update(config)

        data = {
            'pharmacies': [p.to_dict() for p in self.pharmacies],
            'config': self.config,
            'updated_at': datetime.now().isoformat()
        }
        with open(self._custom_pharmacies_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_current_garde(self, at_time: datetime = None) -> Optional[GardePeriod]:
        """الحصول على الصيدلية الحالية للحراسة"""
        if not self.pharmacies:
            return None

        if at_time is None:
            at_time = datetime.now()

        # حساب مؤشر الصيدلية حسب التكوين
        rotation_type = self.config.get('rotation_type', 'weekly')
        change_day = self.config.get('change_day', 0)  # الأحد = 0
        change_hour = self.config.get('change_hour', 20)

        # تحديد تاريخ بداية الدورة الحالية
        if rotation_type == 'weekly':
            # إيجاد آخر يوم تغيير
            days_since_change = (at_time.weekday() - change_day) % 7
            if at_time.hour < change_hour:
                days_since_change = (days_since_change + 1) % 7

            cycle_start = at_time - timedelta(days=days_since_change)
            cycle_start = cycle_start.replace(hour=change_hour, minute=0, second=0, microsecond=0)

            # عدد الأسابيع منذ بداية مرجعية
            reference_start = datetime(2024, 1, 1)  # بداية مرجعية
            weeks_passed = int((cycle_start - reference_start).days / 7)

        elif rotation_type == 'daily':
            cycle_start = at_time.replace(hour=change_hour, minute=0, second=0, microsecond=0)
            if at_time.hour < change_hour:
                cycle_start -= timedelta(days=1)
            reference_start = datetime(2024, 1, 1)
            weeks_passed = int((cycle_start - reference_start).days)

        else:  # monthly
            # تغيير في أول كل شهر
            cycle_start = at_time.replace(day=1, hour=change_hour, minute=0, second=0, microsecond=0)
            if at_time.day == 1 and at_time.hour < change_hour:
                # الشهر السابق
                if cycle_start.month == 1:
                    cycle_start = cycle_start.replace(year=cycle_start.year - 1, month=12)
                else:
                    cycle_start = cycle_start.replace(month=cycle_start.month - 1)
            reference_start = datetime(2024, 1, 1)
            weeks_passed = (cycle_start.year - reference_start.year) * 12 + (cycle_start.month - reference_start.month)

        # حساب مؤشر الصيدلية
        pharmacy_index = weeks_passed % len(self.pharmacies)
        pharmacy = self.pharmacies[pharmacy_index]

        # حساب بداية ونهاية الفترة
        if rotation_type == 'weekly':
            period_start = cycle_start
            period_end = cycle_start + timedelta(weeks=1)
        elif rotation_type == 'daily':
            period_start = cycle_start
            period_end = cycle_start + timedelta(days=1)
        else:  # monthly
            if cycle_start.month == 12:
                period_end = cycle_start.replace(year=cycle_start.year + 1, month=1, day=1)
            else:
                period_end = cycle_start.replace(month=cycle_start.month + 1, day=1)

        return GardePeriod(
            pharmacy=pharmacy,
            start=period_start,
            end=period_end,
            is_current=period_start <= at_time < period_end
        )

    def get_upcoming_gardes(self, count: int = 4) -> List[GardePeriod]:
        """الحصول على الحراسات القادمة"""
        gardes = []
        current = self.get_current_garde()
        if not current:
            return []

        rotation_type = self.config.get('rotation_type', 'weekly')
        current_start = current.start

        for i in range(count):
            if rotation_type == 'weekly':
                next_start = current_start + timedelta(weeks=i+1)
                next_end = next_start + timedelta(weeks=1)
            elif rotation_type == 'daily':
                next_start = current_start + timedelta(days=i+1)
                next_end = next_start + timedelta(days=1)
            else:  # monthly
                month = current_start.month + i + 1
                year = current_start.year
                while month > 12:
                    month -= 12
                    year += 1
                next_start = current_start.replace(year=year, month=month)
                if month == 12:
                    next_end = next_start.replace(year=year+1, month=1)
                else:
                    next_end = next_start.replace(month=month+1)

            pharmacy_index = (self.pharmacies.index(current.pharmacy) + i + 1) % len(self.pharmacies)
            pharmacy = self.pharmacies[pharmacy_index]

            gardes.append(GardePeriod(
                pharmacy=pharmacy,
                start=next_start,
                end=next_end,
                is_current=False
            ))

        return gardes

    def get_all_pharmacies(self) -> List[Pharmacy]:
        """الحصول على جميع الصيدليات"""
        return self.pharmacies

    def add_pharmacy(self, pharmacy: Pharmacy):
        """إضافة صيدلية جديدة"""
        # توليد ID جديد
        max_id = max((p.id for p in self.pharmacies), default=0)
        pharmacy.id = max_id + 1
        self.pharmacies.append(pharmacy)
        self.save_custom_data()

    def update_pharmacy(self, pharmacy: Pharmacy):
        """تحديث صيدلية"""
        for i, p in enumerate(self.pharmacies):
            if p.id == pharmacy.id:
                self.pharmacies[i] = pharmacy
                self.save_custom_data()
                break

    def delete_pharmacy(self, pharmacy_id: int):
        """حذف صيدلية"""
        self.pharmacies = [p for p in self.pharmacies if p.id != pharmacy_id]
        self.save_custom_data()

    def update_config(self, config: Dict):
        """تحديث إعدادات الدوران"""
        self.config.update(config)
        self.save_custom_data()


# مثيل عام
pharmacy_garde_manager = PharmacyGardeManager()


# دوال مساعدة
def get_current_garde_pharmacy(at_time: datetime = None) -> Optional[GardePeriod]:
    """الحصول على صيدلية الحراسة الحالية"""
    return pharmacy_garde_manager.get_current_garde(at_time)


def get_upcoming_garde_pharmacies(count: int = 4) -> List[GardePeriod]:
    """الحصول على صيدليات الحراسة القادمة"""
    return pharmacy_garde_manager.get_upcoming_gardes(count)


def get_all_pharmacies() -> List[Pharmacy]:
    """الحصول على جميع الصيدليات"""
    return pharmacy_garde_manager.get_all_pharmacies()