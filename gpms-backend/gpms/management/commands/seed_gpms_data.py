"""
gpms/management/commands/seed_gpms_data.py
أمر زراعة بيانات تجريبية وافتراضية لنظام GPMS
يشمل:
1. أنواع المستخدمين (UserTypes)
2. المؤسسة / الجامعة / الكلية (Organization)
3. مستخدمين تجريبيين (Coordinator, Supervisor, Chair, Students)
4. التصنيفات (OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag)
5. مشاريع مقترحة غنية في بنك المشاريع (SuggestedProject)
6. معايير التقييم (CriteriaSet & SelectionCriterion)
7. الخارطة الزمنية للمشاريع (RoadmapTemplate & MasterRoadmapPhase)
8. فرق ومقترحات تجريبية (ProjectTeam, TeamMember, StudentProposal, ProposalVersion)
9. إعدادات النظام والأسئلة الشائعة (SystemSetting, FAQCategory, FAQ)
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.contrib.auth.hashers import make_password

from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.screens.models.system import System
from config.levels import CompanyLevel, TypeOfMainSystemChoices

from gpms.models import (
    OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag,
    SuggestedProject, ProjectTag,
    CriteriaSet, SelectionCriterion,
    RoadmapTemplate, MasterRoadmapPhase,
    ProjectTeam, TeamMember, StudentProposal, ProposalVersion,
    FAQCategory, FAQ, SystemSetting
)
from gpms.choices import (
    PublicationStatusChoices, TeamStatusChoices, MemberStatusChoices,
    ProposalStatusChoices
)


class Command(BaseCommand):
    help = 'زراعة بيانات افتراضية وتجريبية كاملة لنظام إدارة مشاريع التخرج (GPMS)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("════════════════════════════════════════════════════════════"))
        self.stdout.write(self.style.NOTICE("🚀 بدء زراعة البيانات الافتراضية والتجريبية لنظام GPMS..."))
        self.stdout.write(self.style.NOTICE("════════════════════════════════════════════════════════════"))

        with transaction.atomic():
            # 1. التأكد من أنواع المستخدمين (بدون المساس بنظام #1 في UMS)
            user_type_model = User._meta.get_field('fk_user_type').related_model
            user_types_data = [
                {"id": 1, "name_ar": "عام", "name_en": "public", "description": "نوع مستخدم عام"},
                {"id": 2, "name_ar": "طالب", "name_en": "student", "description": "نوع مستخدم طالب"},
                {"id": 3, "name_ar": "موظف", "name_en": "employee", "description": "نوع مستخدم موظف"},
                {"id": 4, "name_ar": "ولي امر", "name_en": "guardian", "description": "نوع مستخدم ولي امر"},
                {"id": 5, "name_ar": "مدرس", "name_en": "teacher", "description": "نوع مستخدم مدرس أو عضو هيئة تدريس"},
            ]
            for ut in user_types_data:
                user_type_model.objects.update_or_create(
                    id=ut["id"],
                    defaults={
                        "name_ar": ut["name_ar"],
                        "name_en": ut["name_en"],
                        "description": ut["description"],
                        "is_active": True,
                    }
                )
            ut_student = user_type_model.objects.get(id=2)
            ut_employee = user_type_model.objects.get(id=3)
            ut_teacher = user_type_model.objects.get(id=5)
            self.stdout.write(self.style.SUCCESS("✓ تم التأكد من أنواع المستخدمين (UserTypes)"))

            # 2. إنشاء الجامعة والكلية الافتراضية
            university, _ = Organization.objects.get_or_create(
                name_ar="جامعة المستقبل للتكنولوجيا والعلوم",
                defaults={
                    "name_en": "Future University of Technology and Science",
                    "company_level": CompanyLevel.COMPANY,
                    "type_of_main_system": TypeOfMainSystemChoices.UNIVERSITY,
                    "branch_no": "FUT-01",
                    "description": "جامعة رائدة في مجالات الحاسوب والذكاء الاصطناعي والعلوم التطبيقية.",
                }
            )

            college, _ = Organization.objects.get_or_create(
                name_ar="كلية الحاسوب والذكاء الاصطناعي",
                defaults={
                    "name_en": "Faculty of Computing and Artificial Intelligence",
                    "company_level": CompanyLevel.COLLEGE,
                    "type_of_main_system": TypeOfMainSystemChoices.UNIVERSITY,
                    "fk_parent_organization": university,
                    "branch_no": "FCAI-01",
                    "description": "الكلية الحاضنة لأقسام علوم الحاسوب، الذكاء الاصطناعي، وهندسة البرمجيات.",
                }
            )
            self.stdout.write(self.style.SUCCESS(f"✓ تم إنشاء الجامعة والكلية: {college.name_ar}"))

            # 3. إنشاء المستخدمين التجريبيين
            users_to_create = [
                {
                    "username": "coordinator",
                    "email": "coordinator@gpms.edu",
                    "first_name": "د. أحمد",
                    "last_name": "العماري (منسق المشاريع)",
                    "fk_user_type": ut_employee,
                    "is_staff": True,
                    "is_superuser": True,
                    "is_manager": True,
                },
                {
                    "username": "supervisor",
                    "email": "dr.khalid@gpms.edu",
                    "first_name": "د. خالد",
                    "last_name": "منصور (مشرف أكاديمي)",
                    "fk_user_type": ut_teacher,
                    "is_staff": False,
                    "is_superuser": False,
                    "is_manager": False,
                },
                {
                    "username": "chair",
                    "email": "chair.cs@gpms.edu",
                    "first_name": "د. فاطمة",
                    "last_name": "الزهراء (رئيس القسم)",
                    "fk_user_type": ut_employee,
                    "is_staff": False,
                    "is_superuser": False,
                    "is_manager": False,
                },
                {
                    "username": "student_lead",
                    "email": "ali.lead@gpms.edu",
                    "first_name": "علي",
                    "last_name": "صالح (قائد فريق)",
                    "fk_user_type": ut_student,
                    "is_staff": False,
                    "is_superuser": False,
                    "is_manager": False,
                },
                {
                    "username": "student_omar",
                    "email": "omar.member@gpms.edu",
                    "first_name": "عمر",
                    "last_name": "سالم (عضو فريق)",
                    "fk_user_type": ut_student,
                    "is_staff": False,
                    "is_superuser": False,
                    "is_manager": False,
                },
                {
                    "username": "student_sara",
                    "email": "sara.member@gpms.edu",
                    "first_name": "سارة",
                    "last_name": "أحمد (عضو فريق)",
                    "fk_user_type": ut_student,
                    "is_staff": False,
                    "is_superuser": False,
                    "is_manager": False,
                },
            ]

            created_users = {}
            for u_data in users_to_create:
                user, created = User.objects.get_or_create(
                    username=u_data["username"],
                    defaults={
                        "email": u_data["email"],
                        "first_name": u_data["first_name"],
                        "last_name": u_data["last_name"],
                        "password": make_password("Admin@123456"),
                        "fk_organization": college,
                        "fk_user_type": u_data["fk_user_type"],
                        "is_staff": u_data["is_staff"],
                        "is_superuser": u_data["is_superuser"],
                        "is_manager": u_data["is_manager"],
                        "is_active": True,
                        "is_approved": True,
                    }
                )
                if not created and not user.fk_organization:
                    user.fk_organization = college
                    user.save()
                created_users[u_data["username"]] = user

            self.stdout.write(self.style.SUCCESS("✓ تم إنشاء المستخدمين التجريبيين (منسق، مشرف، رئيس قسم، طلاب)"))

            # 4. التصنيفات (Classifications)
            # 4.1 أنواع المخرجات (OutputType)
            output_types_data = [
                {"name_ar": "مشروع برمجي تطبيقي", "name_en": "Software Application", "code_prefix": "SW", "order": 1},
                {"name_ar": "نظام ذكاء اصطناعي وتعلم عميق", "name_en": "AI & Deep Learning System", "code_prefix": "AI", "order": 2},
                {"name_ar": "نظام مدمج وإنترنت الأشياء (IoT)", "name_en": "Embedded & IoT System", "code_prefix": "IOT", "order": 3},
                {"name_ar": "دراسة بحثية واستشارية", "name_en": "Applied Research & Consulting", "code_prefix": "RES", "order": 4},
            ]
            ot_objects = {}
            for item in output_types_data:
                obj, _ = OutputType.objects.get_or_create(
                    name_ar=item["name_ar"],
                    defaults={
                        "name_en": item["name_en"],
                        "code_prefix": item["code_prefix"],
                        "order": item["order"]
                    }
                )
                ot_objects[item["name_ar"]] = obj

            # 4.2 مسارات المشاريع (ProjectTrack)
            tracks_data = [
                {"name_ar": "مسار الذكاء الاصطناعي ومعالجة البيانات", "name_en": "AI & Data Science Track"},
                {"name_ar": "مسار الأمن السيبراني وحماية الشبكات", "name_en": "Cybersecurity Track"},
                {"name_ar": "مسار الأنظمة السحابية والويب المتقدم", "name_en": "Cloud & Web Applications Track"},
                {"name_ar": "مسار الصحة الرقمية والطب الذكي", "name_en": "Digital Health & Smart Med Track"},
            ]
            track_objects = {}
            for item in tracks_data:
                obj, _ = ProjectTrack.objects.get_or_create(
                    name_ar=item["name_ar"],
                    defaults={"name_en": item["name_en"]}
                )
                track_objects[item["name_ar"]] = obj

            # 4.3 مستويات الصعوبة (DifficultyLevel)
            difficulties_data = [
                {"name_ar": "متوسط", "order": 1},
                {"name_ar": "متقدم", "order": 2},
                {"name_ar": "تحدي عالي / ريادي", "order": 3},
            ]
            diff_objects = {}
            for item in difficulties_data:
                obj, _ = DifficultyLevel.objects.get_or_create(
                    name_ar=item["name_ar"],
                    defaults={"order": item["order"]}
                )
                diff_objects[item["name_ar"]] = obj

            # 4.4 القطاعات المستهدفة (TargetSector)
            sectors_data = [
                {"name_ar": "القطاع الصحي والمستشفيات", "name_en": "Healthcare & Hospitals"},
                {"name_ar": "القطاع التعليمي والجامعات", "name_en": "Education & Universities"},
                {"name_ar": "القطاع المالي والمصرفي", "name_en": "Financial & Banking"},
                {"name_ar": "المدن الذكية والبيئة", "name_en": "Smart Cities & Environment"},
            ]
            sec_objects = {}
            for item in sectors_data:
                obj, _ = TargetSector.objects.get_or_create(
                    name_ar=item["name_ar"],
                    defaults={"name_en": item["name_en"]}
                )
                sec_objects[item["name_ar"]] = obj

            # 4.5 الوسوم (Tags)
            tags_list = [
                "Python", "Django", "Vue.js", "FastAPI", "Machine Learning",
                "Computer Vision", "IoT", "Docker", "PostgreSQL", "NLP"
            ]
            tag_objects = {}
            for tag_name in tags_list:
                obj, _ = Tag.objects.get_or_create(
                    name=tag_name,
                    defaults={"is_active": True}
                )
                tag_objects[tag_name] = obj

            self.stdout.write(self.style.SUCCESS("✓ تم زراعة التصنيفات الأساسية (مخرجات، مسارات، صعوبة، قطاعات، وسوم)"))

            # 5. بنك المشاريع المقترحة (Suggested Projects)
            admin_user = created_users["coordinator"]
            projects_data = [
                {
                    "number": "PRJ-2026-001",
                    "title": "منظومة الكشف والتشخيص المبكر لأمراض الصدر باستخدام الرؤية الحاسوبية",
                    "fk_output_type": ot_objects["نظام ذكاء اصطناعي وتعلم عميق"],
                    "fk_track": track_objects["مسار الصحة الرقمية والطب الذكي"],
                    "fk_difficulty": diff_objects["متقدم"],
                    "fk_sector": sec_objects["القطاع الصحي والمستشفيات"],
                    "description": "منصة برمجية متكاملة تقوم بقراءة وتصنيف صور الأشعة المقطعية والصدرية بالأشعة السينية وتقديم تحليل فوري يساعد الكوادر الطبية في التشخيص المبكر والفرز.",
                    "problem": "الضغط الكبير على أقسام الأشعة ونقص أخصائيي التشخيص في المناطق النائية وصعوبة التشخيص السريع للحالات الطارئة.",
                    "student_benefits": [
                        "التدريب العملي على نماذج التعلم العميق ونماذج Vision Transformers",
                        "التعامل مع الصيغ الطبية العالمية مثل DICOM",
                        "بناء واجهة مستخدم تفاعلية متجاوبة بتقنيات الويب الحديثة"
                    ],
                    "suggested_tech": ["Python", "PyTorch", "FastAPI", "Vue.js", "PostgreSQL"],
                    "min_team_size": 3,
                    "max_team_size": 5,
                    "tags": ["Python", "Machine Learning", "Computer Vision", "Vue.js", "FastAPI"]
                },
                {
                    "number": "PRJ-2026-002",
                    "title": "نظام ذكي لإدارة وترشيد استهلاك الطاقة في المباني الجامعية عبر IoT",
                    "fk_output_type": ot_objects["نظام مدمج وإنترنت الأشياء (IoT)"],
                    "fk_track": track_objects["مسار الذكاء الاصطناعي ومعالجة البيانات"],
                    "fk_difficulty": diff_objects["متوسط"],
                    "fk_sector": sec_objects["المدن الذكية والبيئة"],
                    "description": "شبكة حساسات لاسلكية متطورة لمراقبة استهلاك الطاقة وتوزيع الأحمال الكهربائية آلياً وإرسال تنبيهات استباقية بالهدر والأعطال.",
                    "problem": "ارتفاع فواتير الطاقة داخل الحرم الجامعي وصعوبة مراقبة الاستهلاك في المباني الكبيرة بشكل لحظي.",
                    "student_benefits": [
                        "برمجة المتحكمات الدقيقة وتوصيل الحساسات بالشبكة",
                        "تحليل البيانات اللحظية (Real-time Data Processing)",
                        "بناء لوحات تحكم ومؤشرات أداء للطاقة"
                    ],
                    "suggested_tech": ["IoT", "Python", "MQTT", "Django", "Vue.js"],
                    "min_team_size": 2,
                    "max_team_size": 4,
                    "tags": ["IoT", "Python", "Django", "Vue.js"]
                },
                {
                    "number": "PRJ-2026-003",
                    "title": "منصة التوثيق اللامركزي للشهادات الأكاديمية وحمايتها من التزوير",
                    "fk_output_type": ot_objects["مشروع برمجي تطبيقي"],
                    "fk_track": track_objects["مسار الأمن السيبراني وحماية الشبكات"],
                    "fk_difficulty": diff_objects["متقدم"],
                    "fk_sector": sec_objects["القطاع التعليمي والجامعات"],
                    "description": "نظام يتيح لأرباب العمل والجامعات التحقق اللحظي والفوري من صحة الشهادات الصادرة باستخدام تقنيات العقود الذكية والتوقيع الرقمي المشفر.",
                    "problem": "انتشار تزوير الشهادات والوقت الطويل المستغرق في مصادقة الوثائق وتعميدها بين الجهات الرسمية.",
                    "student_benefits": [
                        "فهم آليات التشفير اللامركزي والعقود الذكية",
                        "تطبيق معايير أمان عالية لتفادي الاختراقات",
                        "تكامل الأنظمة عبر RESTful APIs آمنة"
                    ],
                    "suggested_tech": ["Django", "Vue.js", "PostgreSQL", "Docker"],
                    "min_team_size": 3,
                    "max_team_size": 4,
                    "tags": ["Django", "Vue.js", "PostgreSQL", "Docker"]
                },
                {
                    "number": "PRJ-2026-004",
                    "title": "المساعد الأكاديمي الذكي المخصص لطلاب الجامعات بتقنيات LLM و RAG",
                    "fk_output_type": ot_objects["نظام ذكاء اصطناعي وتعلم عميق"],
                    "fk_track": track_objects["مسار الأنظمة السحابية والويب المتقدم"],
                    "fk_difficulty": diff_objects["تحدي عالي / ريادي"],
                    "fk_sector": sec_objects["القطاع التعليمي والجامعات"],
                    "description": "وكيل ذكي مخصص للإجابة الدقيقة على استفسارات الطلاب والباحثين مستنداً إلى مصادر ولوائح ومقررات الكلية الرسمية.",
                    "problem": "صعوبة العثور على المعلومة الدقيقة في الوثائق واللوائح الجامعية وضغط الاستفسارات المتكررة على المرشدين.",
                    "student_benefits": [
                        "التعامل مع نماذج التوليد المعزز بالاسترجاع (RAG)",
                        "استخدام قواعد البيانات الشعاعية (Vector Databases)",
                        "هندسة الأوامر (Prompt Engineering) المتقدمة"
                    ],
                    "suggested_tech": ["Python", "FastAPI", "NLP", "Vue.js", "Docker"],
                    "min_team_size": 2,
                    "max_team_size": 4,
                    "tags": ["Python", "FastAPI", "NLP", "Docker"]
                }
            ]

            seeded_projects = []
            for p_info in projects_data:
                tags = p_info.pop("tags")
                proj, created = SuggestedProject.objects.get_or_create(
                    number=p_info["number"],
                    defaults={
                        **p_info,
                        "is_published": True,
                        "publication_status": PublicationStatusChoices.PUBLISHED,
                        "fk_created_by": admin_user,
                        "fk_approved_by": admin_user,
                        "fk_created_by_org": college,
                        "approved_at": timezone.now(),
                    }
                )
                if created:
                    for tag_name in tags:
                        if tag_name in tag_objects:
                            ProjectTag.objects.create(fk_project=proj, fk_tag=tag_objects[tag_name])
                seeded_projects.append(proj)

            self.stdout.write(self.style.SUCCESS(f"✓ تم إنشاء {len(seeded_projects)} مشاريع منشورة في بنك المشاريع"))

            # 6. معايير التقييم (Evaluation Criteria)
            crit_set, _ = CriteriaSet.objects.get_or_create(
                name_ar="المعايير الموحدة لتقييم مقترحات مشاريع التخرج 2026",
                defaults={
                    "fk_output_type": ot_objects["مشروع برمجي تطبيقي"],
                    "version": 1,
                    "is_published": True,
                }
            )

            criteria_items = [
                ("أصالة الفكرة والابتكار التقني", 25.00, 1, "مدى حداثة الفكرة وما تقدمه من حلول جديدة للمشكلة المستهدفة."),
                ("وضوح منهجية العمل وخطة التنفيذ", 25.00, 2, "توزيع الأدوار، مراحل التطوير، والجدول الزمني المنطقي للمشروع."),
                ("الجدوى الفنية وملاءمة التقنيات", 25.00, 3, "اختيار التقنيات الصحيحة والمناسبة لمتطلبات الحل وجودة المعمارية."),
                ("الأثر والقابلية للتطبيق في سوق العمل", 25.00, 4, "إمكانية الاستفادة الحقيقية من المخرج من قبل المستفيدين وقابلية التسويق."),
            ]
            for c_title, c_weight, c_order, c_desc in criteria_items:
                SelectionCriterion.objects.get_or_create(
                    fk_set=crit_set,
                    name_ar=c_title,
                    defaults={
                        "weight": c_weight,
                        "order": c_order,
                        "description": c_desc,
                    }
                )
            self.stdout.write(self.style.SUCCESS("✓ تم إنشاء معايير التقييم بنسبة 100% (4 معايير متزنة)"))

            # 7. قالب الخارطة السنوية للمشروع (Roadmap Template & Phases)
            roadmap, _ = RoadmapTemplate.objects.get_or_create(
                title_ar="الخارطة الإرشادية السنوية لمشاريع التخرج",
                defaults={
                    "fk_output_type": ot_objects["مشروع برمجي تطبيقي"],
                    "is_default": True,
                }
            )

            phases_data = [
                ("P1", "تشكيل الفرق واختيار المشروع", "تكوين أعضاء الفريق وتقديم الطلبات وتحديد الفكرة المبدئية", 1),
                ("P2", "تقديم خطة المشروع", "صياغة المنهجية والمشكلة والحل المقترح ومراجعة المشرف", 2),
                ("P3", "التحليل والتصميم المعماري", "هندسة المتطلبات والمخططات وتصميم قاعدة البيانات وواجهات المستخدم", 3),
                ("P4", "التطوير البرمجي والاختبارات", "كتابة الأكواد، ربط الـ APIs، اختبار النظام وضمان الجودة", 4),
                ("P5", "المناقشة والتحكيم النهائي", "توثيق التقرير النهائي وعرض المشروع أمام لجنة التحكيم الأكاديمية", 5),
            ]
            for code, title, goal, order in phases_data:
                MasterRoadmapPhase.objects.get_or_create(
                    fk_template=roadmap,
                    phase_label=code,
                    defaults={
                        "title_ar": title,
                        "goal": goal,
                        "order": order,
                    }
                )
            self.stdout.write(self.style.SUCCESS("✓ تم إنشاء الخارطة الإرشادية بمراحلها الخمس"))

            # 8. فريق تجريبي نشط + مقترح معتمد باستخدام مفاتيح UMS الحقيقية مباشرةً
            from django.core.files.base import ContentFile
            from django.core.management import call_command
            from system_management.models.AcademicYear import AcademicYear
            from system_management.models.Section import Section
            from employee_affairs.models.Employee import Employee
            from student_affairs.models.Student import Student
            from student_affairs.models.StudentBatch import StudentBatch
            from gpms.services import ProposalService

            if not AcademicYear.objects.filter(is_deleted=False).exists() or not Student.objects.filter(is_deleted=False).exists():
                call_command('seed_ums_local_environment')

            current_year = AcademicYear.objects.filter(is_cournt=True, is_deleted=False).first() or AcademicYear.objects.filter(is_deleted=False).order_by('-id').first()
            default_section = Section.objects.filter(is_deleted=False).order_by('id').first()
            sup_emp = Employee.objects.filter(fk_user=created_users["supervisor"], is_deleted=False).first()
            lead_stu = Student.objects.filter(fk_user=created_users["student_lead"], is_deleted=False).first()
            omar_stu = Student.objects.filter(fk_user=created_users["student_omar"], is_deleted=False).first()
            sara_stu = Student.objects.filter(fk_user=created_users["student_sara"], is_deleted=False).first()

            sample_project = seeded_projects[0]
            team, _ = ProjectTeam.objects.get_or_create(
                fk_project=sample_project,
                fk_branch=college,
                defaults={
                    "fk_academic_year": current_year,
                    "fk_section": default_section,
                    "min_size_at_creation": 3,
                    "capacity_snapshot": 5,
                    "status": TeamStatusChoices.APPROVED,
                    "fk_approved_by": created_users["chair"],
                    "fk_supervisor_employee": sup_emp,
                    "approved_at": timezone.now(),
                    "decision_reason": "فريق مكتمل ومستوفٍ للشروط ومؤهل لبدء المشروع.",
                }
            )

            # إضافة أعضاء الفريق بعلاقات ForeignKey مباشرة على student_affairs.Student و StudentBatch
            for stu_obj, is_rep in [(lead_stu, True), (omar_stu, False), (sara_stu, False)]:
                if not stu_obj:
                    continue
                sb_obj = StudentBatch.objects.filter(fk_student=stu_obj, is_current=True, is_deleted=False).first()
                TeamMember.objects.update_or_create(
                    fk_team=team,
                    fk_student=stu_obj,
                    defaults={
                        "fk_student_batch": sb_obj,
                        "status": MemberStatusChoices.ACTIVE,
                        "is_representative": is_rep,
                    }
                )

            # إنشاء خطة مشروع للفريق
            prop, _ = StudentProposal.objects.get_or_create(
                fk_team=team,
                defaults={
                    "title": "خطة مشروع: نظام التشخيص الصدري الذكي PulseChest AI",
                    "status": ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW,
                    "current_version": 1,
                }
            )

            if lead_stu:
                pv, _ = ProposalVersion.objects.get_or_create(
                    fk_proposal=prop,
                    version_number=1,
                    defaults={
                        "fk_submitted_by": lead_stu,
                        "problem_statement": "الحاجة الماسة لتسريع تشخيص صور الأشعة الصدرية وتخفيف العبء عن الأطباء بالمستشفيات العامة.",
                        "proposed_solution": "نموذج رؤية حاسوبية عالي الدقة مبني على الشبكات الالتفافية و Transformers مع واجهة طبيب سهلة.",
                        "methodology": "منهجية Agile Scrum موزعة على أربعة سبرنتات للتدريب والربط.",
                        "technologies": ["PyTorch", "FastAPI", "Vue.js", "PostgreSQL"],
                        "work_plan": "شهرين لإعداد البيانات وتدريب النموذج وشهرين لبناء الواجهة وربط النظام.",
                        "team_snapshot": ProposalService.build_team_snapshot(team),
                    }
                )
                if not pv.file:
                    pdf_bytes = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
                    pv.file.save("seed_proposal_v1.pdf", ContentFile(pdf_bytes), save=True)
            self.stdout.write(self.style.SUCCESS(f"✓ تم إنشاء فريق تجريبي متكامل (#{team.id}) ومقترح مشروع معتمد"))

            # 9. أسئلة شائعة وإعدادات النظام (FAQs & System Settings)
            faq_cat, _ = FAQCategory.objects.get_or_create(
                name_ar="الأسئلة العامة ومواعيد التقديم",
                defaults={"name_en": "General FAQs & Deadlines", "order": 1}
            )

            faqs = [
                (
                    "ما هو الحد الأدنى والأقصى لأعضاء فريق التخرج؟",
                    "الحد الأدنى عادة هو 3 طلاب والحد الأقصى 5 طلاب، وقد تختلف السعة حسب متطلبات كل مشروع محدد في بنك المشاريع."
                ),
                (
                    "هل يمكن لفريق تقديم فكرة من خارج بنك المشاريع المقترحة؟",
                    "نعم، يتيح النظام خيار (اقتراح فكرة طالب) وتخضع الفكرة لمراجعة القسم الأكاديمي والاعتماد قبل بدء العمل عليها."
                ),
                (
                    "متى تُعتبر خطة المشروع معتمدة نهائياً؟",
                    "بعد مراجعة المشرف الأكاديمي أولاً وموافقته، ثم المصادقة النهائية من قبل رئيس القسم المختص."
                )
            ]
            for q, a in faqs:
                FAQ.objects.get_or_create(
                    fk_category=faq_cat,
                    question_ar=q,
                    defaults={"answer_ar": a, "is_published": True, "order": 1}
                )

            # إعدادات النظام
            settings_map = {
                "CURRENT_ACADEMIC_YEAR": {"label": "2025/2026", "semester": 1},
                "PROPOSAL_SUBMISSION_OPEN": True,
                "MAX_TEAM_CAPACITY_DEFAULT": 5,
            }
            for s_key, s_val in settings_map.items():
                SystemSetting.objects.get_or_create(
                    key=s_key,
                    defaults={"value": s_val, "description": f"إعداد نظام {s_key}"}
                )

            self.stdout.write(self.style.SUCCESS("✓ تم زراعة الأسئلة الشائعة وإعدادات النظام"))

        self.stdout.write(self.style.NOTICE("════════════════════════════════════════════════════════════"))
        self.stdout.write(self.style.SUCCESS("🎉 تم إكمال زراعة كافة البيانات التجريبية والافتراضية بنجاح!"))
        self.stdout.write(self.style.NOTICE("════════════════════════════════════════════════════════════"))
        self.stdout.write(self.style.WARNING("🔑 بيانات الحسابات التجريبية (كلمة السر الموحدة: Admin@123456):"))
        self.stdout.write("  • منسق المشاريع (Admin):   coordinator@gpms.edu  [username: coordinator]")
        self.stdout.write("  • المشرف الأكاديمي:         dr.khalid@gpms.edu    [username: supervisor]")
        self.stdout.write("  • رئيس القسم:              chair.cs@gpms.edu     [username: chair]")
        self.stdout.write("  • قائد الفريق (طالب):       ali.lead@gpms.edu     [username: student_lead]")
        self.stdout.write(self.style.NOTICE("════════════════════════════════════════════════════════════"))
