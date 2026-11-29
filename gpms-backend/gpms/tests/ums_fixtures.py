"""
gpms/tests/ums_fixtures.py
مساعد مشترك لبناء كيانات نظام الجامعات (UMS) الحقيقية داخل الاختبارات الآلية
باستخدام Django ORM مباشرة (AcademicYear, College, Section, Specialization,
Batch, Level, Semester, Department, SysType, Employee, Student, StudentBatch).
"""
from decimal import Decimal
from io import StringIO
import itertools

from django.core.management import call_command

from OpenSoftCoreV41.common.models.Address import Address
from OpenSoftCoreV41.common.models.Country import Country
from OpenSoftCoreV41.common.models.Currency import Currency

from system_management.models.AcademicYear import AcademicYear
from system_management.models.College import College
from system_management.models.EducationalLevels import EducationalLevels
from system_management.models.Section import Section
from system_management.models.Specialization import Specialization
from system_management.models.StudeySystem import StudySystem
from system_management.models.TypeOfHighSchool import TypeOfHighSchool
from system_management.choices.choices import (
    AcademicStatusChoice,
    GenderChoice,
    LevelChoice,
    NumberOfLevelsChoices,
    NumberOfSemesterEachLevelChoices,
    SemesterChoice,
    SourceChoice,
    StudentStatusChoice,
    StudyTypeChoice,
)
from academic_affairs.models.Batch import Batch
from academic_affairs.models.Level import Level
from academic_affairs.models.Semester import Semester
from student_affairs.models.Student import Student
from student_affairs.models.StudentBatch import StudentBatch
from employee_affairs.models.Department import Department
from employee_affairs.models.Employee import Employee
from employee_affairs.models.SysType import SysType
from employee_affairs.choices.choices import EmployeeStatusChoice, SysTypeForChoice

_COUNTER = itertools.count(1)


def create_ums_academic_year(year_m='2026-2027', is_cournt=True, year_h=None):
    idx = next(_COUNTER)
    derived_h = year_h or str(1400 + idx)
    ay, _ = AcademicYear.objects.update_or_create(
        year_m=year_m,
        defaults={
            'year_h': derived_h,
            'number_of_semester': 2,
            'is_cournt': is_cournt,
            'vacations_balance': 30,
            'order': idx,
            'is_deleted': False,
        },
    )
    return ay


def create_ums_foundation(org):
    """ينشئ البنية الأساسية لـ system_management للفرع المحدد."""
    idx = next(_COUNTER)
    currency = Currency.objects.filter(is_deleted=False).first() or Currency.objects.create(
        name_ar=f'ريال {idx}',
        name_en=f'YER-{idx}',
        symbol='YR',
        code=f'Y{idx:02d}'[:5],
    )
    country = Country.objects.filter(is_deleted=False).first() or Country.objects.create(
        name_ar='اليمن',
        name_en='Yemen',
    )
    address, _ = Address.objects.get_or_create(
        street=f'الحرم الجامعي {idx}',
        defaults={'fk_country': country, 'is_deleted': False},
    )
    edu_level, _ = EducationalLevels.objects.get_or_create(
        fk_branch=org,
        name_ar='الثانوية العامة',
        defaults={'name_en': 'High School', 'is_deleted': False},
    )
    hs_type, _ = TypeOfHighSchool.objects.get_or_create(
        fk_branch=org,
        name_ar='ثانوية علمي',
        defaults={'name_en': 'Scientific', 'is_deleted': False},
    )
    study_sys, _ = StudySystem.objects.get_or_create(
        unified_code=f'GEN-{org.id}',
        defaults={'fk_branch': org, 'name_ar': 'عام', 'name_en': 'General', 'is_deleted': False},
    )
    college, _ = College.objects.get_or_create(
        fk_branch=org,
        name_ar=org.name_ar,
        defaults={
            'name_en': org.name_en or 'College',
            'college_no': idx,
            'highest_level': 4,
            'first_year': 2020,
            'is_active': True,
            'has_general_specialization': False,
            'fk_currency': currency,
            'is_deleted': False,
        },
    )
    return {
        'currency': currency,
        'country': country,
        'address': address,
        'edu_level': edu_level,
        'hs_type': hs_type,
        'study_sys': study_sys,
        'college': college,
    }


def create_ums_section_and_spec(org, foundation, *, section_name='قسم علوم الحاسوب', spec_name='علوم الحاسوب', code='CS'):
    idx = next(_COUNTER)
    section, _ = Section.objects.get_or_create(
        fk_college=foundation['college'],
        name_ar=section_name,
        defaults={'name_en': section_name, 'section_code': f'{code}-{idx}'[:20], 'is_deleted': False},
    )
    spec, _ = Specialization.objects.get_or_create(
        fk_college=foundation['college'],
        name_ar=spec_name,
        defaults={
            'fk_section': section,
            'name_en': spec_name,
            'specialization_code': f'{code}S{idx}'[:20],
            'fk_educational_levels': foundation['edu_level'],
            'number_of_levels': NumberOfLevelsChoices.FOUR_LEVELS,
            'max_failure_subjects': 2,
            'number_of_semester_each_level': NumberOfSemesterEachLevelChoices.TWO_SEMESTERS,
            'start_from_level': LevelChoice.LEVEL_1,
            'capacity': 100,
            'fk_currency': foundation['currency'],
            'is_deleted': False,
        },
    )
    return section, spec


def create_ums_batch_level(spec, ay, level_no=LevelChoice.LEVEL_4):
    idx = next(_COUNTER)
    batch, _ = Batch.objects.get_or_create(
        fk_specialization=spec,
        fk_academic_year=ay,
        defaults={'batch_no': f'B-{idx}', 'graduates': False, 'is_deleted': False},
    )
    lvl, _ = Level.objects.get_or_create(
        fk_batch=batch,
        fk_academic_year=ay,
        level=level_no,
        defaults={'is_current': True, 'allowed_failure_subjects': 2, 'is_locked': False, 'is_deleted': False},
    )
    sem, _ = Semester.objects.get_or_create(
        fk_level=lvl,
        name=SemesterChoice.SEM_1,
        defaults={'is_current': True, 'is_locked': False, 'is_last_semester_for_level': False, 'is_deleted': False},
    )
    return batch, lvl, sem


def create_ums_employee(user, org, *, name_ar=None, dept_name='قسم علوم الحاسوب', is_faculty=True, is_manager=False):
    jt, _ = SysType.objects.get_or_create(
        name_ar='عضو هيئة تدريس' if is_faculty else 'موظف إداري',
        fk_organization=org,
        defaults={
            'name_en': 'Faculty Member' if is_faculty else 'Admin Staff',
            'type_for': SysTypeForChoice.JOB,
            'is_deleted': False,
        },
    )
    rt, _ = SysType.objects.get_or_create(
        name_ar='أستاذ مساعد' if is_faculty else 'موظف',
        fk_organization=org,
        defaults={
            'name_en': 'Assistant Professor' if is_faculty else 'Staff',
            'type_for': SysTypeForChoice.RANK,
            'is_deleted': False,
        },
    )
    dept, _ = Department.objects.get_or_create(
        fk_organization=org,
        name_ar=dept_name,
        defaults={'name_en': dept_name, 'is_main': True, 'is_deleted': False},
    )
    emp, _ = Employee.objects.update_or_create(
        fk_user=user,
        defaults={
            'name_ar': name_ar or f'{user.first_name} {user.last_name}'.strip() or user.username,
            'name_en': user.username,
            'fk_department': dept,
            'emp_status': EmployeeStatusChoice.AVAILABLE,
            'fk_job_type': jt,
            'fk_rank_type': rt,
            'is_deleted': False,
        },
    )
    if is_manager:
        dept.fk_employee_manager = emp
        dept.save(update_fields=['fk_employee_manager'])
    return emp, dept


def create_ums_student(
    user,
    org,
    foundation,
    spec,
    batch,
    lvl,
    sem,
    ay,
    *,
    full_name_ar=None,
    academic_no=None,
    student_status=StudentStatusChoice.ACTIVE,
):
    idx = next(_COUNTER)
    acad = academic_no or f'2026{idx:04d}'
    stu, _ = Student.objects.update_or_create(
        fk_user=user,
        defaults={
            'full_name_ar': full_name_ar or f'{user.first_name} {user.last_name}'.strip() or user.username,
            'full_name_en': user.username,
            'gender': GenderChoice.MALE,
            'fk_address': foundation['address'],
            'fk_nationality': foundation['country'],
            'mobile_no': f'771{idx:06d}',
            'can_login_to_gate': True,
            'fk_type_of_high_school': foundation['hs_type'],
            'student_grade': Decimal('650.00'),
            'final_grade': Decimal('800.00'),
            'grade_point_average': Decimal('81.25'),
            'the_year': '2022-2023',
            'seat_no': 200000 + idx,
            'academice_no': acad,
            'is_registered': True,
            'fk_enrollment_year': ay,
            'study_type': StudyTypeChoice.GENERAL,
            'fk_coordinations_specialization': spec,
            'source': SourceChoice.COORDINATION,
            'is_deleted': False,
        },
    )
    sb, _ = StudentBatch.objects.update_or_create(
        fk_student=stu,
        fk_batch=batch,
        defaults={
            'fk_academic_year': ay,
            'accademic_status': AcademicStatusChoice.APPROVED,
            'is_current': True,
            'fk_study_system': foundation['study_sys'],
            'fk_branch': org,
            'academic_no': acad,
            'certification_has_printed': False,
            'student_status': student_status,
            'fk_current_semester': sem,
            'fk_current_level': lvl,
            'is_deleted': False,
        },
    )
    return stu, sb


def ensure_gpms_screens_and_groups(org_id=None):
    """يضمن تسجيل نظام GPMS وشاشاته ومجموعات صلاحياته (CustomGroup + GroupScreenPermission) في بيئة الاختبار."""
    from OpenSoftCoreV41.screens.models.system import System
    from OpenSoftCoreV41.usermanager.models.Group import CustomGroup

    has_system = System.objects.filter(name_en='GPMS System', is_deleted=False).exists()
    grp_qs = CustomGroup.objects.filter(name_en='GPMS Data Entry', is_deleted=False)
    if org_id is not None:
        grp_qs = grp_qs.filter(fk_organization_id=org_id)
    has_groups = grp_qs.exists()
    if not (has_system and has_groups):
        kwargs = {'target': 'ums', 'stdout': StringIO()}
        if org_id is not None:
            kwargs['org_id'] = org_id
        call_command('seed_gpms_screens', **kwargs)

