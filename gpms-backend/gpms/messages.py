"""
gpms/messages.py
رسائل GPMS — رسائل الخطأ والنجاح
"""
from django.utils.translation import gettext_lazy as _


class GPMSMessages:
    # ───── الفرق ──────────────────────────────────────────────
    TEAM_CREATED = _('تم إنشاء فريق المشروع بنجاح.')
    TEAM_SUBMITTED_FOR_APPROVAL = _('تم إرسال الفريق للاعتماد بنجاح.')
    TEAM_APPROVED = _('تم اعتماد الفريق وتعيين المشرف.')
    TEAM_REJECTED = _('تم رفض طلب الفريق.')
    TEAM_ALREADY_APPROVED = _('الفريق معتمد مسبقاً.')
    TEAM_NOT_FOUND = _('الفريق غير موجود.')
    CANNOT_SUBMIT_BELOW_MINIMUM = _('لا يمكن الإرسال قبل بلوغ الحد الأدنى لأعضاء الفريق.')
    TEAM_MAXIMUM_REACHED = _('وصل الفريق للحد الأقصى من الأعضاء.')
    TEAM_NOT_IN_FORMING_STATUS = _('لا يمكن إجراء هذه العملية — الفريق ليس في مرحلة التشكيل.')

    # ───── العضوية ───────────────────────────────────────────
    MEMBER_ADDED = _('تمت إضافة العضو بنجاح.')
    MEMBER_REMOVED = _('تمت إزالة العضو من الفريق.')
    MEMBER_WITHDRAWN = _('تمت معالجة طلب الانسحاب بنجاح.')
    STUDENT_ALREADY_MEMBER = _('الطالب عضو نشط في فريق آخر.')
    STUDENT_NOT_ELIGIBLE = _('الطالب لا يستوفي شروط الانضمام لهذا المشروع.')
    MEMBER_NOT_FOUND = _('العضوية غير موجودة.')
    CANNOT_REMOVE_LAST_MEMBER = _('لا يمكن إزالة آخر عضو في الفريق.')

    # ───── طلبات الانضمام ────────────────────────────────────
    JOIN_REQUEST_SUBMITTED = _('تم تقديم طلب الانضمام بنجاح.')
    JOIN_REQUEST_APPROVED = _('تم قبول طلب الانضمام.')
    JOIN_REQUEST_REJECTED = _('تم رفض طلب الانضمام.')
    JOIN_REQUEST_CANCELLED = _('تم إلغاء طلب الانضمام.')
    JOIN_REQUEST_NOT_FOUND = _('طلب الانضمام غير موجود.')
    JOIN_REQUEST_ALREADY_PENDING = _('لديك طلب انضمام لهذا الفريق قيد المراجعة.')

    # ───── البروبوزل ─────────────────────────────────────────
    PROPOSAL_SUBMITTED = _('تم تقديم البروبوزل بنجاح.')
    PROPOSAL_APPROVED = _('تم اعتماد البروبوزل نهائياً.')
    PROPOSAL_REJECTED = _('تم رفض البروبوزل.')
    PROPOSAL_CHANGES_REQUESTED = _('طُلب إجراء تعديلات على البروبوزل.')
    PROPOSAL_NOT_FOUND = _('البروبوزل غير موجود.')
    PROPOSAL_WAITING_TEAM_APPROVAL = _('البروبوزل محفوظ وبانتظار اعتماد الفريق.')
    PROPOSAL_ALREADY_FINAL = _('البروبوزل في حالة نهائية ولا يمكن تعديله.')

    # ───── المشاريع المقترحة ──────────────────────────────────
    PROJECT_CREATED = _('تم إنشاء المشروع المقترح بنجاح.')
    PROJECT_PUBLISHED = _('تم نشر المشروع بنجاح.')
    PROJECT_APPROVED_FOR_PUBLICATION = _('تم اعتماد المشروع للنشر.')
    PROJECT_REJECTED_FROM_PUBLICATION = _('تم رفض المشروع من النشر.')
    PROJECT_NOT_FOUND = _('المشروع غير موجود.')
    PROJECT_ALREADY_PUBLISHED = _('المشروع منشور مسبقاً.')

    # ───── التصنيفات ──────────────────────────────────────────
    CLASSIFICATION_CREATED = _('تم إنشاء التصنيف بنجاح.')
    CLASSIFICATION_UPDATED = _('تم تحديث التصنيف بنجاح.')
    CLASSIFICATION_DELETED = _('تم حذف التصنيف بنجاح.')
    CLASSIFICATION_NOT_FOUND = _('التصنيف غير موجود.')

    # ───── التقييم ───────────────────────────────────────────
    EVALUATION_SUBMITTED = _('تم تقديم التقييم بنجاح.')
    EVALUATION_NOT_FOUND = _('التقييم غير موجود.')
    CRITERIA_SET_NOT_FOUND = _('مجموعة المعايير غير موجودة.')

    # ───── خارطة الطريق ──────────────────────────────────────
    ROADMAP_STEP_CREATED = _('تمت إضافة خطوة خارطة الطريق بنجاح.')
    ROADMAP_STEP_UPDATED = _('تم تحديث خطوة خارطة الطريق.')
    ROADMAP_STEP_NOT_FOUND = _('خطوة خارطة الطريق غير موجودة.')

    # ───── عام ───────────────────────────────────────────────
    OPERATION_SUCCESS = _('تمت العملية بنجاح.')
    OPERATION_FAILED = _('فشلت العملية.')
    PERMISSION_DENIED = _('لا تملك صلاحية تنفيذ هذه العملية.')
    INVALID_DATA = _('البيانات المُدخلة غير صحيحة.')
    FIELD_REQUIRED = _('هذا الحقل مطلوب.')

