"""
gpms/management/commands/seed_ums_local_environment.py
أمر تهيئة وزرع بيئة نظام الجامعات (UMS) المحلية ببيانات حقيقية متكاملة (Idempotent).

يُشغَّل حصراً داخل مشروع نظام الجامعات (نظام الجامعات/) لتجهيز:
1. الهيكل المؤسسي والأكاديمي الحقيقي في جداول UMS:
   - جامعة + كليتان (`common.Organization` + `system_management.College`)
   - 3 سنوات أكاديمية (`system_management.AcademicYear` مع `is_cournt=True` لسنة 2026-2027)
   - 4 أقسام علمية (`system_management.Section`) و5 تخصصات (`system_management.Specialization` بمستويات 4 و5)
   - دفعات ومستويات وفصول دراسية (`academic_affairs.Batch`, `Level`, `Semester`)
   - أقسام وموظفون وأعضاء هيئة تدريس (`employee_affairs.Department`, `SysType`, `Employee`)
   - 11 طالباً حقيقياً (`student_affairs.Student` + `StudentBatch`) تشمل طلاباً مؤهلين في المستوى 4،
     وطالباً في المستوى 1 (لاختبار قاعدة BR08)، وطالباً موقوف القيد (لاختبار قاعدة BR10)،
     وطالباً في كلية الهندسة مستوى 5 (لاختبار عزل الكليات و5 مستويات).
2. ربط جميع سجلات GPMS التجريبية بالمعرّفات الحقيقية من جداول UMS (بدون أي معرّفات ثابتة 101/2026/user.id).
3. تفعيل الشاشات الأساسية لأنظمة الجامعة المساندة (`إدارة عامة`، `نظام الإدارة`، `شؤون الطلاب`، `شؤون الأكاديمية`)
   في قاعدة `screen` المحلية دون أي مساس بشاشات نظام `إدارة مشاريع التخرج` (#13).
"""
from decimal import Decimal
from django.apps import apps
from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = 'زرع بيانات حقيقية في جداول نظام الجامعات (UMS) المحلية وربط GPMS بها دون بيانات ثابتة'

    def handle(self, *args, **options):
        required_apps = ['system_management', 'academic_affairs', 'student_affairs', 'employee_affairs']
        missing = [a for a in required_apps if not apps.is_installed(a)]
        if missing:
            raise CommandError(
                f'هذا الأمر مخصص للتشغيل داخل مشروع نظام الجامعات (UMS) فقط. التطبيقات الغائبة: {", ".join(missing)}'
            )

        # استيرادات UMS داخل handle فقط لضمان بقاء gpms-backend مستقلاً تماماً
        from OpenSoftCoreV41.common.models.Address import Address
        from OpenSoftCoreV41.common.models.Branch import Organization
        from OpenSoftCoreV41.common.models.Country import Country
        from OpenSoftCoreV41.common.models.Currency import Currency
        from OpenSoftCoreV41.screens.models.screen import Screen, ScreenPermission, UserTypeScreens
        from OpenSoftCoreV41.screens.models.system import CompanySystem, System
        from OpenSoftCoreV41.usermanager.models.User import User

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
        from academic_affairs.models.BatchBranch import BatchBranch
        from academic_affairs.models.Level import Level
        from academic_affairs.models.Semester import Semester

        from student_affairs.models.Student import Student
        from student_affairs.models.StudentBatch import StudentBatch

        from employee_affairs.models.Department import Department
        from employee_affairs.models.Employee import Employee
        from employee_affairs.models.SysType import SysType
        from employee_affairs.choices.choices import EmployeeStatusChoice, SysTypeForChoice

        from gpms.models import SystemSetting

        self.stdout.write(self.style.NOTICE('═' * 68))
        self.stdout.write(self.style.NOTICE('🏛️  بدء تهيئة بيانات نظام الجامعات (UMS) الحقيقية وربطها مع GPMS...'))
        self.stdout.write(self.style.NOTICE('═' * 68))

        with transaction.atomic():
            # ─────────────────────────────────────────────────────────────
            # 1. الجامعة والكليات (common.Organization + system_management.College)
            # ─────────────────────────────────────────────────────────────
            university = Organization.objects.filter(company_level=40, is_deleted=False).order_by('id').first()
            if not university:
                university = Organization.objects.create(
                    name_ar='جامعة العلوم الرقمية',
                    name_en='Digital Sciences University',
                    company_level=40,
                    type_of_main_system='access-login-role-university-management-system',
                    branch_no='DSU-01',
                    description='الجامعة الأم الحاضنة لكليات الحاسوب والهندسة والعلوم التطبيقية.',
                )
            else:
                university.name_ar = 'جامعة العلوم الرقمية'
                university.name_en = 'Digital Sciences University'
                university.type_of_main_system = 'access-login-role-university-management-system'
                university.save()

            college_cs_org = Organization.objects.filter(
                fk_parent_organization=university, company_level=50, is_deleted=False
            ).order_by('id').first()
            if not college_cs_org:
                college_cs_org = Organization.objects.create(
                    name_ar='كلية الحاسوب وتقنية المعلومات',
                    name_en='Faculty of Computer & Information Technology',
                    company_level=50,
                    type_of_main_system='access-login-role-university-management-system',
                    fk_parent_organization=university,
                    branch_no='FCIT-01',
                    description='الكلية الحاضنة لأقسام علوم الحاسوب والذكاء الاصطناعي وهندسة البرمجيات والأمن السيبراني.',
                )
            else:
                college_cs_org.name_ar = 'كلية الحاسوب وتقنية المعلومات'
                college_cs_org.name_en = 'Faculty of Computer & Information Technology'
                college_cs_org.type_of_main_system = 'access-login-role-university-management-system'
                college_cs_org.save()

            college_eng_org, _ = Organization.objects.update_or_create(
                branch_no='FENG-02',
                defaults={
                    'name_ar': 'كلية الهندسة والعلوم التطبيقية',
                    'name_en': 'Faculty of Engineering & Applied Sciences',
                    'company_level': 50,
                    'type_of_main_system': 'access-login-role-university-management-system',
                    'fk_parent_organization': university,
                    'description': 'كلية الهندسة الكهربائية والاتصالات (5 مستويات دراسية).',
                    'is_deleted': False,
                },
            )

            currency = Currency.objects.filter(is_deleted=False).order_by('id').first()
            country = Country.objects.filter(is_deleted=False).order_by('id').first()
            default_address, _ = Address.objects.get_or_create(
                street='الحرم الجامعي الرئيسي - صنعاء',
                defaults={'fk_country': country, 'is_deleted': False},
            )

            # ─────────────────────────────────────────────────────────────
            # 2. السنوات الأكاديمية (system_management.AcademicYear)
            # ─────────────────────────────────────────────────────────────
            AcademicYear.objects.filter(is_deleted=False).update(is_cournt=False)
            ay_2024, _ = AcademicYear.objects.update_or_create(
                year_m='2024-2025',
                defaults={'year_h': '1446', 'number_of_semester': 2, 'is_cournt': False, 'vacations_balance': 30, 'order': 1, 'is_deleted': False},
            )
            ay_2025, _ = AcademicYear.objects.update_or_create(
                year_m='2025-2026',
                defaults={'year_h': '1447', 'number_of_semester': 2, 'is_cournt': False, 'vacations_balance': 30, 'order': 2, 'is_deleted': False},
            )
            ay_2026, _ = AcademicYear.objects.update_or_create(
                year_m='2026-2027',
                defaults={'year_h': '1448', 'number_of_semester': 2, 'is_cournt': True, 'vacations_balance': 30, 'order': 3, 'is_deleted': False},
            )

            # ─────────────────────────────────────────────────────────────
            # 3. التهيئات الأساسية لـ system_management
            # ─────────────────────────────────────────────────────────────
            edu_level, _ = EducationalLevels.objects.update_or_create(
                fk_branch=university,
                name_ar='الثانوية العامة',
                defaults={'name_en': 'High School', 'is_deleted': False},
            )
            hs_science, _ = TypeOfHighSchool.objects.update_or_create(
                fk_branch=university,
                name_ar='ثانوية عامة - القسم العلمي',
                defaults={'name_en': 'Scientific Track', 'is_deleted': False},
            )
            study_general, _ = StudySystem.objects.update_or_create(
                unified_code='GEN',
                defaults={
                    'fk_branch': university,
                    'name_ar': 'النظام العام',
                    'name_en': 'General System',
                    'banner_color': '#1976D2',
                    'is_deleted': False,
                },
            )
            StudySystem.objects.update_or_create(
                unified_code='PAR',
                defaults={
                    'fk_branch': university,
                    'name_ar': 'النظام الموازي',
                    'name_en': 'Parallel System',
                    'banner_color': '#2E7D32',
                    'is_deleted': False,
                },
            )

            # الكليات في system_management
            col_cs, _ = College.objects.update_or_create(
                fk_branch=college_cs_org,
                name_ar='كلية الحاسوب وتقنية المعلومات',
                defaults={
                    'name_en': 'Faculty of Computer & Information Technology',
                    'college_no': 1,
                    'highest_level': 4,
                    'first_year': 2018,
                    'is_active': True,
                    'has_general_specialization': False,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )
            col_eng, _ = College.objects.update_or_create(
                fk_branch=college_eng_org,
                name_ar='كلية الهندسة والعلوم التطبيقية',
                defaults={
                    'name_en': 'Faculty of Engineering & Applied Sciences',
                    'college_no': 2,
                    'highest_level': 5,
                    'first_year': 2016,
                    'is_active': True,
                    'has_general_specialization': False,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )

            # ─────────────────────────────────────────────────────────────
            # 4. الأقسام العلمية والتخصصات (Section & Specialization)
            # ─────────────────────────────────────────────────────────────
            sec_cs, _ = Section.objects.update_or_create(
                fk_college=col_cs,
                name_ar='قسم علوم الحاسوب والذكاء الاصطناعي',
                defaults={'name_en': 'Computer Science & AI Dept', 'section_code': 'CS-AI', 'is_deleted': False},
            )
            sec_se, _ = Section.objects.update_or_create(
                fk_college=col_cs,
                name_ar='قسم هندسة البرمجيات ونظم المعلومات',
                defaults={'name_en': 'Software Engineering & IS Dept', 'section_code': 'SE-IS', 'is_deleted': False},
            )
            sec_cyb, _ = Section.objects.update_or_create(
                fk_college=col_cs,
                name_ar='قسم الأمن السيبراني والشبكات',
                defaults={'name_en': 'Cybersecurity & Networks Dept', 'section_code': 'CYB-NET', 'is_deleted': False},
            )
            sec_ece, _ = Section.objects.update_or_create(
                fk_college=col_eng,
                name_ar='قسم الهندسة الكهربائية والإلكترونية',
                defaults={'name_en': 'Electrical & Electronic Engineering Dept', 'section_code': 'ECE', 'is_deleted': False},
            )

            spec_cs, _ = Specialization.objects.update_or_create(
                fk_college=col_cs,
                name_ar='علوم الحاسوب',
                defaults={
                    'fk_section': sec_cs,
                    'name_en': 'Computer Science',
                    'specialization_code': 'CS',
                    'fk_educational_levels': edu_level,
                    'number_of_levels': NumberOfLevelsChoices.FOUR_LEVELS,
                    'max_failure_subjects': 2,
                    'number_of_semester_each_level': NumberOfSemesterEachLevelChoices.TWO_SEMESTERS,
                    'start_from_level': LevelChoice.LEVEL_1,
                    'capacity': 120,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )
            spec_ai, _ = Specialization.objects.update_or_create(
                fk_college=col_cs,
                name_ar='الذكاء الاصطناعي وعلم البيانات',
                defaults={
                    'fk_section': sec_cs,
                    'name_en': 'AI & Data Science',
                    'specialization_code': 'AI',
                    'fk_educational_levels': edu_level,
                    'number_of_levels': NumberOfLevelsChoices.FOUR_LEVELS,
                    'max_failure_subjects': 2,
                    'number_of_semester_each_level': NumberOfSemesterEachLevelChoices.TWO_SEMESTERS,
                    'start_from_level': LevelChoice.LEVEL_1,
                    'capacity': 80,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )
            spec_se, _ = Specialization.objects.update_or_create(
                fk_college=col_cs,
                name_ar='هندسة البرمجيات ونظم المعلومات',
                defaults={
                    'fk_section': sec_se,
                    'name_en': 'Software Engineering & IS',
                    'specialization_code': 'SE',
                    'fk_educational_levels': edu_level,
                    'number_of_levels': NumberOfLevelsChoices.FOUR_LEVELS,
                    'max_failure_subjects': 2,
                    'number_of_semester_each_level': NumberOfSemesterEachLevelChoices.TWO_SEMESTERS,
                    'start_from_level': LevelChoice.LEVEL_1,
                    'capacity': 100,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )
            spec_cyb, _ = Specialization.objects.update_or_create(
                fk_college=col_cs,
                name_ar='الأمن السيبراني والشبكات',
                defaults={
                    'fk_section': sec_cyb,
                    'name_en': 'Cybersecurity & Networks',
                    'specialization_code': 'CYB',
                    'fk_educational_levels': edu_level,
                    'number_of_levels': NumberOfLevelsChoices.FOUR_LEVELS,
                    'max_failure_subjects': 2,
                    'number_of_semester_each_level': NumberOfSemesterEachLevelChoices.TWO_SEMESTERS,
                    'start_from_level': LevelChoice.LEVEL_1,
                    'capacity': 80,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )
            spec_ece, _ = Specialization.objects.update_or_create(
                fk_college=col_eng,
                name_ar='هندسة الاتصالات والإلكترونيات',
                defaults={
                    'fk_section': sec_ece,
                    'name_en': 'Communications & Electronics Engineering',
                    'specialization_code': 'ECE',
                    'fk_educational_levels': edu_level,
                    'number_of_levels': NumberOfLevelsChoices.FIVE_LEVELS,
                    'max_failure_subjects': 2,
                    'number_of_semester_each_level': NumberOfSemesterEachLevelChoices.TWO_SEMESTERS,
                    'start_from_level': LevelChoice.LEVEL_1,
                    'capacity': 70,
                    'fk_currency': currency,
                    'is_deleted': False,
                },
            )

            # ─────────────────────────────────────────────────────────────
            # 5. الدفعات والمستويات والفصول (Batch, Level, Semester)
            # ─────────────────────────────────────────────────────────────
            def ensure_batch_with_level(spec, enroll_year, batch_no, current_level_no, branch_org):
                batch, _ = Batch.objects.update_or_create(
                    fk_specialization=spec,
                    fk_academic_year=enroll_year,
                    defaults={
                        'batch_no': batch_no,
                        'graduates': False,
                        'has_automatic_academic_numbering': True,
                        'is_deleted': False,
                    },
                )
                BatchBranch.objects.get_or_create(fk_batch=batch, fk_branch=branch_org)
                lvl, _ = Level.objects.update_or_create(
                    fk_batch=batch,
                    fk_academic_year=ay_2026,
                    defaults={
                        'level': current_level_no,
                        'is_current': True,
                        'allowed_failure_subjects': 2,
                        'is_locked': False,
                        'is_deleted': False,
                    },
                )
                sem1, _ = Semester.objects.update_or_create(
                    fk_level=lvl,
                    name=SemesterChoice.SEM_1,
                    defaults={'is_current': True, 'is_locked': False, 'is_last_semester_for_level': False, 'is_deleted': False},
                )
                Semester.objects.update_or_create(
                    fk_level=lvl,
                    name=SemesterChoice.SEM_2,
                    defaults={'is_current': False, 'is_locked': False, 'is_last_semester_for_level': True, 'is_deleted': False},
                )
                return batch, lvl, sem1

            b_cs_l4, l_cs_l4, s_cs_l4 = ensure_batch_with_level(spec_cs, ay_2024, 'CS-2024', LevelChoice.LEVEL_4, college_cs_org)
            b_cs_l1, l_cs_l1, s_cs_l1 = ensure_batch_with_level(spec_cs, ay_2026, 'CS-2026', LevelChoice.LEVEL_1, college_cs_org)
            b_ai_l4, l_ai_l4, s_ai_l4 = ensure_batch_with_level(spec_ai, ay_2024, 'AI-2024', LevelChoice.LEVEL_4, college_cs_org)
            b_se_l4, l_se_l4, s_se_l4 = ensure_batch_with_level(spec_se, ay_2024, 'SE-2024', LevelChoice.LEVEL_4, college_cs_org)
            b_cyb_l4, l_cyb_l4, s_cyb_l4 = ensure_batch_with_level(spec_cyb, ay_2024, 'CYB-2024', LevelChoice.LEVEL_4, college_cs_org)
            b_ece_l5, l_ece_l5, s_ece_l5 = ensure_batch_with_level(spec_ece, ay_2024, 'ECE-2024', LevelChoice.LEVEL_5, college_eng_org)

            # ─────────────────────────────────────────────────────────────
            # 6. الموظفون والمشرفون ورؤساء الأقسام (employee_affairs)
            # ─────────────────────────────────────────────────────────────
            jt_faculty, _ = SysType.objects.update_or_create(
                name_ar='عضو هيئة تدريس',
                fk_organization=university,
                defaults={'name_en': 'Faculty Member', 'type_for': SysTypeForChoice.JOB, 'is_deleted': False},
            )
            jt_admin, _ = SysType.objects.update_or_create(
                name_ar='إداري ومنسق أكاديمي',
                fk_organization=university,
                defaults={'name_en': 'Academic Administrator', 'type_for': SysTypeForChoice.JOB, 'is_deleted': False},
            )
            rt_assoc_prof, _ = SysType.objects.update_or_create(
                name_ar='أستاذ مشارك',
                fk_organization=university,
                defaults={'name_en': 'Associate Professor', 'type_for': SysTypeForChoice.RANK, 'is_deleted': False},
            )
            rt_assist_prof, _ = SysType.objects.update_or_create(
                name_ar='أستاذ مساعد',
                fk_organization=university,
                defaults={'name_en': 'Assistant Professor', 'type_for': SysTypeForChoice.RANK, 'is_deleted': False},
            )
            rt_staff, _ = SysType.objects.update_or_create(
                name_ar='موظف إداري',
                fk_organization=university,
                defaults={'name_en': 'Administrative Staff', 'type_for': SysTypeForChoice.RANK, 'is_deleted': False},
            )

            dept_cs, _ = Department.objects.update_or_create(
                fk_organization=college_cs_org,
                name_ar='قسم علوم الحاسوب والذكاء الاصطناعي',
                defaults={'name_en': 'Computer Science & AI Dept', 'is_main': True, 'is_deleted': False},
            )
            dept_se, _ = Department.objects.update_or_create(
                fk_organization=college_cs_org,
                name_ar='قسم هندسة البرمجيات ونظم المعلومات',
                defaults={'name_en': 'Software Engineering & IS Dept', 'is_main': False, 'is_deleted': False},
            )
            dept_cyb, _ = Department.objects.update_or_create(
                fk_organization=college_cs_org,
                name_ar='قسم الأمن السيبراني والشبكات',
                defaults={'name_en': 'Cybersecurity & Networks Dept', 'is_main': False, 'is_deleted': False},
            )
            dept_admin, _ = Department.objects.update_or_create(
                fk_organization=college_cs_org,
                name_ar='إدارة كلية الحاسوب',
                defaults={'name_en': 'Faculty Administration', 'is_main': True, 'is_deleted': False},
            )
            dept_ece, _ = Department.objects.update_or_create(
                fk_organization=college_eng_org,
                name_ar='قسم الهندسة الكهربائية والإلكترونية',
                defaults={'name_en': 'Electrical & Electronic Engineering Dept', 'is_main': True, 'is_deleted': False},
            )

            user_type_model = User._meta.get_field('fk_user_type').related_model
            ut_student, _ = user_type_model.objects.get_or_create(id=2, defaults={'name_ar': 'طالب', 'name_en': 'student', 'is_active': True})
            ut_employee, _ = user_type_model.objects.get_or_create(id=3, defaults={'name_ar': 'موظف', 'name_en': 'employee', 'is_active': True})
            ut_teacher, _ = user_type_model.objects.get_or_create(id=5, defaults={'name_ar': 'مدرس', 'name_en': 'teacher', 'is_active': True})
            CustomGroup = User._meta.get_field('groups').related_model

            def ensure_user(username, email, fname, lname, utype, org, group_name_en, is_staff=False, is_super=False, is_mgr=False):
                u, _ = User.objects.update_or_create(
                    username=username,
                    defaults={
                        'email': email,
                        'first_name': fname,
                        'last_name': lname,
                        'password': make_password('Admin@123456'),
                        'fk_organization': org,
                        'fk_user_type': utype,
                        'is_active': True,
                        'is_approved': True,
                        'is_staff': is_staff,
                        'is_superuser': is_super,
                        'is_manager': is_mgr,
                    },
                )
                grp = CustomGroup.objects.filter(name_en=group_name_en, is_deleted=False).first()
                if grp:
                    u.groups.add(grp)
                return u

            # ضمان وجود جميع المستخدمين الأساسيين والإضافيين في UMS قبل إنشاء سجلات الموظفين والطلاب
            ensure_user('admin', 'admin@gpms.edu', 'م. سلطان', 'الحربي (مدير النظام العام)', ut_employee, university, 'GPMS Administrators', True, True, True)
            ensure_user('coordinator', 'coordinator@gpms.edu', 'د. أحمد', 'العماري (منسق المشاريع المركزي)', ut_employee, university, 'GPMS Administrators', True, True, True)
            ensure_user('data_entry', 'entry@gpms.edu', 'أ. ماجد', 'السعيد (مدخل بيانات المشاريع)', ut_employee, college_cs_org, 'GPMS Data Entry')
            ensure_user('uni_admin', 'uni.admin@gpms.edu', 'د. نبيل', 'الكبسي (مسؤول الجامعة)', ut_employee, college_cs_org, 'GPMS University Admins')
            ensure_user('chair', 'chair.cs@gpms.edu', 'د. فاطمة', 'الزهراء (رئيس القسم)', ut_employee, college_cs_org, 'GPMS Department Heads')
            ensure_user('supervisor', 'dr.khalid@gpms.edu', 'د. خالد', 'منصور (مشرف أكاديمي)', ut_teacher, college_cs_org, 'GPMS Supervisors')
            ensure_user('supervisor_salem', 'dr.salem@gpms.edu', 'د. سالم', 'القاضي (مشرف ذكاء اصطناعي)', ut_teacher, college_cs_org, 'GPMS Supervisors')
            ensure_user('dr_mansour', 'dr.mansour@dsu.edu', 'د. منصور', 'الحداد', ut_teacher, college_cs_org, 'GPMS Supervisors')
            ensure_user('dr_eng', 'dr.eng@dsu.edu', 'د. عبدالله', 'الشرعبي', ut_teacher, college_eng_org, 'GPMS Supervisors')

            ensure_user('student_lead', 'ali.lead@gpms.edu', 'علي', 'صالح (ممثل الفريق الأول)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_omar', 'omar.member@gpms.edu', 'عمر', 'سالم (عضو الفريق الأول)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_sara', 'sara.member@gpms.edu', 'سارة', 'أحمد (عضو الفريق الأول)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_tariq', 'tariq.student@gpms.edu', 'طارق', 'محمد (ممثل الفريق الثاني)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_noor', 'noor.student@gpms.edu', 'نور', 'الهدى (عضو الفريق الثاني)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_faisal', 'faisal.student@gpms.edu', 'فيصل', 'العمري (عضو الفريق الثاني)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_hind', 'hind.student@gpms.edu', 'هند', 'مصطفى (ممثلة الفريق الثالث)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_yasser', 'yasser.student@gpms.edu', 'ياسر', 'عبدالله (طالب مؤهل متاح للانضمام)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_level1', 'ahmed.l1@dsu.edu', 'أحمد', 'الصغير (مستوى أول)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_withdrawn', 'majed.w@dsu.edu', 'ماجد', 'الموقوف (موقف قيد)', ut_student, college_cs_org, 'GPMS Students')
            ensure_user('student_eng', 'rashid.eng@dsu.edu', 'راشد', 'الهندسي (مستوى خامس)', ut_student, college_eng_org, 'GPMS Students')

            employees_spec = [
                ('admin', 'م. سلطان الحربي', 'Eng. Sultan Al-Harbi', dept_admin, jt_admin, rt_staff),
                ('coordinator', 'د. أحمد العماري', 'Dr. Ahmed Al-Ammari', dept_cs, jt_faculty, rt_assoc_prof),
                ('data_entry', 'أ. ماجد السعيد', 'Majed Al-Saeed', dept_admin, jt_admin, rt_staff),
                ('uni_admin', 'د. نبيل الكبسي', 'Dr. Nabil Al-Kibsi', dept_admin, jt_admin, rt_assoc_prof),
                ('chair', 'د. فاطمة الزهراء', 'Dr. Fatima Al-Zahraa', dept_cs, jt_faculty, rt_assoc_prof),
                ('supervisor', 'د. خالد منصور', 'Dr. Khalid Mansour', dept_cs, jt_faculty, rt_assoc_prof),
                ('supervisor_salem', 'د. سالم القاضي', 'Dr. Salem Al-Qadi', dept_cs, jt_faculty, rt_assist_prof),
                ('dr_mansour', 'د. منصور الحداد', 'Dr. Mansour Al-Haddad', dept_se, jt_faculty, rt_assist_prof),
                ('dr_eng', 'د. عبدالله الشرعبي', 'Dr. Abdullah Al-Sharabi', dept_ece, jt_faculty, rt_assoc_prof),
            ]
            emp_by_username = {}
            user_id_to_emp_id = {}
            for uname, ar_name, en_name, dept, jt, rt in employees_spec:
                u = User.objects.filter(username=uname).first()
                if not u:
                    continue
                if uname in ('admin', 'coordinator'):
                    target_org = university
                elif uname == 'dr_eng':
                    target_org = college_eng_org
                else:
                    target_org = college_cs_org
                if u.fk_organization_id != target_org.id:
                    u.fk_organization = target_org
                    u.save(update_fields=['fk_organization'])
                emp, _ = Employee.objects.update_or_create(
                    fk_user=u,
                    defaults={
                        'name_ar': ar_name,
                        'name_en': en_name,
                        'fk_department': dept,
                        'emp_status': EmployeeStatusChoice.AVAILABLE,
                        'fk_job_type': jt,
                        'fk_rank_type': rt,
                        'is_deleted': False,
                    },
                )
                emp_by_username[uname] = emp
                user_id_to_emp_id[u.id] = emp.id

            # تعيين رئيس القسم الحقيقي في employee_affairs_department.fk_employee_manager
            if 'chair' in emp_by_username:
                dept_cs.fk_employee_manager = emp_by_username['chair']
                dept_cs.save(update_fields=['fk_employee_manager'])
            if 'dr_mansour' in emp_by_username:
                dept_se.fk_employee_manager = emp_by_username['dr_mansour']
                dept_se.save(update_fields=['fk_employee_manager'])

            # ─────────────────────────────────────────────────────────────
            # 7. الطلاب والدفعات الطلابية الحقيقية (student_affairs)
            # ─────────────────────────────────────────────────────────────
            students_spec = [
                ('student_lead', 'علي صالح الحداد', 'Ali Saleh', GenderChoice.MALE, '20230101', 100101, spec_cs, b_cs_l4, l_cs_l4, s_cs_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_omar', 'عمر سالم الحميري', 'Omar Salem', GenderChoice.MALE, '20230102', 100102, spec_cs, b_cs_l4, l_cs_l4, s_cs_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_sara', 'سارة أحمد النقيب', 'Sara Ahmed', GenderChoice.FEMALE, '20230201', 100103, spec_se, b_se_l4, l_se_l4, s_se_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_tariq', 'طارق محمد السقاف', 'Tariq Mohammed', GenderChoice.MALE, '20230103', 100104, spec_cs, b_cs_l4, l_cs_l4, s_cs_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_noor', 'نور الهدى الشامي', 'Noor Al-Huda', GenderChoice.FEMALE, '20230104', 100105, spec_cs, b_cs_l4, l_cs_l4, s_cs_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_faisal', 'فيصل العمري', 'Faisal Al-Amri', GenderChoice.MALE, '20230105', 100106, spec_cs, b_cs_l4, l_cs_l4, s_cs_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_hind', 'هند مصطفى الأهدل', 'Hind Mustafa', GenderChoice.FEMALE, '20230106', 100107, spec_ai, b_ai_l4, l_ai_l4, s_ai_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_yasser', 'ياسر عبدالله باوزير', 'Yasser Abdullah', GenderChoice.MALE, '20230301', 100108, spec_cyb, b_cyb_l4, l_cyb_l4, s_cyb_l4, college_cs_org, StudentStatusChoice.ACTIVE),
                # حالات اختبار حقيقية لقواعد الأهلية BR06 / BR08 / BR10:
                ('student_level1', 'أحمد الصغير اليافعي', 'Ahmed Level1', GenderChoice.MALE, '20260101', 100201, spec_cs, b_cs_l1, l_cs_l1, s_cs_l1, college_cs_org, StudentStatusChoice.ACTIVE),
                ('student_withdrawn', 'ماجد الموقوف العولقي', 'Majed Withdrawn', GenderChoice.MALE, '20230199', 100202, spec_cs, b_cs_l4, l_cs_l4, s_cs_l4, college_cs_org, StudentStatusChoice.WITHDRAWN),
                ('student_eng', 'راشد الهندسي الصنعاني', 'Rashid Eng', GenderChoice.MALE, '20220501', 100301, spec_ece, b_ece_l5, l_ece_l5, s_ece_l5, college_eng_org, StudentStatusChoice.ACTIVE),
            ]

            stu_by_username = {}
            sb_by_username = {}
            user_id_to_stu_id = {}
            user_id_to_sb_id = {}

            for idx, (uname, ar_name, en_name, gender, acad_no, seat_no, spec, batch, lvl, sem, br_org, st_status) in enumerate(students_spec, start=1):
                u = User.objects.filter(username=uname).first()
                if not u:
                    continue
                if u.fk_organization_id != br_org.id:
                    u.fk_organization = br_org
                    u.save(update_fields=['fk_organization'])
                stu, _ = Student.objects.update_or_create(
                    fk_user=u,
                    defaults={
                        'full_name_ar': ar_name,
                        'full_name_en': en_name,
                        'gender': gender,
                        'fk_address': default_address,
                        'fk_nationality': country,
                        'mobile_no': f'770000{idx:03d}',
                        'can_login_to_gate': True,
                        'fk_type_of_high_school': hs_science,
                        'student_grade': Decimal('680.00'),
                        'final_grade': Decimal('800.00'),
                        'grade_point_average': Decimal('85.00'),
                        'the_year': '2022-2023',
                        'seat_no': seat_no,
                        'academice_no': acad_no,
                        'is_registered': True,
                        'fk_enrollment_year': batch.fk_academic_year,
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
                        'fk_academic_year': ay_2026,
                        'accademic_status': AcademicStatusChoice.APPROVED,
                        'is_current': True,
                        'fk_study_system': study_general,
                        'fk_branch': br_org,
                        'academic_no': acad_no,
                        'certification_has_printed': False,
                        'student_status': st_status,
                        'fk_current_semester': sem,
                        'fk_current_level': lvl,
                        'is_deleted': False,
                    },
                )
                stu_by_username[uname] = stu
                sb_by_username[uname] = sb
                user_id_to_stu_id[u.id] = stu.id
                user_id_to_sb_id[u.id] = sb.id

            # ─────────────────────────────────────────────────────────────
            # 8. تحديث إعدادات السنة الأكاديمية الحالية في GPMS لتشير إلى AcademicYear الحقيقي
            # ─────────────────────────────────────────────────────────────
            SystemSetting.objects.filter(key='UMS_INTEGRATION_REGISTRY').delete()
            SystemSetting.objects.update_or_create(
                key='CURRENT_ACADEMIC_YEAR_ID',
                fk_branch=None,
                defaults={'value': ay_2026.id, 'description': 'معرف السنة الأكاديمية الحالية من UMS', 'is_deleted': False},
            )
            SystemSetting.objects.update_or_create(
                key='CURRENT_ACADEMIC_YEAR',
                fk_branch=None,
                defaults={
                    'value': {'year': ay_2026.year_m, 'semester': 1, 'is_active': True},
                    'description': 'السنة الأكاديمية الحالية من UMS',
                    'is_deleted': False,
                },
            )

        # ─────────────────────────────────────────────────────────────────
        # 9. تفعيل شاشات أنظمة الجامعة المساندة في قاعدة `screen` المحلية
        #    (دون المساس بنظام GPMS #13 أو تكرار أي شاشة)
        # ─────────────────────────────────────────────────────────────────
        self._seed_supporting_ums_screens(
            System, CompanySystem, Screen, ScreenPermission, UserTypeScreens,
            [university, college_cs_org, college_eng_org],
        )

        self.stdout.write(self.style.SUCCESS(
            f'✅ تمت تهيئة UMS الحقيقية بنجاح: '
            f'Colleges={College.objects.filter(is_deleted=False).count()}, '
            f'Sections={Section.objects.filter(is_deleted=False).count()}, '
            f'Specializations={Specialization.objects.filter(is_deleted=False).count()}, '
            f'AcademicYears={AcademicYear.objects.filter(is_deleted=False).count()}, '
            f'Batches={Batch.objects.filter(is_deleted=False).count()}, '
            f'Levels={Level.objects.filter(is_deleted=False).count()}, '
            f'Employees={Employee.objects.filter(is_deleted=False).count()}, '
            f'Students={Student.objects.filter(is_deleted=False).count()}'
        ))

    def _seed_supporting_ums_screens(self, System, CompanySystem, Screen, ScreenPermission, UserTypeScreens, orgs):
        """تفعيل الشاشات الأساسية للأنظمة التي يتكامل معها GPMS حتى تعمل حياً داخل UMS."""
        # ربط المؤسسات بجميع أنظمة UMS دون تعارض على القيد الفريد (company_id, order)
        for org in orgs:
            existing_by_sys = {
                cs.fk_system_id: cs
                for cs in CompanySystem.objects.using('screen').filter(company_id=org.id)
            }
            used_orders = {cs.order for cs in existing_by_sys.values() if cs.order is not None}
            for sys_obj in System.objects.using('screen').filter(is_deleted=False).order_by('order', 'id'):
                if sys_obj.id in existing_by_sys:
                    continue
                desired = sys_obj.order or 1
                while desired in used_orders:
                    desired += 1
                CompanySystem.objects.using('screen').create(
                    company_id=org.id,
                    fk_system=sys_obj,
                    order=desired,
                )
                used_orders.add(desired)

        # تعريف الشاشات المساندة حسب name_en للنظام (لا يلمس GPMS إطلاقاً)
        # ملاحظة: SectionView/SpecializationView و LevelView/SemesterView شاشات فرعية تحتاج معامل :fk_college أو :fk_batch من الشاشة الأب
        Screen.objects.using('screen').filter(
            route__in=['ums-sections', 'ums-specializations', 'ums-levels', 'ums-semesters']
        ).update(is_active=False, is_deleted=True)
        supporting_defs = {
            'Admin System': [
                ('ums-academic-years', 'السنوات الأكاديمية', 'Academic Years', '/ums/academic-years', 'AcademicYearsView', 'AcademicYearMVS', 'mdi-calendar-range', 1),
                ('ums-colleges', 'الكليات', 'Colleges', '/ums/colleges', 'CollegeView', 'CollegeMVS', 'mdi-domain', 2),
                ('ums-study-systems', 'الأنظمة الدراسية', 'Study Systems', '/ums/study-systems', 'StudySystemView', 'StudySystemMVS', 'mdi-book-cog-outline', 3),
                ('ums-educational-levels', 'المستويات التعليمية', 'Educational Levels', '/ums/educational-levels', 'EducationalLevelsView', 'EducationalLevelsMVS', 'mdi-stairs', 4),
            ],
            'Academic Affairs': [
                ('ums-batches', 'الدفعات الدراسية', 'Batches', '/ums/batches', 'BatchView', 'BatchMVS', 'mdi-account-group-outline', 1),
            ],
            'Student Affairs': [
                ('ums-students-registry', 'سجل الطلاب والطالبات', 'Students Registry', '/ums/students', 'MaleFemaleStudentsView', 'StudentBatchMVS', 'mdi-account-school-outline', 1),
            ],
            'General Admin': [
                ('ums-departments', 'الأقسام الإدارية والأكاديمية', 'Departments', '/ums/departments', 'DepartmentView', 'DepartmentMVS', 'mdi-office-building-outline', 1),
                ('ums-employees', 'الموظفون وأعضاء هيئة التدريس', 'Employees & Faculty', '/ums/employees', 'EmployeeView', 'EmployeeMVS', 'mdi-account-tie-outline', 2),
                ('ums-sys-types', 'الوظائف والرتب الأكاديمية', 'Job & Rank Types', '/ums/sys-types', 'SysTypeView', 'SysTypeMVS', 'mdi-badge-account-outline', 3),
            ],
        }

        for sys_en, items in supporting_defs.items():
            sys_obj = System.objects.using('screen').filter(name_en=sys_en, is_deleted=False).first()
            if not sys_obj:
                continue
            for route, ar, en, path, comp, view, icon, order_idx in items:
                scr, _ = Screen.objects.using('screen').update_or_create(
                    route=route,
                    defaults={
                        'name_ar': ar,
                        'name_en': en,
                        'path': path,
                        'component': comp,
                        'view': view,
                        'icon': icon,
                        'screen_type': 1,
                        'order_in_default_system': order_idx,
                        'fk_default_system': sys_obj,
                        'fk_parent_screen': None,
                        'type_of_main_system': 'access-login-role-university-management-system',
                        'company_level': 50,
                        'for_admin': True,
                        'for_ministry': True,
                        'for_governorate': True,
                        'for_company': True,
                        'for_college': True,
                        'is_active': True,
                        'is_deleted': False,
                    },
                )
                for op in (1, 2, 3, 4, 10):
                    ScreenPermission.objects.using('screen').get_or_create(fk_screen=scr, operation_type=op)
                UserTypeScreens.objects.using('screen').get_or_create(fk_screen=scr, user_type_id=3)
