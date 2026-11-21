"""
gpms/choices/choices.py
جميع الـ Choices الخاصة بتطبيق GPMS — ملف موحد حسب SKILS.MD ومواصفات GPMS v9
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


# ═══════════════════════════════════════════════════════════════════════════════
# 🔧 الكلاسات الأساسية — Base Classes
# ═══════════════════════════════════════════════════════════════════════════════

class BaseIntergerChoices(models.IntegerChoices):
    """الكلاس الأساسي لجميع الـ IntegerChoices في GPMS"""
    @classmethod
    def get_value(cls, label):
        for item in cls.choices:
            if item[1] == label:
                return item[0]
        return None


class BaseTextChoices(models.TextChoices):
    """الكلاس الأساسي لجميع الـ TextChoices في GPMS"""
    @classmethod
    def get_value(cls, label):
        for item in cls.choices:
            if item[1] == label:
                return item[0]
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# 🎭 أدوار GPMS المعتمدة — R01 to R08
# ═══════════════════════════════════════════════════════════════════════════════

class GPMSRoleChoices(BaseTextChoices):
    R01_ADMIN            = 'R01', _("المدير العام للنظام")
    R02_MINISTRY         = 'R02', _("مسؤول الوزارة / الإدارة المركزية")
    R03_DATA_ENTRY       = 'R03', _("مدخل البيانات")
    R04_UNIVERSITY_ADMIN = 'R04', _("مسؤول الجامعة")
    R05_DEPT_HEAD        = 'R05', _("رئيس القسم")
    R06_SUPERVISOR       = 'R06', _("المشرف الأكاديمي")
    R07_STUDENT          = 'R07', _("الطالب")
    R08_VISITOR          = 'R08', _("الزائر")


# ═══════════════════════════════════════════════════════════════════════════════
# 👥 حالات الفريق — Team Status
# ═══════════════════════════════════════════════════════════════════════════════

class TeamStatusChoices(BaseIntergerChoices):
    FORMING          = 1, _("قيد التشكيل")
    PENDING_SECTION  = 2, _("بانتظار تحديد القسم")
    PENDING_APPROVAL = 3, _("بانتظار الاعتماد")
    APPROVED         = 4, _("معتمد")
    IN_PROGRESS      = 5, _("قيد التنفيذ")
    COMPLETED        = 6, _("مكتمل")
    ARCHIVED         = 7, _("مؤرشف")
    REJECTED         = 8, _("مرفوض")


# ═══════════════════════════════════════════════════════════════════════════════
# 👤 حالات العضوية — Member Status
# ═══════════════════════════════════════════════════════════════════════════════

class MemberStatusChoices(BaseIntergerChoices):
    ACTIVE    = 1, _("عضو نشط")
    WITHDRAWN = 2, _("منسحب")
    REMOVED   = 3, _("مُزال")
    PENDING   = 4, _("بانتظار القبول")


# ═══════════════════════════════════════════════════════════════════════════════
# 📋 حالات البروبوزل — Proposal Status (07_proposal_state_machine.mmd)
# ═══════════════════════════════════════════════════════════════════════════════

class ProposalStatusChoices(BaseIntergerChoices):
    NOT_SUBMITTED             = 1, _("لم يُقدَّم بعد")
    WAITING_TEAM_APPROVAL     = 2, _("بانتظار اعتماد الفريق")
    PENDING_SUPERVISOR_REVIEW = 3, _("بانتظار مراجعة المشرف")
    CHANGES_REQUESTED         = 4, _("مطلوب تعديلات")
    PENDING_HEAD_DECISION     = 5, _("بانتظار قرار رئيس القسم")
    FINAL_APPROVED            = 6, _("معتمد نهائياً")
    REJECTED                  = 7, _("مرفوض نهائياً")
    BLOCKED_TEAM_REJECTED     = 8, _("موقوف لرفض الفريق")


# ═══════════════════════════════════════════════════════════════════════════════
# 📨 حالات طلب الانضمام — Join Request Status
# ═══════════════════════════════════════════════════════════════════════════════

class JoinRequestStatusChoices(BaseIntergerChoices):
    PENDING   = 1, _("بانتظار المراجعة")
    APPROVED  = 2, _("مقبول")
    REJECTED  = 3, _("مرفوض")
    CANCELLED = 4, _("ملغى")
    EXPIRED   = 5, _("منتهي الصلاحية")


# ═══════════════════════════════════════════════════════════════════════════════
# 🚪 حالات طلب الانسحاب — Withdrawal Request Status
# ═══════════════════════════════════════════════════════════════════════════════

class WithdrawalRequestStatusChoices(BaseIntergerChoices):
    PENDING   = 1, _("بانتظار المراجعة")
    APPROVED  = 2, _("مقبول")
    REJECTED  = 3, _("مرفوض")
    CANCELLED = 4, _("ملغى")


# ═══════════════════════════════════════════════════════════════════════════════
# 📢 حالات النشر — Publication Status (02_project_publication.mmd)
# ═══════════════════════════════════════════════════════════════════════════════

class PublicationStatusChoices(BaseIntergerChoices):
    DRAFT             = 1, _("مسودة")
    PENDING_REVIEW    = 2, _("بانتظار المراجعة المركزية")
    APPROVED          = 3, _("معتمد للنشر")
    PUBLISHED         = 4, _("منشور")
    REJECTED          = 5, _("مرفوض")
    ARCHIVED          = 6, _("مؤرشف")
    CHANGES_REQUESTED = 7, _("مطلوب تعديلات")


# ═══════════════════════════════════════════════════════════════════════════════
# 📝 حالات مراجعة تعديل المشروع المنشور — Project Revision Review Status
# ═══════════════════════════════════════════════════════════════════════════════

class RevisionReviewStatusChoices(BaseIntergerChoices):
    PENDING           = 1, _("بانتظار المراجعة المركزية")
    APPROVED          = 2, _("معتمد ومُفعّل")
    REJECTED          = 3, _("مرفوض")
    CHANGES_REQUESTED = 4, _("مطلوب تعديلات")


# ═══════════════════════════════════════════════════════════════════════════════
# 🏗️ حالات المشروع المنفذ — Executed Project Status
# ═══════════════════════════════════════════════════════════════════════════════

class ExecutedProjectStatusChoices(BaseIntergerChoices):
    ACTIVE    = 1, _("نشط")
    COMPLETED = 2, _("مكتمل")
    SUSPENDED = 3, _("موقوف")
    CANCELLED = 4, _("ملغى")


# ═══════════════════════════════════════════════════════════════════════════════
# ✅ القرارات — Decision Choices
# ═══════════════════════════════════════════════════════════════════════════════

class DecisionChoices(BaseIntergerChoices):
    APPROVED          = 1, _("موافقة")
    REJECTED          = 2, _("رفض")
    CHANGES_REQUESTED = 3, _("طلب تعديل")
    ESCALATED         = 4, _("تصعيد")


# ═══════════════════════════════════════════════════════════════════════════════
# 💡 حالات اقتراح الطالب — Suggestion Status
# ═══════════════════════════════════════════════════════════════════════════════

class SuggestionStatusChoices(BaseIntergerChoices):
    PENDING           = 1, _("بانتظار المراجعة")
    UNDER_REVIEW      = 2, _("قيد الدراسة")
    APPROVED          = 3, _("مقبولة")
    REJECTED          = 4, _("مرفوضة")
    CONVERTED         = 5, _("تحولت إلى مسودة مشروع")
    CHANGES_REQUESTED = 6, _("مطلوب تعديلات")


# ═══════════════════════════════════════════════════════════════════════════════
# 🗺️ حالات خطوات خارطة الطريق وتقدم الفرق — Roadmap & Progress Status
# ═══════════════════════════════════════════════════════════════════════════════

class RoadmapStepStatusChoices(BaseIntergerChoices):
    NOT_STARTED = 1, _("لم يبدأ")
    IN_PROGRESS = 2, _("جارٍ التنفيذ")
    COMPLETED   = 3, _("مكتمل")
    DELAYED     = 4, _("متأخر")
    CANCELLED   = 5, _("ملغى")


class ProgressUpdateStatusChoices(BaseIntergerChoices):
    PENDING_REVIEW    = 1, _("بانتظار مراجعة المشرف")
    APPROVED          = 2, _("معتمد من المشرف")
    CHANGES_REQUESTED = 3, _("مطلوب استكمال/تعديل")
    REJECTED          = 4, _("مرفوض")


# ═══════════════════════════════════════════════════════════════════════════════
# 📊 أنواع المحتوى — Content Types
# ═══════════════════════════════════════════════════════════════════════════════

class ContentTypeChoices(BaseIntergerChoices):
    DOCUMENT     = 1, _("وثيقة")
    VIDEO        = 2, _("فيديو")
    LINK         = 3, _("رابط خارجي")
    IMAGE        = 4, _("صورة")
    CODE         = 5, _("كود مصدري")
    PRESENTATION = 6, _("عرض تقديمي")
    OTHER        = 7, _("أخرى")
