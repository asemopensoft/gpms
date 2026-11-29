"""
gpms/management/commands/seed_gpms_demo_data.py
أمر زراعة بيانات تجريبية (Demo Data) شاملة وواقعية ومترابطة لنظام GPMS v9.

يغطي:
1. المستخدمين والأدوار (المنسق، المشرفين، رئيس القسم، الطلاب، المسؤول)
2. التصنيفات الديناميكية (أنواع المخرجات، المسارات، الصعوبة، القطاعات، الوسوم)
3. بنك المشاريع المقترحة ونطاقات الإتاحة (تخصصات، مستويات، جامعات، قرارات نشر، تاغات)
4. المشاريع المنفذة والأرشيف
5. الفرق والعضويات (حالات: قيد التشكيل، بانتظار الاعتماد، معتمد، قيد التنفيذ، مكتمل)
6. طلبات الانضمام وطلبات الانسحاب وسجلات قرارات الفرق
7. اقتراحات الطلاب ومراحل دراستها
8. البروبوزلات والإصدارات ومراجعات المشرفين وقرارات رؤساء الأقسام
9. الدليل الأكاديمي (رحلة الطالب، مجموعات المعايير المتزنة بنسبة 100%، معايير التقييم)
10. الخرائط السنوية ومراحلها الزمنية والخدمات المشتركة
11. المحتوى والأسئلة الشائعة، الإعلانات، صفحات المحتوى، عناصر المنظومة، الإعدادات، واستفسارات التواصل
12. سجلات التدقيق والأمان
"""
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone
from datetime import timedelta, date, time
from decimal import Decimal
from django.contrib.auth.hashers import make_password
from gpms.services import ProposalService, SettingsService, GradingService


def _make_demo_pdf(filename: str, label: str) -> ContentFile:
    """QA-013: توليد ملف PDF صالح (%PDF-1.4) للبيانات التجريبية لتفادي ProposalVersion بدون ملف."""
    payload = (
        f"%PDF-1.4\n"
        f"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        f"2 0 obj\n<< /Type /Pages /Kids [] /Count 0 >>\nendobj\n"
        f"% GPMS Demo Proposal: {label}\n"
        f"trailer\n<< /Root 1 0 R >>\n%%EOF\n"
    ).encode("utf-8")
    return ContentFile(payload, name=filename)

from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.screens.models.system import System, CompanySystem
from config.levels import CompanyLevel, TypeOfMainSystemChoices

from gpms.models import (
    OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag,
    SuggestedProject, SuggestedProjectRevision, SuggestedProjectSpecialization, SuggestedProjectLevel,
    SuggestedProjectUniversity, ProjectPublicationDecision, ProjectTag, ExecutedProject,
    ProjectTeam, TeamMember, TeamDecisionLog, TeamJoinRequest, TeamWithdrawalRequest, TeamInvitation,
    StudentSuggestion, StudentProposal, ProposalVersion, ProposalReview, ProposalChairDecision,
    JourneyStep, CriteriaSet, SelectionCriterion,
    RoadmapTemplate, MasterRoadmapPhase, YearlyRoadmap, YearlyRoadmapPhase, TeamProgressUpdate, SharedService,
    FAQCategory, FAQ, ContentPage, Announcement, EcosystemNode, SystemSetting,
    ContactInquiry, AuditLog,
    DefenseCommittee, DefenseCommitteeMember, DefenseSession,
    GradeScheme, TeamGradeRecord, StudentIndividualGrade,
    SupervisionMeeting, MeetingAttendance,
    GPMSNotification,
)
from gpms.choices import (
    PublicationStatusChoices, RevisionReviewStatusChoices, ExecutedProjectStatusChoices,
    TeamStatusChoices, MemberStatusChoices,
    JoinRequestStatusChoices, WithdrawalRequestStatusChoices, InvitationStatusChoices,
    ProposalStatusChoices, DecisionChoices, SuggestionStatusChoices,
    ProgressUpdateStatusChoices, DeliverableTypeChoices,
    DefenseRoleChoices, DefenseSessionStatusChoices,
    GradeRatificationStatusChoices, AttendanceStatusChoices,
    NotificationCategoryChoices, NotificationSeverityChoices,
)


class Command(BaseCommand):
    help = 'زراعة بيانات تجريبية واقعية ومتكاملة لنظام GPMS تغطي جميع الشاشات وحالات سير العمل'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("═" * 65))
        self.stdout.write(self.style.NOTICE("🚀 بدء زراعة البيانات التجريبية الشاملة لنظام GPMS (v9)..."))
        self.stdout.write(self.style.NOTICE("═" * 65))

        stats = {}

        from django.core.management import call_command
        from system_management.models.AcademicYear import AcademicYear
        from system_management.models.Section import Section
        from system_management.models.Specialization import Specialization
        from employee_affairs.models.Employee import Employee
        from student_affairs.models.Student import Student
        from student_affairs.models.StudentBatch import StudentBatch

        # ضمان وجود بيئة UMS الأكاديمية (الأقسام، التخصصات، السنوات، الموظفون، الطلاب) أولاً قبل إنشاء مفاتيح GPMS الأجنبية
        if (
            not AcademicYear.objects.filter(is_deleted=False).exists()
            or not Section.objects.filter(is_deleted=False).exists()
            or not Student.objects.filter(is_deleted=False).exists()
            or not Employee.objects.filter(is_deleted=False).exists()
        ):
            call_command('seed_ums_local_environment')

        with transaction.atomic():
            # ─────────────────────────────────────────────────────────────
            # 1. المؤسسات والمستخدمين ومرجعيات UMS الحقيقية (ORM مباشر)
            # ─────────────────────────────────────────────────────────────
            university = (
                Organization.objects.filter(branch_no="DSU-01", is_deleted=False).first()
                or Organization.objects.filter(company_level=CompanyLevel.COMPANY, is_deleted=False).order_by('id').first()
            )
            if not university:
                university = Organization.objects.create(
                    name_ar="جامعة العلوم الرقمية",
                    name_en="Digital Sciences University",
                    company_level=CompanyLevel.COMPANY,
                    type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
                    branch_no="DSU-01",
                    description="الجامعة الأم الحاضنة لكليات الحاسوب والهندسة والعلوم التطبيقية.",
                )
            college = (
                Organization.objects.filter(branch_no="FCIT-01", is_deleted=False).first()
                or Organization.objects.filter(
                    fk_parent_organization=university, company_level=CompanyLevel.COLLEGE, is_deleted=False
                ).order_by('id').first()
            )
            if not college:
                college = Organization.objects.create(
                    name_ar="كلية الحاسوب وتقنية المعلومات",
                    name_en="Faculty of Computer & Information Technology",
                    company_level=CompanyLevel.COLLEGE,
                    type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
                    fk_parent_organization=university,
                    branch_no="FCIT-01",
                    description="الكلية الحاضنة لأقسام علوم الحاسوب، الذكاء الاصطناعي، وهندسة البرمجيات.",
                )

            gpms_system = System.objects.using('screen').filter(name_en='GPMS System', is_deleted=False).first()
            if gpms_system:
                for org in [university, college]:
                    CompanySystem.objects.using('screen').get_or_create(
                        company_id=org.id,
                        fk_system_id=gpms_system.id,
                        defaults={'order': gpms_system.order or 13}
                    )

            ay_2026 = (
                AcademicYear.objects.filter(is_cournt=True, is_deleted=False).order_by('-id').first()
                or AcademicYear.objects.filter(is_deleted=False).order_by('-id').first()
            )
            ay_2025 = (
                AcademicYear.objects.filter(year_m='2025-2026', is_deleted=False).first()
                or ay_2026
            )
            sec_cs = (
                Section.objects.filter(section_code='CS-AI', is_deleted=False).first()
                or Section.objects.filter(is_deleted=False).order_by('id').first()
            )
            sec_se = (
                Section.objects.filter(section_code='SE-IS', is_deleted=False).first()
                or sec_cs
            )
            spec_cs = (
                Specialization.objects.filter(specialization_code='CS', is_deleted=False).first()
                or Specialization.objects.filter(is_deleted=False).order_by('id').first()
            )
            spec_ai = Specialization.objects.filter(specialization_code='AI', is_deleted=False).first() or spec_cs
            spec_se = Specialization.objects.filter(specialization_code='SE', is_deleted=False).first() or spec_cs
            spec_cyb = Specialization.objects.filter(specialization_code='CYB', is_deleted=False).first() or spec_cs

            # أنواع المستخدمين
            user_type_model = User._meta.get_field('fk_user_type').related_model
            ut_student, _ = user_type_model.objects.get_or_create(id=2, defaults={"name_ar": "طالب", "name_en": "student", "is_active": True})
            ut_employee, _ = user_type_model.objects.get_or_create(id=3, defaults={"name_ar": "موظف", "name_en": "employee", "is_active": True})
            ut_teacher, _ = user_type_model.objects.get_or_create(id=5, defaults={"name_ar": "مدرس", "name_en": "teacher", "is_active": True})

            # المستخدمون — توزيع نظيف للأدوار المعتمدة R01–R07 دون منح الطلاب صلاحيات superuser/staff
            users_spec = [
                ("admin", "admin@gpms.edu", "م. سلطان", "الحربي (مدير النظام العام)", ut_employee, True, True, True),
                ("coordinator", "coordinator@gpms.edu", "د. أحمد", "العماري (منسق المشاريع المركزي)", ut_employee, True, True, True),
                ("data_entry", "entry@gpms.edu", "أ. ماجد", "السعيد (مدخل بيانات المشاريع)", ut_employee, False, False, False),
                ("uni_admin", "uni.admin@gpms.edu", "د. نبيل", "الكبسي (مسؤول الجامعة)", ut_employee, False, False, False),
                ("supervisor", "dr.khalid@gpms.edu", "د. خالد", "منصور (مشرف أكاديمي)", ut_teacher, False, False, False),
                ("supervisor_salem", "dr.salem@gpms.edu", "د. سالم", "القاضي (مشرف ذكاء اصطناعي)", ut_teacher, False, False, False),
                ("chair", "chair.cs@gpms.edu", "د. فاطمة", "الزهراء (رئيس القسم)", ut_employee, False, False, False),
                ("student_lead", "ali.lead@gpms.edu", "علي", "صالح (ممثل الفريق الأول)", ut_student, False, False, False),
                ("student_omar", "omar.member@gpms.edu", "عمر", "سالم (عضو الفريق الأول)", ut_student, False, False, False),
                ("student_sara", "sara.member@gpms.edu", "سارة", "أحمد (عضو الفريق الأول)", ut_student, False, False, False),
                ("student_tariq", "tariq.student@gpms.edu", "طارق", "محمد (ممثل الفريق الثاني)", ut_student, False, False, False),
                ("student_noor", "noor.student@gpms.edu", "نور", "الهدى (عضو الفريق الثاني)", ut_student, False, False, False),
                ("student_faisal", "faisal.student@gpms.edu", "فيصل", "العمري (عضو الفريق الثاني)", ut_student, False, False, False),
                ("student_hind", "hind.student@gpms.edu", "هند", "مصطفى (ممثلة الفريق الثالث)", ut_student, False, False, False),
                ("student_yasser", "yasser.student@gpms.edu", "ياسر", "عبدالله (طالب مؤهل متاح للانضمام)", ut_student, False, False, False),
            ]
            CustomGroup = User._meta.get_field('groups').related_model
            user_group_map = {
                "admin": "GPMS Administrators",
                "coordinator": "GPMS Administrators",
                "data_entry": "GPMS Data Entry",
                "uni_admin": "GPMS University Admins",
                "chair": "GPMS Department Heads",
                "supervisor": "GPMS Supervisors",
                "supervisor_salem": "GPMS Supervisors",
            }
            users = {}
            for uname, email, fname, lname, utype, is_staff, is_super, is_mgr in users_spec:
                target_org = university if uname in ("admin", "coordinator") else college
                u, _ = User.objects.update_or_create(
                    username=uname,
                    defaults={
                        "email": email,
                        "first_name": fname,
                        "last_name": lname,
                        "password": make_password("Admin@123456"),
                        "fk_organization": target_org,
                        "fk_user_type": utype,
                        "is_staff": is_staff,
                        "is_superuser": is_super,
                        "is_manager": is_mgr,
                        "is_active": True,
                        "is_approved": True,
                    }
                )
                grp_name = user_group_map.get(uname, "GPMS Students" if utype.id == 2 else None)
                if grp_name:
                    grp = CustomGroup.objects.filter(name_en=grp_name).first()
                    if grp:
                        u.groups.add(grp)
                users[uname] = u

            emp_of = lambda uname: Employee.objects.get(fk_user=users[uname], is_deleted=False)
            stu_of = lambda uname: Student.objects.get(fk_user=users[uname], is_deleted=False)
            sb_of = lambda uname: StudentBatch.objects.filter(
                fk_student=stu_of(uname), is_current=True, is_deleted=False
            ).order_by('-id').first()
            self.stdout.write(self.style.SUCCESS(f"✓ المستخدمون والمؤسسات ومرجعيات UMS جاهزة ({len(users)} مستخدمين)"))

            # ─────────────────────────────────────────────────────────────
            # 2. التصنيفات الديناميكية (Classifications)
            # ─────────────────────────────────────────────────────────────
            ot_specs = [
                ("مشروع برمجي تطبيقي", "Software Application", "SW", "mdi-laptop", "#2563eb", "تطبيقات الويب والموبايل والأنظمة السحابية", 1),
                ("نظام ذكاء اصطناعي وتعلم عميق", "AI & Deep Learning System", "AI", "mdi-brain", "#7c3aed", "حلول الذكاء الاصطناعي وتحليل البيانات والتعلم الآلي", 2),
                ("نظام مدمج وإنترنت الأشياء (IoT)", "Embedded & IoT System", "IOT", "mdi-chip", "#059669", "الأنظمة المدمجة والحساسات الذكية وشبكات الأجهزة", 3),
                ("دراسة بحثية واستشارية تطبيقية", "Applied Research & Consulting", "RES", "mdi-book-open-page-variant", "#d97706", "الأبحاث العلمية الميدانية والحلول النظرية التطبيقية", 4),
            ]
            ots = {}
            for ar, en, code, icon, color, desc, order in ot_specs:
                o, _ = OutputType.objects.get_or_create(
                    name_ar=ar,
                    defaults={"name_en": en, "code_prefix": code, "icon": icon, "color": color, "description": desc, "order": order}
                )
                ots[code] = o
            stats['OutputType'] = OutputType.objects.count()

            tracks_specs = [
                ("مسار الذكاء الاصطناعي ومعالجة البيانات", "AI & Data Science Track", "mdi-robot", "#7c3aed", "تطوير نماذج ذكية وتحليل البيانات الضخمة", ["Python", "TensorFlow", "Pandas"], ["مهندس ذكاء اصطناعي", "عالم بيانات"], "أحد أعلى المجالات طلباً"),
                ("مسار هندسة البرمجيات والأنظمة الموزعة", "Software Engineering Track", "mdi-code-braces", "#2563eb", "معمارية البرمجيات والأنظمة السحابية والميكروسيرفس", ["Django", "Vue.js", "Docker", "Kubernetes"], ["مهندس برمجيات أول", "معماري حلول سحابية"], "أساس التحول الرقمي"),
                ("مسار الأمن السيبراني وحماية الشبكات", "Cybersecurity Track", "mdi-shield-check", "#dc2626", "تأمين التطبيقات والشبكات واختبار الاختراق", ["Network Security", "Cryptography", "Ethical Hacking"], ["محلل أمن سيبراني", "مهندس حماية معلومات"], "حماية الأصول الرقمية القومية"),
                ("مسار الصحة الرقمية والطب الذكي", "Digital Health Track", "mdi-hospital-box", "#059669", "أتمتة الرعاية الطبية وتصنيف الصور الطبية", ["Medical Imaging", "DICOM", "FastAPI"], ["مطور حلول صحية", "باحث معلوماتية طبية"], "خدمة القطاع الإنساني والصحي"),
            ]
            tracks = {}
            for ar, en, icon, color, desc, skills, careers, why in tracks_specs:
                t, _ = ProjectTrack.objects.get_or_create(
                    name_ar=ar,
                    defaults={"name_en": en, "icon": icon, "color": color, "description": desc, "skills": skills, "career_paths": careers, "why_important": why}
                )
                tracks[ar] = t
            stats['ProjectTrack'] = ProjectTrack.objects.count()

            diff_specs = [
                ("مبتدئ / أساسي", "Beginner / Basic", "#10b981", "مشاريع مناسبة لفرق تعتمد تقنيات معيارية مستقرة", 1),
                ("متوسط", "Intermediate", "#3b82f6", "مشاريع تتطلب معمارية متعددة الطبقات وتكامل تقنيات", 2),
                ("متقدم / ريادي", "Advanced / Entrepreneurial", "#ef4444", "مشاريع بحثية معقدة ونماذج ابتكارية واعدة للتسويق", 3),
            ]
            diffs = {}
            for ar, en, color, desc, order in diff_specs:
                d, _ = DifficultyLevel.objects.get_or_create(
                    name_ar=ar,
                    defaults={"name_en": en, "color": color, "description": desc, "order": order}
                )
                diffs[ar] = d
            stats['DifficultyLevel'] = DifficultyLevel.objects.count()

            sec_specs = [
                ("القطاع الصحي والمستشفيات", "Healthcare & Hospitals", "mdi-hospital-building", "#059669", "المؤسسات الطبية ومراكز الأبحاث الصحية"),
                ("القطاع التعليمي والجامعات", "Education & Universities", "mdi-school", "#2563eb", "المنظومات الأكاديمية والمدارس والجامعات"),
                ("القطاع المالي والمصرفي", "Financial & Banking", "mdi-bank", "#d97706", "البنوك، شركات المدفوعات والتقنية المالية FinTech"),
                ("المدن الذكية والبيئة", "Smart Cities & Environment", "mdi-city-variant", "#0284c7", "إدارة الطاقة، النقل الذكي والاستدامة البيئية"),
            ]
            secs = {}
            for ar, en, icon, color, desc in sec_specs:
                s, _ = TargetSector.objects.get_or_create(
                    name_ar=ar,
                    defaults={"name_en": en, "icon": icon, "color": color, "description": desc}
                )
                secs[ar] = s
            stats['TargetSector'] = TargetSector.objects.count()

            tags_names = [
                ("Python", "#3776AB"), ("Django", "#092E20"), ("Vue.js", "#4FC08D"),
                ("FastAPI", "#009688"), ("Machine Learning", "#FF6F00"), ("Computer Vision", "#4285F4"),
                ("IoT", "#E65100"), ("Docker", "#2496ED"), ("PostgreSQL", "#336791"),
                ("NLP", "#9C27B0"), ("Blockchain", "#F7931A"), ("Cybersecurity", "#D32F2F")
            ]
            tags = {}
            for tname, tcol in tags_names:
                tg, _ = Tag.objects.get_or_create(name=tname, defaults={"color": tcol, "description": f"تقنية ومجال {tname}"})
                tags[tname] = tg
            stats['Tag'] = Tag.objects.count()

            # ─────────────────────────────────────────────────────────────
            # 3. بنك المشاريع المقترحة ونطاقات الإتاحة (Suggested Projects)
            # ─────────────────────────────────────────────────────────────
            projects_data = [
                {
                    "number": "PRJ-2026-001",
                    "title": "منظومة الكشف والتشخيص المبكر لأمراض الصدر باستخدام الرؤية الحاسوبية",
                    "output": ots["AI"],
                    "track": tracks["مسار الصحة الرقمية والطب الذكي"],
                    "diff": diffs["متقدم / ريادي"],
                    "sector": secs["القطاع الصحي والمستشفيات"],
                    "desc": "منصة برمجية متكاملة تقوم بقراءة وتصنيف صور الأشعة المقطعية والصدرية بالأشعة السينية وتقديم تحليل فوري يساعد الكوادر الطبية.",
                    "prob": "الضغط الكبير على أقسام الأشعة ونقص أخصائيي التشخيص في المناطق النائية وصعوبة التشخيص السريع للحالات الحرجة.",
                    "student_benefits": ["التدريب على نماذج Vision Transformers", "التعامل مع الصيغ الطبية DICOM", "بناء منصة متكاملة آمنة"],
                    "suggested_tech": ["Python", "PyTorch", "FastAPI", "Vue.js", "PostgreSQL"],
                    "min": 3, "max": 5, "duration": "8 أشهر",
                    "is_all_spec": False, "is_all_levels": False, "is_all_uni": True,
                    "is_published": True, "status": PublicationStatusChoices.PUBLISHED,
                    "tags": ["Python", "Machine Learning", "Computer Vision", "Vue.js", "FastAPI"]
                },
                {
                    "number": "PRJ-2026-002",
                    "title": "نظام ذكي لإدارة وترشيد استهلاك الطاقة في المباني الجامعية عبر IoT",
                    "output": ots["IOT"],
                    "track": tracks["مسار الذكاء الاصطناعي ومعالجة البيانات"],
                    "diff": diffs["متوسط"],
                    "sector": secs["المدن الذكية والبيئة"],
                    "desc": "شبكة حساسات لاسلكية لمراقبة استهلاك الطاقة وتوزيع الأحمال الكهربائية آلياً وإرسال تنبيهات استباقية بالهدر والأعطال.",
                    "prob": "ارتفاع فواتير الطاقة داخل الحرم الجامعي وصعوبة مراقبة الاستهلاك في المباني الكبيرة بشكل لحظي ومستمر.",
                    "student_benefits": ["برمجة المتحكمات الدقيقة وتوصيل الحساسات", "معالجة البيانات اللحظية Streams", "بناء لوحات مؤشرات الأداء"],
                    "suggested_tech": ["IoT", "Python", "MQTT", "Django", "Vue.js"],
                    "min": 2, "max": 4, "duration": "6 أشهر",
                    "is_all_spec": True, "is_all_levels": True, "is_all_uni": True,
                    "is_published": True, "status": PublicationStatusChoices.PUBLISHED,
                    "tags": ["IoT", "Python", "Django", "Vue.js"]
                },
                {
                    "number": "PRJ-2026-003",
                    "title": "منصة التوثيق اللامركزي للشهادات الأكاديمية وحمايتها من التزوير",
                    "output": ots["SW"],
                    "track": tracks["مسار الأمن السيبراني وحماية الشبكات"],
                    "diff": diffs["متقدم / ريادي"],
                    "sector": secs["القطاع التعليمي والجامعات"],
                    "desc": "نظام يتيح لأرباب العمل والجامعات التحقق الفوري من صحة الشهادات الصادرة باستخدام التوقيع الرقمي المشفر وسلاسل الكتل.",
                    "prob": "انتشار تزوير الشهادات والوقت الطويل المستغرق في مصادقة الوثائق وتعميدها بين الجهات الرسمية والوزارات.",
                    "student_benefits": ["فهم آليات التشفير اللامركزي", "تطبيق معايير أمان وتشفير عالية", "تكامل الأنظمة عبر REST APIs"],
                    "suggested_tech": ["Django", "Vue.js", "PostgreSQL", "Docker", "Blockchain"],
                    "min": 3, "max": 4, "duration": "7 أشهر",
                    "is_all_spec": False, "is_all_levels": True, "is_all_uni": False,
                    "is_published": True, "status": PublicationStatusChoices.PUBLISHED,
                    "tags": ["Django", "Vue.js", "PostgreSQL", "Docker", "Blockchain"]
                },
                {
                    "number": "PRJ-2026-004",
                    "title": "المساعد الأكاديمي الذكي المخصص لطلاب الجامعات بتقنيات LLM و RAG",
                    "output": ots["AI"],
                    "track": tracks["مسار هندسة البرمجيات والأنظمة الموزعة"],
                    "diff": diffs["متقدم / ريادي"],
                    "sector": secs["القطاع التعليمي والجامعات"],
                    "desc": "وكيل ذكي مخصص للإجابة الدقيقة على استفسارات الطلاب والباحثين مستنداً إلى مصادر ولوائح ومقررات الكلية الرسمية.",
                    "prob": "صعوبة العثور على المعلومة الدقيقة في الوثائق واللوائح الجامعية وضغط الاستفسارات المتكررة على المرشدين.",
                    "student_benefits": ["التعامل مع نماذج RAG وقواعد البيانات الشعاعية", "هندسة الأوامر المتقدمة", "تطوير واجهات المحادثة الذكية"],
                    "suggested_tech": ["Python", "FastAPI", "NLP", "Vue.js", "Docker"],
                    "min": 2, "max": 4, "duration": "6 أشهر",
                    "is_all_spec": True, "is_all_levels": True, "is_all_uni": True,
                    "is_published": True, "status": PublicationStatusChoices.PUBLISHED,
                    "tags": ["Python", "FastAPI", "NLP", "Docker"]
                },
                {
                    "number": "PRJ-2026-005",
                    "title": "نظام الكشف الاستباقي عن الهجمات السيبرانية في البنوك باستخدام الذكاء الاصطناعي",
                    "output": ots["SW"],
                    "track": tracks["مسار الأمن السيبراني وحماية الشبكات"],
                    "diff": diffs["متقدم / ريادي"],
                    "sector": secs["القطاع المالي والمصرفي"],
                    "desc": "منظومة أمنية لتحليل حركة المرور الشبكية للقطاع المصرفي واكتشاف أنماط التسلل غير المألوفة لحظياً.",
                    "prob": "تزايد الهجمات السيبرانية المتقدمة (APTs) وصعوبة اكتشافها بالطرق التقليدية المعتمدة على القواعد الثابتة.",
                    "student_benefits": ["تحليل سجلات الأمان Network Logs", "تدريب نماذج الكشف عن الشذوذ Anomaly Detection"],
                    "suggested_tech": ["Python", "Machine Learning", "Docker", "Cybersecurity"],
                    "min": 3, "max": 5, "duration": "8 أشهر",
                    "is_all_spec": False, "is_all_levels": False, "is_all_uni": True,
                    "is_published": False, "status": PublicationStatusChoices.PENDING_REVIEW,
                    "tags": ["Python", "Cybersecurity", "Machine Learning"]
                },
                {
                    "number": "PRJ-2026-006",
                    "title": "تطبيق إدارة العيادات الطبية الريفية والربط مع المستشفيات المركزية",
                    "output": ots["SW"],
                    "track": tracks["مسار الصحة الرقمية والطب الذكي"],
                    "diff": diffs["مبتدئ / أساسي"],
                    "sector": secs["القطاع الصحي والمستشفيات"],
                    "desc": "تطبيق ويب وجوال لإدارة المواعيد والملفات الطبية للعيادات الريفية مع دعم العمل دون اتصال بالإنترنت Offline-first.",
                    "prob": "انقطاع الإنترنت في المناطق الريفية وصعوبة متابعة التاريخ المرضي بين المراكز الصحية المختلفة.",
                    "student_benefits": ["مزامنة البيانات Offline/Online", "تصميم تجربة مستخدم مبسطة للمناطق ذات الموارد المحدودة"],
                    "suggested_tech": ["Vue.js", "Django", "PostgreSQL"],
                    "min": 2, "max": 4, "duration": "5 أشهر",
                    "is_all_spec": True, "is_all_levels": True, "is_all_uni": True,
                    "is_published": False, "status": PublicationStatusChoices.DRAFT,
                    "tags": ["Vue.js", "Django", "PostgreSQL"]
                },
                {
                    "number": "PRJ-2026-007",
                    "title": "محرك البحث الدلالي في الوثائق والأحكام القضائية العربية",
                    "output": ots["RES"],
                    "track": tracks["مسار الذكاء الاصطناعي ومعالجة البيانات"],
                    "diff": diffs["متوسط"],
                    "sector": secs["القطاع التعليمي والجامعات"],
                    "desc": "محرك بحث ذكي يفهم السياق القانوني ويستخرج السوابق القضائية المشابهة بدقة عالية من أرشيف المحاكم.",
                    "prob": "تراكم آلاف الوثائق القانونية الورقية وصعوبة البحث اليدوي عن نصوص الأحكام ذات الصلة.",
                    "student_benefits": ["معالجة اللغة العربية NLP الصعبة", "بناء فهارس دلالية Vector Indices"],
                    "suggested_tech": ["Python", "NLP", "FastAPI"],
                    "min": 2, "max": 3, "duration": "6 أشهر",
                    "is_all_spec": True, "is_all_levels": True, "is_all_uni": True,
                    "is_published": False, "status": PublicationStatusChoices.ARCHIVED,
                    "tags": ["Python", "NLP", "FastAPI"]
                },
            ]

            projects = {}
            for p in projects_data:
                tag_list = p.pop("tags")
                proj, _ = SuggestedProject.objects.update_or_create(
                    number=p["number"],
                    defaults={
                        "title": p["title"],
                        "fk_output_type": p["output"],
                        "fk_track": p["track"],
                        "fk_difficulty": p["diff"],
                        "fk_sector": p["sector"],
                        "description": p["desc"],
                        "problem": p["prob"],
                        "student_benefits": p["student_benefits"],
                        "suggested_tech": p["suggested_tech"],
                        "min_team_size": p["min"],
                        "max_team_size": p["max"],
                        "estimated_duration": p["duration"],
                        "is_all_specializations": p["is_all_spec"],
                        "is_all_levels": p["is_all_levels"],
                        "is_all_universities": p["is_all_uni"],
                        "is_published": p["is_published"],
                        "publication_status": p["status"],
                        "fk_created_by": users["coordinator"],
                        "fk_created_by_org": college,
                        "fk_approved_by": users["coordinator"] if p["is_published"] else None,
                        "approved_at": timezone.now() if p["is_published"] else None,
                    }
                )
                for tg_name in tag_list:
                    if tg_name in tags:
                        ProjectTag.objects.get_or_create(fk_project=proj, fk_tag=tags[tg_name])
                projects[p["number"]] = proj
            stats['SuggestedProject'] = SuggestedProject.objects.count()
            stats['ProjectTag'] = ProjectTag.objects.count()

            # قيود التخصصات والمستويات والجامعات للمشاريع المقيدة (بمفاتيح ForeignKey حقيقية نحو UMS)
            p1 = projects["PRJ-2026-001"]
            for spec_obj in [spec_cs, spec_ai, spec_se]:
                SuggestedProjectSpecialization.objects.get_or_create(fk_project=p1, fk_specialization=spec_obj)
            for lvl in [4, 5]:
                SuggestedProjectLevel.objects.get_or_create(fk_project=p1, level_number=lvl)

            p3 = projects["PRJ-2026-003"]
            for spec_obj in [spec_cs, spec_cyb]:
                SuggestedProjectSpecialization.objects.get_or_create(fk_project=p3, fk_specialization=spec_obj)
            SuggestedProjectUniversity.objects.get_or_create(fk_project=p3, fk_branch=college)

            stats['SuggestedProjectSpecialization'] = SuggestedProjectSpecialization.objects.count()
            stats['SuggestedProjectLevel'] = SuggestedProjectLevel.objects.count()
            stats['SuggestedProjectUniversity'] = SuggestedProjectUniversity.objects.count()

            # قرارات النشر
            ProjectPublicationDecision.objects.get_or_create(
                fk_project=projects["PRJ-2026-001"],
                decision=PublicationStatusChoices.PUBLISHED,
                defaults={
                    "fk_actor": users["coordinator"],
                    "reason": "مشروع استراتيجي مكتمل المواصفات ومرتبط بأولويات البحث العلمي للكلية.",
                }
            )
            ProjectPublicationDecision.objects.get_or_create(
                fk_project=projects["PRJ-2026-005"],
                decision=PublicationStatusChoices.PENDING_REVIEW,
                defaults={
                    "fk_actor": users["chair"],
                    "reason": "تمت مراجعة الفكرة الأولية، وبانتظار استكمال مصفوفة المتطلبات الأمنية من قسم الشبكات.",
                }
            )
            stats['ProjectPublicationDecision'] = ProjectPublicationDecision.objects.count()

            # إصدارات تعديل المشاريع (SuggestedProjectRevision)
            SuggestedProjectRevision.objects.update_or_create(
                fk_project=projects["PRJ-2026-001"],
                revision_no=1,
                defaults={
                    "snapshot_json": {
                        "title": projects["PRJ-2026-001"].title,
                        "min_team_size": projects["PRJ-2026-001"].min_team_size,
                        "max_team_size": projects["PRJ-2026-001"].max_team_size,
                    },
                    "fk_changed_by": users["coordinator"],
                    "review_status": RevisionReviewStatusChoices.APPROVED,
                    "fk_decided_by": users["coordinator"],
                    "decided_at": timezone.now() - timedelta(days=35),
                    "reason": "النسخة المعتمدة الأولى عند النشر",
                }
            )
            stats['SuggestedProjectRevision'] = SuggestedProjectRevision.objects.count()

            # المشاريع المنفذة (الأرشيف)
            exec_proj1, _ = ExecutedProject.objects.update_or_create(
                title="منظومة الأرشفة الذكية وتصنيف الوثائق الرسمية بالذكاء الاصطناعي",
                defaults={
                    "fk_suggested_project": projects["PRJ-2026-001"],
                    "fk_branch": college,
                    "fk_academic_year": ay_2025,
                    "fk_section": sec_cs,
                    "fk_supervisor_employee": emp_of("supervisor"),
                    "team_members_snapshot": [
                        {"name": "محمد علي يحيى", "role": "قائد ومطور الذكاء الاصطناعي", "grade": 98},
                        {"name": "أروى عبدالرحمن", "role": "مهندسة معالجة البيانات والربط", "grade": 95},
                        {"name": "حمزة فيصل الجعفري", "role": "مطور واجهات المستخدم والنظام", "grade": 96},
                    ],
                    "methodologies": ["Agile Scrum", "Cross-Validation", "Deep Learning OCR"],
                    "status": ExecutedProjectStatusChoices.COMPLETED,
                    "outcome_summary": "تم تدريب نموذج تصنيف بدقة 96.8% ونشر النظام تجريبياً في إدارة شؤون الطلاب بأداء مستقر.",
                    "recommendations": "يوصى بتوسيع النطاق ليشمل دعم الوثائق المكتوبة بخط اليد التاريخية وتضمين التوقيعات الرقمية.",
                    "final_score": 96.50,
                    "completed_at": timezone.now() - timedelta(days=120),
                }
            )
            exec_proj2, _ = ExecutedProject.objects.update_or_create(
                title="تطبيق المتابعة السريرية للمرضى عن بُعد والتحذير المبكر",
                defaults={
                    "fk_suggested_project": projects["PRJ-2026-002"],
                    "fk_branch": college,
                    "fk_academic_year": ay_2025,
                    "fk_section": sec_se,
                    "fk_supervisor_employee": emp_of("supervisor_salem"),
                    "team_members_snapshot": [
                        {"name": "بلال سعيد المقطري", "role": "مطور إنترنت الأشياء والحساسات", "grade": 93},
                        {"name": "دينا حسام الدين", "role": "مطورة الواجهات والأنظمة السحابية", "grade": 91},
                    ],
                    "methodologies": ["Test-Driven Development", "Microservices Architecture"],
                    "status": ExecutedProjectStatusChoices.COMPLETED,
                    "outcome_summary": "تم بناء جهاز مراقبة نبض وأكسجين مع تطبيق لحظي يرسل إشعارات للطوارئ في أقل من 3 ثوانٍ.",
                    "recommendations": "ربط المنظومة مع منصة الملف الطبي الموحد للمستشفيات الجامعية.",
                    "final_score": 92.00,
                    "completed_at": timezone.now() - timedelta(days=90),
                }
            )
            stats['ExecutedProject'] = ExecutedProject.objects.count()
            self.stdout.write(self.style.SUCCESS("✓ المشاريع المقترحة، نطاق الإتاحة، والمنفذة مكتملة"))

            # ─────────────────────────────────────────────────────────────
            # 4. الفرق والعضويات والطلبات (Teams & Memberships)
            # ─────────────────────────────────────────────────────────────
            team1, _ = ProjectTeam.objects.update_or_create(
                fk_project=projects["PRJ-2026-001"],
                fk_branch=college,
                defaults={
                    "fk_academic_year": ay_2026,
                    "fk_section": sec_cs,
                    "min_size_at_creation": 2,
                    "capacity_snapshot": 5,
                    "status": TeamStatusChoices.IN_PROGRESS,
                    "fk_supervisor_employee": emp_of("supervisor"),
                    "fk_approved_by": users["chair"],
                    "approved_at": timezone.now() - timedelta(days=5),
                    "decision_reason": "فريق مكتمل ومؤهل أكاديمياً وتم اعتماد مقترحه نهائياً لبدء التنفيذ.",
                }
            )
            tm1_lead, _ = TeamMember.objects.update_or_create(
                fk_team=team1, fk_student=stu_of("student_lead"),
                defaults={"fk_student_batch": sb_of("student_lead"), "status": MemberStatusChoices.ACTIVE, "is_representative": True, "joined_at": timezone.now() - timedelta(days=35)}
            )
            tm1_m1, _ = TeamMember.objects.update_or_create(
                fk_team=team1, fk_student=stu_of("student_omar"),
                defaults={"fk_student_batch": sb_of("student_omar"), "status": MemberStatusChoices.ACTIVE, "is_representative": False, "joined_at": timezone.now() - timedelta(days=33)}
            )
            tm1_m2, _ = TeamMember.objects.update_or_create(
                fk_team=team1, fk_student=stu_of("student_sara"),
                defaults={"fk_student_batch": sb_of("student_sara"), "status": MemberStatusChoices.ACTIVE, "is_representative": False, "joined_at": timezone.now() - timedelta(days=32)}
            )

            team2, _ = ProjectTeam.objects.update_or_create(
                fk_project=projects["PRJ-2026-003"],
                fk_branch=college,
                defaults={
                    "fk_academic_year": ay_2026,
                    "fk_section": sec_cs,
                    "min_size_at_creation": 3,
                    "capacity_snapshot": 4,
                    "status": TeamStatusChoices.PENDING_APPROVAL,
                    "fk_supervisor_employee": None,
                    "decision_reason": "تم استكمال الحد الأدنى (3 طلاب) وبانتظار اعتماد رئيس القسم وتعيين المشرف رسمياً.",
                }
            )
            tm2_m1, _ = TeamMember.objects.update_or_create(
                fk_team=team2, fk_student=stu_of("student_tariq"),
                defaults={"fk_student_batch": sb_of("student_tariq"), "status": MemberStatusChoices.ACTIVE, "is_representative": True, "joined_at": timezone.now() - timedelta(days=10)}
            )
            TeamMember.objects.update_or_create(
                fk_team=team2, fk_student=stu_of("student_noor"),
                defaults={"fk_student_batch": sb_of("student_noor"), "status": MemberStatusChoices.ACTIVE, "is_representative": False, "joined_at": timezone.now() - timedelta(days=9)}
            )
            TeamMember.objects.update_or_create(
                fk_team=team2, fk_student=stu_of("student_faisal"),
                defaults={"fk_student_batch": sb_of("student_faisal"), "status": MemberStatusChoices.ACTIVE, "is_representative": False, "joined_at": timezone.now() - timedelta(days=8)}
            )

            team3, _ = ProjectTeam.objects.update_or_create(
                fk_project=projects["PRJ-2026-002"],
                fk_branch=college,
                defaults={
                    "fk_academic_year": ay_2026,
                    "fk_section": sec_cs,
                    "min_size_at_creation": 2,
                    "capacity_snapshot": 4,
                    "status": TeamStatusChoices.FORMING,
                    "decision_reason": "الفريق قيد تشكيل الأعضاء وجمع الطلاب من التخصص المطلوب.",
                }
            )
            tm3_m1, _ = TeamMember.objects.update_or_create(
                fk_team=team3, fk_student=stu_of("student_hind"),
                defaults={"fk_student_batch": sb_of("student_hind"), "status": MemberStatusChoices.ACTIVE, "is_representative": True, "joined_at": timezone.now() - timedelta(days=5)}
            )

            stats['ProjectTeam'] = ProjectTeam.objects.count()
            stats['TeamMember'] = TeamMember.objects.count()

            # سجل قرارات الفرق
            TeamDecisionLog.objects.get_or_create(
                fk_team=team1,
                decision=DecisionChoices.APPROVED,
                defaults={
                    "reason": "اعتماد تشكيل الفريق وتكليف د. خالد منصور بالإشراف الأكاديمي.",
                    "fk_actor": users["chair"],
                    "fk_supervisor_employee": emp_of("supervisor"),
                    "is_override": False,
                }
            )
            TeamDecisionLog.objects.get_or_create(
                fk_team=team2,
                decision=DecisionChoices.CHANGES_REQUESTED,
                defaults={
                    "reason": "طلب إضافة عضو ثالث قبل الموافقة النهائية لاستيفاء الحد الأدنى للائحة الكلية.",
                    "fk_actor": users["coordinator"],
                    "is_override": False,
                }
            )
            stats['TeamDecisionLog'] = TeamDecisionLog.objects.count()

            # طلبات الانضمام (Join Requests)
            TeamJoinRequest.objects.update_or_create(
                fk_team=team2,
                fk_student=stu_of("student_yasser"),
                defaults={
                    "fk_student_batch": sb_of("student_yasser"),
                    "reason": "رغبة في الانضمام لفريق البلوكشين لامتلاك خبرة في أمن المعلومات وتطوير الويب.",
                    "status": JoinRequestStatusChoices.PENDING,
                    "submitted_at": timezone.now() - timedelta(days=2),
                    "decision_reason": "",
                }
            )
            TeamJoinRequest.objects.update_or_create(
                fk_team=team1,
                fk_student=stu_of("student_yasser"),
                defaults={
                    "fk_student_batch": sb_of("student_yasser"),
                    "reason": "طلب انضمام سابق لفريق التشخيص الطبي.",
                    "status": JoinRequestStatusChoices.REJECTED,
                    "submitted_at": timezone.now() - timedelta(days=15),
                    "fk_reviewed_by": users["chair"],
                    "reviewed_at": timezone.now() - timedelta(days=14),
                    "decision_reason": "الفريق استوفى توزيع المهام المطلوبة.",
                }
            )
            stats['TeamJoinRequest'] = TeamJoinRequest.objects.count()

            # طلبات الانسحاب (Withdrawal Requests) — على الفريق الأول المعتمد
            TeamWithdrawalRequest.objects.update_or_create(
                fk_team=team1,
                fk_member=tm1_m2,
                defaults={
                    "reason": "ظروف صحية خاصة والانتقال للدراسة الجزئية لهذا الفصل.",
                    "status": WithdrawalRequestStatusChoices.PENDING,
                }
            )
            stats['TeamWithdrawalRequest'] = TeamWithdrawalRequest.objects.count()
            self.stdout.write(self.style.SUCCESS("✓ الفرق والأعضاء وطلبات الانضمام والانسحاب مكتملة"))

            # ─────────────────────────────────────────────────────────────
            # 5. الاقتراحات والبروبوزل ودورة الاعتمادات (Proposals)
            # ─────────────────────────────────────────────────────────────
            StudentSuggestion.objects.update_or_create(
                title="منصة التنبؤ بانتشار الأوبئة الموسمية عبر تحليل بيانات التواصل الاجتماعي",
                defaults={
                    "fk_student": stu_of("student_lead"),
                    "fk_student_batch": sb_of("student_lead"),
                    "fk_specialization": spec_cs,
                    "fk_output_type": ots["AI"],
                    "fk_track": tracks["مسار الذكاء الاصطناعي ومعالجة البيانات"],
                    "description": "استخدام خوارزميات معالجة اللغة الطبيعية واستخراج مؤشرات تفشي الإنفلونزا والأمراض الموسمية جغرافياً.",
                    "problem": "تأخر الرصد الوبائي التقليدي وعدم توفر بيانات لحظية لدعم قرارات المراكز الصحية.",
                    "proposed_solution": "محرك استطلاع ذكي يحلل التغريدات والمنشورات الجغرافية لتحديد بؤر الانتشار.",
                    "suggested_tech": ["Python", "Transformers", "FastAPI", "GeoPandas"],
                    "status": SuggestionStatusChoices.CONVERTED,
                    "fk_approved_project": projects["PRJ-2026-001"],
                    "fk_reviewer": users["chair"],
                    "admin_feedback": "فكرة ممتازة وتم اعتمادها وتضمينها ضمن بنك المشاريع المقترحة برقم PRJ-2026-001.",
                    "reviewed_at": timezone.now() - timedelta(days=40),
                }
            )
            StudentSuggestion.objects.update_or_create(
                title="نظام تحكيم المناظرات الطلابية الأكاديمية بالذكاء الاصطناعي",
                defaults={
                    "fk_student": stu_of("student_tariq"),
                    "fk_student_batch": sb_of("student_tariq"),
                    "fk_specialization": spec_cs,
                    "fk_output_type": ots["AI"],
                    "fk_track": tracks["مسار الذكاء الاصطناعي ومعالجة البيانات"],
                    "description": "تحليل الحجج المنطقية وقياس فترات التحدث وكشف المغالطات الصورية في المناظرات.",
                    "problem": "صعوبة قياس ومقارنة الحجج المنطقية بموضوعية أثناء المناظرات والمسابقات الطلابية.",
                    "proposed_solution": "نموذج NLP يستمع للمتحدث ويحلل بنية الحجة وتماسكها.",
                    "suggested_tech": ["Whisper AI", "LLM APIs", "Python"],
                    "status": SuggestionStatusChoices.UNDER_REVIEW,
                    "fk_reviewer": users["supervisor"],
                    "admin_feedback": "الفكرة واعدة جداً، جاري دراسة مدى توفر بيانات تدريب للمناظرات باللغة العربية.",
                    "reviewed_at": timezone.now() - timedelta(days=6),
                }
            )
            StudentSuggestion.objects.update_or_create(
                title="تطبيق التوجيه الصوتي الداخلي للمكفوفين داخل مرافق الحرم الجامعي",
                defaults={
                    "fk_student": stu_of("student_sara"),
                    "fk_student_batch": sb_of("student_sara"),
                    "fk_specialization": spec_se,
                    "fk_output_type": ots["SW"],
                    "fk_track": tracks["مسار هندسة البرمجيات والأنظمة الموزعة"],
                    "description": "تطبيق يعتمد على تقنية تقريب المواقع بالبلوتوث (BLE Beacons) وإرشاد الطلاب ذوي الإعاقة البصرية صوتياً داخل القاعات والمختبرات.",
                    "problem": "صعوبة تنقل الطلاب المكفوفين في المباني المتعددة الطوابق دون مرافق بشري.",
                    "proposed_solution": "تطبيق هاتف مع إرشادات صوتية ثلاثية الأبعاد.",
                    "suggested_tech": ["Flutter", "BLE Beacons", "Node.js"],
                    "status": SuggestionStatusChoices.PENDING,
                }
            )
            stats['StudentSuggestion'] = StudentSuggestion.objects.count()

            # البروبوزل للفريق 1 (معتمد نهائياً)
            prop1, _ = StudentProposal.objects.update_or_create(
                fk_team=team1,
                defaults={
                    "title": "مقترح مشروع: نظام التشخيص الصدري الذكي PulseChest AI",
                    "status": ProposalStatusChoices.FINAL_APPROVED,
                    "current_version": 2,
                }
            )
            team1_snap = ProposalService.build_team_snapshot(team1)
            pv1, _ = ProposalVersion.objects.update_or_create(
                fk_proposal=prop1,
                version_number=1,
                defaults={
                    "fk_submitted_by": stu_of("student_lead"),
                    "problem_statement": "صعوبة وسرعة تشخيص التهابات الصدر والأورام من صور الأشعة وتراكم الطوابير.",
                    "proposed_solution": "بناء شبكة عصبية التوائية لتصنيف الصور إلى 4 فئات مرضية.",
                    "methodology": "منهجية Scrum سريعة وتدريب على مجموعة بيانات ChestX-ray14.",
                    "technologies": ["PyTorch", "FastAPI", "Vue.js"],
                    "work_plan": "المرحلة الأولى: جمع البيانات، المرحلة الثانية: التدريب.",
                    "team_snapshot": team1_snap,
                }
            )
            if not pv1.file:
                pv1.file.save("demo_team1_v1.pdf", _make_demo_pdf("demo_team1_v1.pdf", "PulseChest AI v1"), save=True)
            pv2, _ = ProposalVersion.objects.update_or_create(
                fk_proposal=prop1,
                version_number=2,
                defaults={
                    "fk_submitted_by": stu_of("student_lead"),
                    "problem_statement": "الحاجة الماسة لتسريع تشخيص صور الأشعة الصدرية مع توفير شروحات قابلة للتفسير (Explainable AI - Grad-CAM) لدعم قرارات الأطباء بأمان.",
                    "proposed_solution": "نموذج رؤية حاسوبية عالي الدقة مبني على Vision Transformers مع خريطة حرارية لتوضيح موضع الإصابة وبوابة ويب للأطباء.",
                    "methodology": "منهجية Agile Scrum على 4 مراحل محكمة تشمل التحقق الأخلاقي واختبارات الأمان وحماية بيانات المرضى وفق معايير HIPAA.",
                    "technologies": ["PyTorch", "Vision Transformers", "FastAPI", "Vue.js 3", "PostgreSQL", "Docker"],
                    "work_plan": "الجدول الزمني المفصل: شهران لإعداد وتصفية البيانات الطبية، شهران لتدريب النماذج وتقييمها، شهران لتطوير الواجهات والـ APIs، وشهران للاختبارات والمناقشة.",
                    "team_snapshot": team1_snap,
                }
            )
            if not pv2.file:
                pv2.file.save("demo_team1_v2.pdf", _make_demo_pdf("demo_team1_v2.pdf", "PulseChest AI v2"), save=True)

            crit_set1, _ = CriteriaSet.objects.get_or_create(
                name_ar="المعايير الموحدة لتقييم مقترحات مشاريع التخرج - البرمجيات والذكاء الاصطناعي",
                defaults={"fk_output_type": ots["SW"], "version": 1, "is_published": True}
            )
            ProposalReview.objects.get_or_create(
                fk_version=pv1,
                fk_reviewer_employee=emp_of("supervisor"),
                defaults={
                    "fk_criteria_set": crit_set1,
                    "decision": DecisionChoices.CHANGES_REQUESTED,
                    "score": 68.00,
                    "criterion_scores": {"أصالة الفكرة": 18, "المنهجية": 15, "الجدوى": 17, "خطة العمل": 18},
                    "review_notes": "المقترح ممتاز من حيث الفكرة، ولكن يحتاج تفصيل أكثر في كيفية معالجة خصوصية البيانات الطبية وإضافة تقنية الذكاء الاصطناعي القابل للتفسير Grad-CAM.",
                }
            )
            ProposalReview.objects.get_or_create(
                fk_version=pv2,
                fk_reviewer_employee=emp_of("supervisor"),
                defaults={
                    "fk_criteria_set": crit_set1,
                    "decision": DecisionChoices.APPROVED,
                    "score": 94.00,
                    "criterion_scores": {"أصالة الفكرة": 24, "المنهجية": 24, "الجدوى": 23, "خطة العمل": 23},
                    "review_notes": "تمت معالجة جميع الملاحظات بصورة ممتازة. خطة المشروع مكتملة فنياً وأوصي بالاعتماد النهائي.",
                }
            )

            ProposalChairDecision.objects.get_or_create(
                fk_proposal=prop1,
                fk_version=pv2,
                defaults={
                    "fk_actor": users["chair"],
                    "decision": DecisionChoices.APPROVED,
                    "reason": "موافقة نهائية على خطة المشروع بعد استيفاء توصيات المشرف الأكاديمي وجاهزية الفريق.",
                }
            )

            prop2, _ = StudentProposal.objects.update_or_create(
                fk_team=team2,
                defaults={
                    "title": "خطة مشروع: منصة التحقق من الشهادات والوثائق الأكاديمية عبر البلوكشين",
                    "status": ProposalStatusChoices.WAITING_TEAM_APPROVAL,
                    "current_version": 1,
                }
            )
            pv2_t2, _ = ProposalVersion.objects.update_or_create(
                fk_proposal=prop2,
                version_number=1,
                defaults={
                    "fk_submitted_by": stu_of("student_tariq"),
                    "problem_statement": "تزوير الوثائق وصعوبة التحقق الرقمي بين المؤسسات وسفارات الابتعاث.",
                    "proposed_solution": "توقيع هاش الشهادة على شبكة بلوكشين خاصة مع واجهة ويب للمطابقة اللحظية.",
                    "methodology": "تصميم معماري وتجربة العقود الذكية على شبكة محلية.",
                    "technologies": ["Solidity", "Django", "Vue.js", "PostgreSQL"],
                    "work_plan": "3 أشهر للعقود الذكية و3 أشهر للنظام والربط.",
                    "team_snapshot": ProposalService.build_team_snapshot(team2),
                }
            )
            if not pv2_t2.file:
                pv2_t2.file.save("demo_team2_v1.pdf", _make_demo_pdf("demo_team2_v1.pdf", "Blockchain Certs v1"), save=True)

            stats['StudentProposal'] = StudentProposal.objects.count()
            stats['ProposalVersion'] = ProposalVersion.objects.count()
            stats['ProposalReview'] = ProposalReview.objects.count()
            stats['ProposalChairDecision'] = ProposalChairDecision.objects.count()
            self.stdout.write(self.style.SUCCESS("✓ خطط المشاريع وإصداراتها ودورة المراجعات والاعتمادات مكتملة"))

            # ─────────────────────────────────────────────────────────────
            # 6. الدليل الأكاديمي والتقييم (Academic Guide & Evaluation)
            # ─────────────────────────────────────────────────────────────
            journey_steps_data = [
                (1, "استكشاف الأفكار وتشكيل الفريق", "2 - 3 أسابيع", "mdi-account-multiple-plus", "اختيار فكرة المشروع المقترح من بنك المشاريع وتكوين الفريق وفق ضوابط التخصص والسعة.", "يقوم ممثل الفريق باستعراض المشاريع المتاحة في بنك الأفكار والتواصل مع زملائه للتنسيق وتقديم طلب تشكيل الفريق.", ["تأكد من تنوع مهارات أعضاء الفريق", "التزم بالسعة المحددة لكل مشروع"], ["فريق النخبة المكون من 3 طلاب تخصصات متكاملة"], True),
                (2, "صياغة خطة المشروع", "3 - 4 أسابيع", "mdi-file-document-edit-outline", "كتابة وثيقة خطة المشروع الأولية متضمنة بيان المشكلة، الحل المقترح، والمنهجية والجدول الزمني.", "تعبئة نموذج خطة المشروع المعتمد ورفعه عبر النظام لمراجعة المشرف الأكاديمي وتصحيح الملاحظات قبل اعتماد رئيس القسم.", ["ركز على وضوح المشكلة وواقعيتها", "حدد التقنيات المبررة فنياً"], ["نموذج خطة مشروع نظام التشخيص الطبي"], True),
                (3, "التحليل وتحديد المتطلبات", "4 - 5 أسابيع", "mdi-chart-tree", "هندسة المتطلبات الوظيفية وغير الوظيفية ورسم مخططات الاستخدام والنشاط.", "استخراج متطلبات النظام، إعداد حالات الاستخدام Use Cases، ومواصفات أمان وخصوصية البيانات.", ["استخدم معايير UML المعتمدة", "حدد قيود الأداء بدقة"], ["مخطط تدفق البيانات للمنصة السحابية"], True),
                (4, "التصميم المعماري وقواعد البيانات", "4 - 6 أسابيع", "mdi-database-cog-outline", "تصميم قاعدة البيانات، مخطط الكيانات والعلاقات ERD، وهندسة واجهات المستخدم UI/UX.", "بناء معمارية البرمجيات، تصميم جداول قاعدة البيانات مع مراعاة Normalization وتطوير النماذج الأولية للواجهات Wireframes.", ["صمم واجهات مريحة للمستخدم", "اهتم بأمان قواعد البيانات وفهارس البحث"], ["مخطط العلاقات لقاعدة بيانات المستشفى"], True),
                (5, "التطوير البرمجي واختبارات الجودة", "8 - 10 أسابيع", "mdi-code-tags-check", "كتابة الأكواد البرمجية، بناء الـ APIs، إجراء الاختبارات الوحدوية وتكامل النظام.", "تنفيذ المهام عبر Sprint متتالية، استخدام أنظمة التحكم بالإصدارات Git، وإجراء اختبارات الوحدة واختبارات التكامل وتأمين النظام.", ["طبق مبادئ Clean Code", "أجرِ اختبارات أمان واختراق استباقية"], ["اختبارات جودة APIs لمنصة التحقق"], True),
                (6, "التوثيق والمناقشة النهائية", "2 - 3 أسابيع", "mdi-school-outline", "كتابة التقرير النهائي، إعداد العرض التقديمي والمناقشة أمام لجنة التحكيم الأكاديمية.", "إعداد التقرير المرجعي وفق دليل الكلية، تجهيز العرض العملي للنظام Live Demo، والمناقشة واستلام التقييم النهائي.", ["تدرب جيداً على إدارة وقت العرض", "سلط الضوء على الأثر التطبيقي للحل"], ["العرض التقديمي النهائي للجنة المناقشة"], True),
            ]
            for o, t_ar, dur, icon, short_d, det_d, tips, exmp, pub in journey_steps_data:
                JourneyStep.objects.update_or_create(
                    order=o,
                    defaults={
                        "title_ar": t_ar,
                        "title_en": f"Step {o}",
                        "duration": dur,
                        "icon": icon,
                        "short_description": short_d,
                        "detailed_explanation": det_d,
                        "tips": tips,
                        "examples": exmp,
                        "is_published": pub,
                    }
                )
            stats['JourneyStep'] = JourneyStep.objects.count()

            # معايير التقييم بنسبة 100% تماماً
            crit_specs = [
                ("أصالة الفكرة والابتكار التقني", 25.00, 1, "مدى حداثة الفكرة وما تقدمه من حلول جديدة للمشكلة المستهدفة مقارنة بالأنظمة المتاحة."),
                ("وضوح منهجية العمل وخطة التنفيذ", 25.00, 2, "توزيع الأدوار بين الطلاب، مراحل التطوير، والجدول الزمني المنطقي للمشروع."),
                ("الجدوى الفنية وملاءمة التقنيات", 25.00, 3, "اختيار التقنيات الصحيحة والمناسبة لمتطلبات الحل وجودة المعمارية البرمجية."),
                ("الأثر والقابلية للتطبيق في سوق العمل", 25.00, 4, "إمكانية الاستفادة الحقيقية من المخرج من قبل المستفيدين وقابلية التحول لمنتج ريادي."),
            ]
            for cname, w, ord_num, desc in crit_specs:
                SelectionCriterion.objects.update_or_create(
                    fk_set=crit_set1,
                    name_ar=cname,
                    defaults={
                        "weight": w,
                        "order": ord_num,
                        "description": desc,
                        "questions": ["هل المشكلة محددة بوضوح؟", "هل التقنيات مبررة فنياً؟"],
                    }
                )
            stats['CriteriaSet'] = CriteriaSet.objects.count()
            stats['SelectionCriterion'] = SelectionCriterion.objects.count()

            # ─────────────────────────────────────────────────────────────
            # 7. الخرائط الزمنية والخدمات المشتركة (Roadmap & Shared Services)
            # ─────────────────────────────────────────────────────────────
            rtemp, _ = RoadmapTemplate.objects.get_or_create(
                title_ar="الخارطة الإرشادية النموذجية لمشاريع التخرج والبحوث",
                defaults={"fk_output_type": ots["SW"], "is_default": True}
            )

            master_phases_data = [
                ("M1", "المرحلة الأولى: التكوين والإطلاق", "تشكيل الفريق، الاتفاق على الفكرة وتحديد النطاق الأولي", 1),
                ("M2", "المرحلة الثانية: خطة المشروع والتحليل", "كتابة خطة المشروع، موافقة المشرف، واعتماد رئيس القسم", 2),
                ("M3", "المرحلة الثالثة: البناء الهندسي والتطوير", "تصميم قواعد البيانات والواجهات وكتابة الأكواد والـ APIs", 3),
                ("M4", "المرحلة الرابعة: التحقق وضمان الجودة", "الاختبارات الشاملة، تجربة المستخدم، وحل الثغرات البرمجية", 4),
                ("M5", "المرحلة الخامسة: التوثيق والتحكيم الختامي", "تسليم التقرير النهائي والمناقشة العلنية وإصدار الدرجات", 5),
            ]
            master_phases = {}
            for code, title, goal, order in master_phases_data:
                mph, _ = MasterRoadmapPhase.objects.update_or_create(
                    fk_template=rtemp,
                    phase_label=code,
                    defaults={"title_ar": title, "goal": goal, "order": order}
                )
                master_phases[code] = mph
            stats['RoadmapTemplate'] = RoadmapTemplate.objects.count()
            stats['MasterRoadmapPhase'] = MasterRoadmapPhase.objects.count()

            # الخطة السنوية
            y_roadmap, _ = YearlyRoadmap.objects.update_or_create(
                fk_template=rtemp,
                fk_academic_year=ay_2026,
                fk_branch=college,
                defaults={"is_customized": True}
            )

            y_phases = [
                ("Q1", "الفصل الأول: إطلاق البنك وتشكيل الفرق", date(2026, 9, 1), date(2026, 10, 15), 1),
                ("Q2", "الفصل الأول: اعتماد خطة المشروع والتحليل", date(2026, 10, 16), date(2026, 12, 31), 2),
                ("Q3", "الفصل الثاني: التطوير البرمجي واختبارات النماذج", date(2027, 1, 15), date(2027, 4, 30), 3),
                ("Q4", "الفصل الثاني: تسليم المشاريع والمناقشة النهائية", date(2027, 5, 1), date(2027, 6, 20), 4),
            ]
            for label, title, sdate, edate, order in y_phases:
                YearlyRoadmapPhase.objects.update_or_create(
                    fk_yearly_roadmap=y_roadmap,
                    phase_label=label,
                    defaults={
                        "title_ar": title,
                        "start_date": sdate,
                        "end_date": edate,
                        "order": order,
                        "goal": f"إنجاز مستهدفات مرحلة {title}",
                    }
                )
            stats['YearlyRoadmap'] = YearlyRoadmap.objects.count()
            stats['YearlyRoadmapPhase'] = YearlyRoadmapPhase.objects.count()

            # تحديثات تقدم الفرق على مراحل الخارطة السنوية (TeamProgressUpdate)
            first_y_phase = YearlyRoadmapPhase.objects.filter(fk_yearly_roadmap=y_roadmap, order=1).first()
            if first_y_phase:
                TeamProgressUpdate.objects.update_or_create(
                    fk_team=team1,
                    fk_yearly_roadmap_phase=first_y_phase,
                    defaults={
                        "fk_submitted_by_student": stu_of("student_lead"),
                        "progress_percent": 100,
                        "description": "تم استكمال تشكيل الفريق وتوزيع الأدوار واعتماد خطة المشروع النهائية بنجاح.",
                        "deliverables": ["وثيقة خطة المشروع المعتمدة v2", "خطة توزيع المهام"],
                        "status": ProgressUpdateStatusChoices.APPROVED,
                        "supervisor_feedback": "إنجاز ممتاز ومطابق للجدول الزمني المعتمد.",
                        "fk_reviewed_by_employee": emp_of("supervisor"),
                        "reviewed_at": timezone.now() - timedelta(days=10),
                    }
                )
            stats['TeamProgressUpdate'] = TeamProgressUpdate.objects.count()

            # الخدمات المشتركة
            services_data = [
                ("مختبر الحوسبة السحابية ومعالجة الذكاء الاصطناعي (GPU Servers)", "AI Cloud GPU Infrastructure", "سيرفرات حوسبة فائقة السرعة مزودة بكروت GPU لتدريب نماذج الذكاء الاصطناعي للطلاب", "mdi-server-network", False, 1),
                ("مركز الاستشارات الإحصائية والمنهجية الأكاديمية", "Academic Methodology & Statistical Lab", "جلسات استشارية مع باحثين متخصصين لمساعدة الطلاب في تصميم التجارب وتحليل النتائج", "mdi-account-tie-voice", False, 2),
                ("منصة اختبار البرمجيات والتحقق الأمني المؤتمت", "Automated QA & Security Testing Lab", "أدوات فحص الكود الآلي (SAST/DAST) لكشف الثغرات وضمان جودة الكود قبل التسليم النهائي", "mdi-security", True, 3),
                ("حاضنة المشاريع الريادية وبراءات الاختراع", "Incubation & Technology Transfer Office", "مساعدة الفرق المتميزة في تسجيل حقوق الملكية الفكرية وربطهم بالمستثمرين وحاضنات الأعمال", "mdi-lightbulb-on", True, 4),
            ]
            for ar, en, desc, icon, is_fut, order in services_data:
                SharedService.objects.update_or_create(
                    name_ar=ar,
                    defaults={"name_en": en, "description": desc, "icon": icon, "is_future": is_fut, "order": order}
                )
            stats['SharedService'] = SharedService.objects.count()
            self.stdout.write(self.style.SUCCESS("✓ الخرائط الزمنية ومراحلها والخدمات المشتركة مكتملة"))

            # ─────────────────────────────────────────────────────────────
            # 8. المحتوى والأسئلة الشائعة والإعدادات والتدقيق (Content & Settings)
            # ─────────────────────────────────────────────────────────────
            faq_categories_data = [
                ("السياسات العامة وتشكيل الفرق", "General Policies & Teams", 1),
                ("أفكار وخطط المشاريع والاعتماد", "Proposals & Approvals", 2),
                ("الإشراف الأكاديمي والتقييم النهائي", "Supervision & Evaluation", 3),
            ]
            fcats = {}
            for ar, en, ord_num in faq_categories_data:
                fc, _ = FAQCategory.objects.get_or_create(name_ar=ar, defaults={"name_en": en, "order": ord_num})
                fcats[ar] = fc
            stats['FAQCategory'] = FAQCategory.objects.count()

            faqs_data = [
                (fcats["السياسات العامة وتشكيل الفرق"], "ما هي شروط أهلية الطالب للتقديم على مشروع التخرج؟", "يجب أن يكون الطالب مسجلاً بنشاط (مستمر)، وأنجز ما لا يقل عن 80% من ساعات الخطة الدراسية، وألا يكون لديه حظر أكاديمي أو إنذارات تعليق قيد.", 1),
                (fcats["السياسات العامة وتشكيل الفرق"], "هل يجوز للطالب أن يكون عضواً في أكثر من فريق في نفس الوقت؟", "لا، قواعد العمل تمنع منعاً باتاً ازدواجية العضوية النشطة للطالب في أكثر من فريق مشاريع في الفصل الدراسي الواحد.", 2),
                (fcats["السياسات العامة وتشكيل الفرق"], "ما هو الإجراء عند رغبة عضو في الانسحاب من الفريق؟", "يقدم العضو طلب انسحاب رسمي موضحاً الأسباب عبر شاشة طلبات الانسحاب، ويخضع الطلب لموافقة ممثل الفريق واعتماد منسق المشاريع.", 3),
                (fcats["أفكار وخطط المشاريع والاعتماد"], "هل يمكن تقديم فكرة مشروع من خارج بنك المشاريع المقترحة؟", "نعم، تتيح المنظومة شاشة (اقتراح فكرة طالب)، وتتم مراجعتها من قبل القسم الأكاديمي، وفي حال قبولها تُعتمد كمشروع رسمي.", 4),
                (fcats["أفكار وخطط المشاريع والاعتماد"], "ما الذي يحدث عند طلب المشرف تعديلات على خطة المشروع؟", "يقوم الفريق بالاطلاع على ملاحظات المشرف وتعديل الوثيقة وإعادة رفعها كإصدار جديد (Version 2) دون حذف الإصدار السابق لحفظ سجل التطور.", 5),
                (fcats["الإشراف الأكاديمي والتقييم النهائي"], "كيف يتم توزيع درجات التقييم النهائي للمشروع؟", "تتوزع الدرجات وفق معايير التقييم المعتمدة رسمياً: 25% لأصالة الفكرة، 25% للمنهجية، 25% للجدوى التقنية، و25% لقابلية التطبيق والمناقشة.", 6),
            ]
            for cat, q_ar, a_ar, order in faqs_data:
                FAQ.objects.update_or_create(
                    fk_category=cat,
                    question_ar=q_ar,
                    defaults={"answer_ar": a_ar, "is_published": True, "order": order}
                )
            stats['FAQ'] = FAQ.objects.count()

            # صفحات المحتوى (Content Pages)
            ContentPage.objects.update_or_create(
                slug="about-gpms",
                defaults={
                    "title_ar": "عن منظومة إدارة مشاريع التخرج والبحث العلمي (GPMS)",
                    "title_en": "About GPMS Platform",
                    "content_ar": "منظومة وطنية متكاملة صُممت لربط مخرجات التعليم الجامعي ومشاريع التخرج بمتطلبات التنمية واحتياجات سوق العمل.",
                    "is_published": True,
                    "published_at": timezone.now(),
                }
            )
            ContentPage.objects.update_or_create(
                slug="project-guidelines",
                defaults={
                    "title_ar": "الدليل الإجرائي لمعايير وأخلاقيات البحث والمشاريع",
                    "title_en": "Research & Ethics Code",
                    "content_ar": "يحدد هذا الدليل المعايير الأكاديمية والمهنية الصارمة الواجب اتباعها لضمان أصالة الأعمال البحثية ومنع الانتحال العلمي وحماية حقوق الملكية الفكرية.",
                    "is_published": True,
                    "published_at": timezone.now(),
                }
            )
            stats['ContentPage'] = ContentPage.objects.count()

            # الإعلانات (Announcements)
            Announcement.objects.update_or_create(
                title_ar="بدء استقبال مقترحات المشاريع للفصل الدراسي الحالي 2026/2027",
                defaults={
                    "title_en": "Call for Project Proposals 2026/2027",
                    "body_ar": "تعلن عمادة كلية الحاسوب لجميع طلاب المستوى الرابع عن فتح باب تسجيل الفرق ورفع مقترحات المشاريع حتى نهاية الشهر الجاري.",
                    "is_published": True,
                    "published_at": timezone.now() - timedelta(days=5),
                    "expires_at": timezone.now() + timedelta(days=25),
                    "target_branch_id": college.id,
                }
            )
            Announcement.objects.update_or_create(
                title_ar="ورشة عمل تدريبية: صياغة خطة المشروع الأكاديمية وأفضل الممارسات",
                defaults={
                    "title_en": "Workshop: Academic Proposal Writing",
                    "body_ar": "تقيم الكلية ورشة عمل تفاعلية يوم الأربعاء القادم في مدرج الكلية الرئيسي بحضور منسقي الأقسام والمشرفين الأكاديميين.",
                    "is_published": True,
                    "published_at": timezone.now() - timedelta(days=2),
                    "expires_at": timezone.now() + timedelta(days=5),
                    "target_branch_id": college.id,
                }
            )
            stats['Announcement'] = Announcement.objects.count()

            # عناصر المنظومة البيئية (Ecosystem Nodes)
            root_node, _ = EcosystemNode.objects.update_or_create(
                name="الجامعة والمؤسسة الأكاديمية",
                defaults={"node_type": "Institution", "description": "المظلة الأكاديمية الحاضنة للبرامج واللوائح", "icon": "mdi-domain", "color": "#1e3a8a", "order": 1}
            )
            fac_node, _ = EcosystemNode.objects.update_or_create(
                name="الكلية والأقسام العلمية",
                defaults={"node_type": "Faculty", "parent": root_node, "description": "الإشراف الميداني وتعيين المشرفين وإدارة لجان التحكيم", "icon": "mdi-school", "color": "#2563eb", "order": 2}
            )
            lab_node, _ = EcosystemNode.objects.update_or_create(
                name="مختبرات الأبحاث والحاضنات التقنية",
                defaults={"node_type": "Lab", "parent": fac_node, "description": "توفير البنية التحتية للحوسبة السحابية واختبار النماذج", "icon": "mdi-flask", "color": "#7c3aed", "order": 3}
            )
            stats['EcosystemNode'] = EcosystemNode.objects.count()

            # إعدادات النظام (System Settings)
            settings_data = [
                ("CURRENT_ACADEMIC_YEAR", {"year": ay_2026.year_m, "semester": 1, "is_active": True}, "السنة الأكاديمية النشطة حالياً"),
                ("CURRENT_ACADEMIC_YEAR_ID", ay_2026.id, "معرف السنة الأكاديمية الحالية من UMS"),
                ("PROPOSAL_MAX_FILE_SIZE_MB", 10, "الحد الأقصى لحجم ملف خطة المشروع PDF بالميجابايت (BR27)"),
                ("WITHDRAWAL_WINDOW_DAYS", 14, "مهلة تقديم طلبات الانسحاب بالأيام التقويمية بعد اعتماد الفريق (BR21)"),
                ("WITHDRAWAL_LOCK_PHASE_ORDER", 2, "رقم المرحلة في الخطة السنوية التي يقفل عندها الانسحاب (BR22)"),
                ("PROPOSAL_SUBMISSION_OPEN", True, "حالة فتح/إغلاق استقبال خطط المشاريع"),
                ("MAX_TEAM_MEMBERS_LIMIT", 5, "الحد الأقصى المطلق لأعضاء الفريق وفق لائحة الكلية"),
                ("MIN_TEAM_MEMBERS_LIMIT", 2, "الحد الأدنى لإنشاء الفريق"),
                ("ALLOW_CROSS_SPECIALIZATION", True, "السماح بالفرق متعددة التخصصات"),
                ("REQUIRE_SUPERVISOR_APPROVAL", True, "إلزامية اعتماد المشرف قبل اعتماد رئيس القسم"),
                ("EVALUATION_PASSING_SCORE", 60.0, "الدرجة الدنيا للنجاح في تقييم المشروع"),
                ("MAX_TEAMS_PER_SUPERVISOR", 5, "الحد الأقصى للفرق النشطة المسندة للمشرف الأكاديمي الواحد"),
                ("REQUIRE_TEAM_INVITATION", False, "اشتراط دعوة ممثل الفريق للانضمام المباشر أثناء مرحلة التشكيل"),
            ]
            for k, val, dsc in settings_data:
                SystemSetting.objects.update_or_create(
                    key=k,
                    fk_branch=None,
                    defaults={
                        "value": val,
                        "description": dsc,
                        "updated_by_user_id": users["coordinator"].id,
                        "fk_updated_by": users["coordinator"],
                    }
                )
            stats['SystemSetting'] = SystemSetting.objects.count()

            # استفسارات التواصل (Contact Inquiries)
            ContactInquiry.objects.update_or_create(
                email="student.inq@future.edu",
                inquiry_type="استفسار عن تشكيل الفرق",
                defaults={
                    "fk_student": stu_of("student_tariq"),
                    "name": "طارق محمد السقاف",
                    "university": university.name_ar,
                    "track": "مسار الذكاء الاصطناعي",
                    "message": "هل يمكن إضافة طالب من قسم علوم الحاسوب مع طالب من قسم تقنية المعلومات في فريق واحد؟",
                    "status": "replied",
                    "reply": "نعم، النظام يتيح الفرق متعددة التخصصات للمشاريع المشتركة بعد موافقة رئيسي القسمين.",
                    "replied_by_user_id": users["coordinator"].id,
                    "replied_at": timezone.now() - timedelta(days=1),
                }
            )
            ContactInquiry.objects.update_or_create(
                email="guest.researcher@partner.org",
                inquiry_type="اقتراح شراكة صناعية",
                defaults={
                    "name": "م. عبدالسلام الريمي",
                    "university": "مؤسسة الابتكار التقني",
                    "track": "مسار إنترنت الأشياء",
                    "message": "نرغب في طرح تحديات واقعية من سوق العمل كعناوين مشاريع تخرج ورعايتها مادياً وتقنياً.",
                    "status": "pending",
                }
            )
            stats['ContactInquiry'] = ContactInquiry.objects.count()

            # سجلات التدقيق والأمان (Audit Logs)
            audit_events = [
                (users["chair"].id, "APPROVE_TEAM", "ProjectTeam", str(team1.id), {"status": "PENDING"}, {"status": "APPROVED"}, "اعتماد تشكيل الفريق 1"),
                (users["chair"].id, "APPROVE_PROPOSAL", "StudentProposal", str(prop1.id), {"status": "PENDING_HEAD"}, {"status": "FINAL_APPROVED"}, "المصادقة النهائية على خطة مشروع PulseChest AI"),
                (users["supervisor"].id, "REVIEW_PROPOSAL_V1", "ProposalVersion", str(pv1.id), {}, {"score": 68, "decision": "CHANGES_REQUESTED"}, "مراجعة الإصدار 1 وطلب تعديل"),
                (users["supervisor"].id, "REVIEW_PROPOSAL_V2", "ProposalVersion", str(pv2.id), {}, {"score": 94, "decision": "APPROVED"}, "مراجعة الإصدار 2 والموافقة"),
                (users["coordinator"].id, "PUBLISH_PROJECT", "SuggestedProject", str(projects["PRJ-2026-001"].id), {"is_published": False}, {"is_published": True}, "نشر المشروع في بنك المشاريع"),
                (users["coordinator"].id, "UPDATE_SETTINGS", "SystemSetting", "CURRENT_ACADEMIC_YEAR", {}, {"year": ay_2026.year_m}, "تحديث السنة الأكاديمية"),
            ]
            for uid, act, etype, eid, old_v, new_v, rsn in audit_events:
                AuditLog.objects.get_or_create(
                    fk_actor_user_id=uid,
                    action=act,
                    entity_type=etype,
                    entity_id=eid,
                    defaults={
                        "old_values": old_v,
                        "new_values": new_v,
                        "reason": rsn,
                        "ip_address": "127.0.0.1",
                    }
                )
            stats['AuditLog'] = AuditLog.objects.count()

            # ─────────────────────────────────────────────────────────────
            # 13. بيانات Wave 3 (P2): المناقشات، الدرجات، الاجتماعات، الدعوات، الإشعارات
            # ─────────────────────────────────────────────────────────────
            TeamInvitation.objects.update_or_create(
                fk_team=team3,
                fk_invited_student=stu_of("student_yasser"),
                status=InvitationStatusChoices.PENDING,
                defaults={
                    "fk_invited_by": users["student_hind"],
                    "message": "ندعوك للانضمام إلى فريق مشروع المنصة السحابية للاستفادة من خبرتك في تطوير الواجهات.",
                },
            )
            stats['TeamInvitation'] = TeamInvitation.objects.count()

            committee1, _ = DefenseCommittee.objects.update_or_create(
                fk_team=team1,
                is_deleted=False,
                defaults={
                    "fk_branch": college,
                    "name": "لجنة مناقشة مشروع PulseChest AI",
                    "notes": "لجنة مناقشة معتمدة للفصل الدراسي الأول.",
                    "is_confirmed": True,
                    "fk_created_by": users["chair"],
                },
            )
            DefenseCommitteeMember.objects.update_or_create(
                fk_committee=committee1,
                fk_employee=emp_of("chair"),
                is_deleted=False,
                defaults={"role": DefenseRoleChoices.CHAIR, "notes": "رئيس اللجنة"},
            )
            DefenseCommitteeMember.objects.update_or_create(
                fk_committee=committee1,
                fk_employee=emp_of("supervisor_salem"),
                is_deleted=False,
                defaults={"role": DefenseRoleChoices.INTERNAL_EXAMINER, "notes": "ممتحن داخلي متخصص بالذكاء الاصطناعي"},
            )
            DefenseCommitteeMember.objects.update_or_create(
                fk_committee=committee1,
                external_name="أ.د. عبدالكريم المنصور",
                is_deleted=False,
                defaults={
                    "fk_employee": None,
                    "external_affiliation": "جامعة العلوم التطبيقية - كلية الهندسة",
                    "role": DefenseRoleChoices.EXTERNAL_EXAMINER,
                    "notes": "ممتحن خارجي",
                },
            )
            DefenseSession.objects.update_or_create(
                fk_committee=committee1,
                fk_team=team1,
                is_deleted=False,
                defaults={
                    "fk_branch": college,
                    "scheduled_date": date.today() + timedelta(days=14),
                    "start_time": time(10, 0),
                    "end_time": time(11, 30),
                    "location": "قاعة المناقشات الكبرى A-101",
                    "online_link": "https://meet.gpms.edu/defense-team-1",
                    "status": DefenseSessionStatusChoices.SCHEDULED,
                    "minutes": "",
                },
            )
            stats['DefenseCommittee'] = DefenseCommittee.objects.count()
            stats['DefenseCommitteeMember'] = DefenseCommitteeMember.objects.count()
            stats['DefenseSession'] = DefenseSession.objects.count()

            scheme_default, _ = GradeScheme.objects.update_or_create(
                name_ar="المخطط القياسي لتقييم مشاريع التخرج",
                defaults={
                    "name_en": "Standard Graduation Project Grading Scheme",
                    "fk_branch": college,
                    "fk_output_type": ots.get("AI"),
                    "supervisor_weight": Decimal("30.00"),
                    "midterm_weight": Decimal("20.00"),
                    "defense_weight": Decimal("50.00"),
                    "passing_score": Decimal("60.00"),
                    "is_active": True,
                },
            )
            team1_grade, _ = TeamGradeRecord.objects.update_or_create(
                fk_team=team1,
                is_deleted=False,
                defaults={
                    "fk_branch": college,
                    "fk_scheme": scheme_default,
                    "supervisor_score": Decimal("92.00"),
                    "midterm_score": Decimal("88.00"),
                    "defense_score": Decimal("94.00"),
                    "weighted_total": Decimal("92.20"),
                    "status": GradeRatificationStatusChoices.DRAFT,
                    "notes": "تقييم مبدئي ممتاز بانتظار جلسة المناقشة النهائية والاعتماد.",
                },
            )
            for member_obj, adj, note in [
                (tm1_lead, Decimal("2.00"), "تميز في القيادة والعمارة التقنية"),
                (tm1_m1, Decimal("0.00"), "أداء متوازن في تدريب النموذج"),
                (tm1_m2, Decimal("-1.00"), "مشاركة جيدة في التوثيق والاختبار"),
            ]:
                sg, _ = StudentIndividualGrade.objects.update_or_create(
                    fk_team_grade=team1_grade,
                    fk_team_member=member_obj,
                    is_deleted=False,
                    defaults={
                        "fk_student": member_obj.fk_student,
                        "supervisor_score": Decimal("92.00"),
                        "midterm_score": Decimal("88.00"),
                        "defense_score": Decimal("94.00"),
                        "individual_adjustment": adj,
                        "notes": note,
                    },
                )
                GradingService._recalculate_student_grade(sg, team1_grade)
                sg.save()
            stats['GradeScheme'] = GradeScheme.objects.count()
            stats['TeamGradeRecord'] = TeamGradeRecord.objects.count()
            stats['StudentIndividualGrade'] = StudentIndividualGrade.objects.count()

            mtg1, _ = SupervisionMeeting.objects.update_or_create(
                fk_team=team1,
                meeting_number=1,
                is_deleted=False,
                defaults={
                    "fk_branch": college,
                    "fk_supervisor_employee": emp_of("supervisor"),
                    "meeting_date": date.today() - timedelta(days=10),
                    "topic": "مراجعة وثيقة المتطلبات SRS وبنية نموذج الذكاء الاصطناعي",
                    "minutes": "تمت مراجعة معمارية النظام وخط أنابيب تجهيز صور الأشعة وتحديد مؤشرات الدقة المستهدفة.",
                    "action_items": "تجهيز مجموعة البيانات المنقحة ورفع نسخة SRS المعتمدة خلال أسبوع.",
                    "is_at_risk": False,
                    "at_risk_reason": "",
                    "fk_created_by": users["supervisor"],
                },
            )
            for member_obj, att_status, att_note in [
                (tm1_lead, AttendanceStatusChoices.PRESENT, "عرض معمارية النظام"),
                (tm1_m1, AttendanceStatusChoices.PRESENT, "مناقشة نموذج التعلم العميق"),
                (tm1_m2, AttendanceStatusChoices.EXCUSED, "إجازة مرضية بعذر مقبول"),
            ]:
                MeetingAttendance.objects.update_or_create(
                    fk_meeting=mtg1,
                    fk_team_member=member_obj,
                    is_deleted=False,
                    defaults={
                        "fk_student": member_obj.fk_student,
                        "status": att_status,
                        "note": att_note,
                    },
                )
            stats['SupervisionMeeting'] = SupervisionMeeting.objects.count()
            stats['MeetingAttendance'] = MeetingAttendance.objects.count()

            # 13.5 إشعارات داخلية فعلية
            demo_notifs = [
                (
                    users["student_lead"],
                    "تم تشكيل لجنة المناقشة وجدولة الجلسة",
                    "Defense Committee & Session Scheduled",
                    "تم اعتماد لجنة مناقشة مشروع PulseChest AI وجدولة الجلسة في قاعة A-101.",
                    "Defense committee for PulseChest AI was confirmed and scheduled.",
                    NotificationCategoryChoices.DEFENSE,
                    NotificationSeverityChoices.SUCCESS,
                    "gpms-defense",
                    "DefenseCommittee",
                    committee1.id,
                ),
                (
                    users["student_yasser"],
                    "دعوة انضمام جديدة إلى فريق مشروع",
                    "New Team Invitation",
                    "تلقيت دعوة من ممثلة الفريق #3 للانضمام إلى مشروع المنصة السحابية.",
                    "You received an invitation to join Team #3.",
                    NotificationCategoryChoices.TEAM,
                    NotificationSeverityChoices.INFO,
                    "gpms-teams",
                    "TeamInvitation",
                    team3.id,
                ),
                (
                    users["supervisor"],
                    "تذكير بمتابعة تحديثات التقدم والدرجات",
                    "Progress & Grading Reminder",
                    "يرجى مراجعة تحديثات تقدم الفريق #1 واستكمال درجات التقييم النصفي قبل موعد المناقشة.",
                    "Please review Team #1 progress updates and midterm grades.",
                    NotificationCategoryChoices.GRADING,
                    NotificationSeverityChoices.INFO,
                    "gpms-grading",
                    "TeamGradeRecord",
                    team1_grade.id,
                ),
                (
                    users["chair"],
                    "سجلات بانتظار المراجعة والاعتماد",
                    "Pending Department Reviews",
                    "توجد طلبات انضمام وانسحاب وفريق بانتظار الاعتماد في قسم علوم الحاسوب.",
                    "There are pending team approvals and requests in Computer Science.",
                    NotificationCategoryChoices.TEAM,
                    NotificationSeverityChoices.WARNING,
                    "gpms-teams",
                    "ProjectTeam",
                    team2.id,
                ),
            ]
            for rcpt, t_ar, t_en, b_ar, b_en, cat, sev, route, etype, eid in demo_notifs:
                GPMSNotification.objects.get_or_create(
                    fk_recipient=rcpt,
                    title_ar=t_ar,
                    entity_type=etype,
                    entity_id=eid,
                    defaults={
                        "title_en": t_en,
                        "body_ar": b_ar,
                        "body_en": b_en,
                        "category": cat,
                        "severity": sev,
                        "action_route": route,
                        "is_read": False,
                    },
                )
            stats['GPMSNotification'] = GPMSNotification.objects.count()
            self.stdout.write(self.style.SUCCESS("✓ بيانات Wave 3 (المناقشات، الدرجات، الاجتماعات، الدعوات، الإشعارات) مكتملة"))

        # ─────────────────────────────────────────────────────────────
        # التقرير الختامي
        # ─────────────────────────────────────────────────────────────
        self.stdout.write(self.style.NOTICE("═" * 65))
        self.stdout.write(self.style.SUCCESS("🎉 تم إنجاز زراعة البيانات التجريبية الشاملة بنجاح تـام!"))
        self.stdout.write(self.style.NOTICE("═" * 65))
        self.stdout.write(self.style.WARNING("📊 ملخص السجلات لكل موديل:"))
        for mname, count in sorted(stats.items()):
            self.stdout.write(f"  • {mname:<32}: {count:>3} سجل")
        self.stdout.write(self.style.NOTICE("═" * 65))
        self.stdout.write(self.style.SUCCESS("🔑 بيانات حسابات الدخول (كلمة المرور الموحدة: Admin@123456):"))
        self.stdout.write("  • منسق المشاريع (الإدارة):   coordinator      [د. أحمد العماري]")
        self.stdout.write("  • مشرف أكاديمي رئيسي:        supervisor       [د. خالد منصور]")
        self.stdout.write("  • مشرف أكاديمي ثانٍ:         supervisor_salem [د. سالم القاضي]")
        self.stdout.write("  • رئيس قسم علوم الحاسوب:     chair            [د. فاطمة الزهراء]")
        self.stdout.write("  • ممثل وقائد فريق (طالب):    student_lead     [علي صالح]")
        self.stdout.write("  • طالب عضو فريق 1:           student_omar     [عمر سالم]")
        self.stdout.write("  • طالبة عضو فريق 1:          student_sara     [سارة أحمد]")
        self.stdout.write("  • طالب باحث / فريق 2:        student_tariq    [طارق محمد]")
        self.stdout.write("  • طالبة باحثة / فريق 3:      student_hind     [هند مصطفى]")
        self.stdout.write(self.style.NOTICE("═" * 65))
