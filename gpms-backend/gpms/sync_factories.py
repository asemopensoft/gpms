"""
gpms/sync_factories.py
حزمة تعريفات المزامنة القياسية لنظام GPMS عبر OpenSoftCoreV41.gate_sync.

التصميم المعماري المعتمد للمنصة الوطنية:
- نظام الجامعات (UMS) هو مصدر الحقيقة (Master) ويستضيف كافة جداول GPMS (52 جدولاً)
  وأدوار الإدارة الأكاديمية والوزارية (R01, R02, R03, R04, R05).
- بوابة الطالب والمشرف (Portal) تستضيف شاشات الطالب (R07) والمشرف الأكاديمي (R06)
  وتتزامن مع UMS عبر آلية المزامنة القياسية في النواة (OpenSoftCoreV41.gate_sync)
  باستخدام معرّفات UUID الموحدة (`ex_id`) دون أي تعديل على Core.

تقسيم الجداول (52 جدولاً):
- 28 جدولاً باتجاه واحد (UMS -> Portal, can_pull=False):
  التصنيفات، بنك المشاريع، معايير التقييم، الخطط السنوية، لجان وجلسات المناقشة،
  قرارات رئيس القسم، الأرشيف المنفّذ، الأسئلة الشائعة، الخدمات والنظام البيئي.
- 16 جدولاً ثنائية الاتجاه (Portal <-> UMS, can_pull=True):
  الفرق والأعضاء والدعوات وطلبات الانضمام والانسحاب، مقترحات الطلاب، البروبوزل
  ونسخه ومراجعات المشرف، تحديثات التقدم، اجتماعات الإشراف والحضور، سجلات الدرجات
  (درجة المشرف قبل الاعتماد النهائي)، الإشعارات، واستفسارات التواصل.
- 8 جداول حصرية بنظام الجامعات (UMS-Only — لا تُزامن مع البوابة):
  SystemSetting, AuditLog, UserRoleAssignment, SuggestedProjectRevision,
  ProjectPublicationDecision, TeamDecisionLog, ContentPage, Announcement.

طريقة التفعيل داخل نظام الجامعات (UMS -> sync/factories/default.py):
    from gpms.sync_factories import register_gpms_sync_factories
    register_gpms_sync_factories()
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple, Type

from django.conf import settings
from django.db import connection, models
from rest_framework import serializers

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.gate_sync.lib.factory_types import (
    GenericModelFactory,
    RegisterModelType,
    RelationMapType,
)
from OpenSoftCoreV41.gate_sync.lib.serializers import SyncModelSerializer
from OpenSoftCoreV41.usermanager.models.User import User

from gpms.models import (
    # Classifications (6)
    DifficultyLevel,
    OutputType,
    ProjectTrack,
    ProjectTrackSpecialization,
    Tag,
    TargetSector,
    # Projects (8 — 6 synced, 2 UMS-only)
    ExecutedProject,
    ProjectPublicationDecision,
    ProjectTag,
    SuggestedProject,
    SuggestedProjectLevel,
    SuggestedProjectRevision,
    SuggestedProjectSpecialization,
    SuggestedProjectUniversity,
    # Teams (6 — 5 synced, 1 UMS-only)
    ProjectTeam,
    TeamDecisionLog,
    TeamInvitation,
    TeamJoinRequest,
    TeamMember,
    TeamWithdrawalRequest,
    # Proposals (5 — all synced)
    ProposalChairDecision,
    ProposalReview,
    ProposalVersion,
    StudentProposal,
    StudentSuggestion,
    # Evaluation (3 — all synced)
    CriteriaSet,
    JourneyStep,
    SelectionCriterion,
    # Roadmap (6 — all synced)
    MasterRoadmapPhase,
    RoadmapTemplate,
    SharedService,
    TeamProgressUpdate,
    YearlyRoadmap,
    YearlyRoadmapPhase,
    # Content (8 — 4 synced, 4 UMS-only)
    Announcement,
    AuditLog,
    ContactInquiry,
    ContentPage,
    EcosystemNode,
    FAQ,
    FAQCategory,
    SystemSetting,
    # Roles (1 — UMS-only)
    UserRoleAssignment,
    # Defense (3 — all synced)
    DefenseCommittee,
    DefenseCommitteeMember,
    DefenseSession,
    # Grading (3 — all synced)
    GradeScheme,
    StudentIndividualGrade,
    TeamGradeRecord,
    # Supervision (2 — all synced)
    MeetingAttendance,
    SupervisionMeeting,
    # Notifications (1 — synced)
    GPMSNotification,
)

GPMS_SYNC_GROUP = 'gpms'

# الجداول الحصرية بنظام الجامعات (UMS-Only) ولا تُزامن مع بوابة الطالب والمشرف
UMS_ONLY_MODELS: Tuple[Type[models.Model], ...] = (
    SystemSetting,
    AuditLog,
    UserRoleAssignment,
    SuggestedProjectRevision,
    ProjectPublicationDecision,
    TeamDecisionLog,
    ContentPage,
    Announcement,
)

# خريطة الحقول المرجعية الصحيحة (Soft Integer Refs) نحو جداول UMS / Portal
# تُستخدم أثناء الدمج لترجمة المعرّف المحلي إلى ex_id UUID المشترك بين UMS والبوابة.
EXTERNAL_UMS_REF_MAP: Dict[str, Dict[str, str]] = {
    'fk_student_id': {
        'ums_table': 'student_affairs_student',
        'portal_table': 'students_student',
        'portal_model': 'students.Student',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_student_ex_id',
    },
    'fk_invited_student_id': {
        'ums_table': 'student_affairs_student',
        'portal_table': 'students_student',
        'portal_model': 'students.Student',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_invited_student_ex_id',
    },
    'fk_submitted_by_id': {
        'ums_table': 'student_affairs_student',
        'portal_table': 'students_student',
        'portal_model': 'students.Student',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_submitted_by_ex_id',
    },
    'fk_submitted_by_student_id': {
        'ums_table': 'student_affairs_student',
        'portal_table': 'students_student',
        'portal_model': 'students.Student',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_submitted_by_student_ex_id',
    },
    'fk_student_batch_id': {
        'ums_table': 'student_affairs_studentbatch',
        'portal_table': 'students_studentacademic',
        'portal_model': 'students.StudentAcademic',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_student_batch_ex_id',
    },
    'fk_supervisor_employee_id': {
        'ums_table': 'employee_affairs_employee',
        'portal_table': 'courses_instructor',
        'portal_model': 'courses.Instructor',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_supervisor_employee_ex_id',
    },
    'fk_employee_id': {
        'ums_table': 'employee_affairs_employee',
        'portal_table': 'courses_instructor',
        'portal_model': 'courses.Instructor',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_employee_ex_id',
    },
    'fk_reviewer_employee_id': {
        'ums_table': 'employee_affairs_employee',
        'portal_table': 'courses_instructor',
        'portal_model': 'courses.Instructor',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_reviewer_employee_ex_id',
    },
    'fk_reviewed_by_employee_id': {
        'ums_table': 'employee_affairs_employee',
        'portal_table': 'courses_instructor',
        'portal_model': 'courses.Instructor',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_reviewed_by_employee_ex_id',
    },
    'fk_academic_year_id': {
        'ums_table': 'system_management_academicyear',
        'portal_table': 'students_academicyear',
        'portal_model': 'students.AcademicYear',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_academic_year_ex_id',
    },
    'fk_section_id': {
        'ums_table': 'system_management_section',
        'portal_table': 'coordination_acceptance_section',
        'portal_model': 'coordination_acceptance.Section',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_section_ex_id',
    },
    'fk_specialization_id': {
        'ums_table': 'system_management_specialization',
        'portal_table': 'coordination_acceptance_major',
        'portal_model': 'coordination_acceptance.Major',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_specialization_ex_id',
    },
    'fk_ums_specialization_id': {
        'ums_table': 'system_management_specialization',
        'portal_table': 'coordination_acceptance_major',
        'portal_model': 'coordination_acceptance.Major',
        'uuid_field': 'ex_id',
        'emitted_key': 'fk_ums_specialization_ex_id',
    },
}

# قواعد فضّ التعارض المرجعية للجداول ثنائية الاتجاه (Portal <-> UMS)
CONFLICT_RESOLUTION_POLICY: Dict[str, str] = {
    'ProjectTeam': (
        'Portal owns team creation/edits while status in (FORMING, PENDING_APPROVAL). '
        'UMS is authoritative once status >= APPROVED and exclusively owns '
        'fk_supervisor_employee_id, fk_approved_by, approved_at, decision_reason.'
    ),
    'TeamMember': 'Portal manages membership during FORMING; UMS is authoritative after team approval.',
    'TeamInvitation': 'Portal owns student invitations and responses while team is FORMING.',
    'TeamJoinRequest': 'Portal creates pending join requests; UMS owns review decision/status.',
    'TeamWithdrawalRequest': 'Portal creates pending withdrawal requests; UMS owns review decision/status.',
    'StudentSuggestion': 'Portal creates student ideas; UMS owns status, admin_feedback, fk_approved_project.',
    'StudentProposal': 'Portal updates submission status/current_version; UMS owns CHAIR_APPROVED/CHAIR_REJECTED.',
    'ProposalVersion': 'Append-only immutable versions created in Portal by team representative.',
    'ProposalReview': 'Portal (Supervisor R06) creates/updates reviews prior to chair decision.',
    'TeamProgressUpdate': 'Portal (Student R07 creates; Supervisor R06 reviews/approves).',
    'SupervisionMeeting': 'Portal (Supervisor R06) owns meeting logs and risk alerts.',
    'MeetingAttendance': 'Portal (Supervisor R06) owns student attendance entries.',
    'TeamGradeRecord': (
        'Portal (Supervisor R06) may write supervisor_score while status == DRAFT; '
        'UMS exclusively owns defense_score, status == RATIFIED, fk_ratified_by, ratified_at. '
        'Once RATIFIED, record is read-only on Portal.'
    ),
    'StudentIndividualGrade': (
        'Portal (Supervisor R06) may write supervisor_score/individual_adjustment before ratification; '
        'read-only once parent TeamGradeRecord is RATIFIED in UMS.'
    ),
    'GPMSNotification': 'UMS pushes workflow notifications; Portal syncs back is_read/read_at.',
    'ContactInquiry': 'Portal creates inquiries; UMS owns status, reply, fk_replied_by, replied_at.',
}


def _resolve_external_uuid(table_candidates: Tuple[str, ...], pk_value: Optional[int]) -> Optional[str]:
    """
    يستعلم عن ex_id لسجل مرجعي خارجي (طالب/مشرف/سنة/تخصص/قسم) إن وُجد الجدول في القاعدة الحالية.
    يعيد None بهدوء في بيئة GPMS المستقلة دون أي استثناء.
    """
    if pk_value in (None, ''):
        return None
    try:
        existing_tables = set(connection.introspection.table_names())
    except Exception:
        return None

    for table in table_candidates:
        if table not in existing_tables:
            continue
        try:
            with connection.cursor() as cursor:
                cursor.execute(f'SELECT ex_id FROM {table} WHERE id = %s', [int(pk_value)])
                row = cursor.fetchone()
                if row and row[0]:
                    return str(row[0])
        except Exception:
            continue
    return None


def _resolve_local_id_from_uuid(table_candidates: Tuple[str, ...], uuid_value: Optional[str]) -> Optional[int]:
    """
    يُترجم ex_id UUID الوارد من المزامنة إلى المفتاح المحلي id داخل جداول UMS/Portal.
    """
    if not uuid_value:
        return None
    try:
        existing_tables = set(connection.introspection.table_names())
    except Exception:
        return None

    for table in table_candidates:
        if table not in existing_tables:
            continue
        try:
            with connection.cursor() as cursor:
                cursor.execute(f'SELECT id FROM {table} WHERE ex_id = %s', [str(uuid_value)])
                row = cursor.fetchone()
                if row and row[0] is not None:
                    return int(row[0])
        except Exception:
            continue
    return None


class GPMSSyncBaseSerializer(SyncModelSerializer):
    """
    مُسلسل مزامنة قياسي لموديلات GPMS متوافق مع OpenSoftCoreV41.gate_sync:
    - يُصدر `ex_id` و`source_system` و`is_deleted` في كل سجل.
    - يُصدر مفاتيح `ex_id` لجميع العلاقات الخارجية (ForeignKey/OneToOneField).
    - يُصدر مفاتيح `*_ex_id` الإضافية للروابط الصحيحة نحو UMS/Portal (طالب، مشرف، سنة، قسم، تخصص)،
      ويُترجمها تلقائياً عند الاستقبال (inbound) إلى المعرفات المحلية.
    """

    source_system = serializers.SerializerMethodField()

    def get_source_system(self, instance) -> str:
        return getattr(settings, 'SYNC_SYSTEM_ID', 'ums-001')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['ex_id'] = str(instance.ex_id) if getattr(instance, 'ex_id', None) else None
        data['source_system'] = self.get_source_system(instance)
        data['is_deleted'] = bool(getattr(instance, 'is_deleted', False))

        # استبدال قيم ForeignKey/OneToOneField بمعرف ex_id الموحد للكيان المرتبط
        for field in instance._meta.concrete_fields:
            if isinstance(field, (models.ForeignKey, models.OneToOneField)):
                rel_obj = getattr(instance, field.name, None)
                if rel_obj is not None and getattr(rel_obj, 'ex_id', None):
                    data[field.name] = str(rel_obj.ex_id)
                elif rel_obj is None:
                    data[field.name] = None
            elif field.name in EXTERNAL_UMS_REF_MAP:
                ref_cfg = EXTERNAL_UMS_REF_MAP[field.name]
                raw_id = getattr(instance, field.name, None)
                resolved_uuid = _resolve_external_uuid(
                    (ref_cfg['ums_table'], ref_cfg['portal_table']),
                    raw_id,
                )
                if resolved_uuid:
                    data[ref_cfg['emitted_key']] = resolved_uuid

        return data

    def to_internal_value(self, data):
        mutable = data.copy() if hasattr(data, 'copy') else dict(data)
        model = self.Meta.model
        concrete_names = {f.name for f in model._meta.concrete_fields}

        # ترجمة مفاتيح *_ex_id الخارجية نحو المعرفات المحلية (id) عند الاستقبال
        for field_name, ref_cfg in EXTERNAL_UMS_REF_MAP.items():
            if field_name not in concrete_names:
                continue
            emitted_key = ref_cfg['emitted_key']
            if emitted_key in mutable and mutable[emitted_key]:
                local_id = _resolve_local_id_from_uuid(
                    (ref_cfg['ums_table'], ref_cfg['portal_table']),
                    mutable.pop(emitted_key),
                )
                if local_id is not None:
                    mutable[field_name] = local_id

        return super().to_internal_value(mutable)


_SERIALIZER_CACHE: Dict[Type[models.Model], Type[GPMSSyncBaseSerializer]] = {}


def build_gpms_sync_serializer(model_class: Type[models.Model]) -> Type[GPMSSyncBaseSerializer]:
    """يبني (ويُخزن مؤقتاً) SyncModelSerializer صالحاً لأي موديل من موديلات GPMS."""
    if model_class in _SERIALIZER_CACHE:
        return _SERIALIZER_CACHE[model_class]

    relation_lookup = {}
    for field in model_class._meta.concrete_fields:
        if isinstance(field, (models.ForeignKey, models.OneToOneField)):
            if any(rf.name == 'ex_id' for rf in field.related_model._meta.concrete_fields):
                relation_lookup[field.name] = (field.related_model, 'ex_id', field.name)

    meta_attrs = {
        'model': model_class,
        'fields': '__all__',
        'relation_mappings': relation_lookup,
    }
    meta_cls = type('Meta', (), meta_attrs)
    ser_cls = type(
        f'{model_class.__name__}GPMSSyncSerializer',
        (GPMSSyncBaseSerializer,),
        {'Meta': meta_cls, '__module__': __name__},
    )
    _SERIALIZER_CACHE[model_class] = ser_cls
    return ser_cls


def _build_relation_mappings(model_class: Type[models.Model]) -> Dict[str, RelationMapType]:
    """يستخرج جميع علاقات ForeignKey/OneToOneField نحو موديلات تمتلك ex_id."""
    mappings: Dict[str, RelationMapType] = {}
    for field in model_class._meta.concrete_fields:
        if isinstance(field, (models.ForeignKey, models.OneToOneField)):
            rel_model = field.related_model
            if any(rf.name == 'ex_id' for rf in rel_model._meta.concrete_fields):
                mappings[field.name] = RelationMapType(model=rel_model, field='ex_id')
    return mappings


def _reg(
    *,
    subject: str,
    model_class: Type[models.Model],
    priority: int,
    remote_prefix_url: str,
    label: str,
    can_pull: bool = False,
    branch_field: Optional[str] = None,
    viewset: Optional[str] = None,
    file_fields: Optional[List[str]] = None,
) -> RegisterModelType:
    serializer_cls = build_gpms_sync_serializer(model_class)
    relations = _build_relation_mappings(model_class)
    return RegisterModelType(
        subject=subject,
        model_class=model_class,
        outbound_serializer_class=serializer_cls,
        inbound_serializer_class=serializer_cls if can_pull else None,
        relation_mappings=relations or None,
        group=GPMS_SYNC_GROUP,
        priority=priority,
        file_fields=file_fields,
        track_changes=True,
        remote_prefix_url=remote_prefix_url,
        viewset=viewset,
        create_missing_relations=False,
        branch_field=branch_field,
        can_pull=can_pull,
        label=label,
        remote_id='ex_id',
        listener_tabels={'ex_id': model_class},
    )


def get_gpms_sync_models() -> List[RegisterModelType]:
    """
    يعيد القائمة المرتّبة طوبولوجياً لجميع جداول GPMS الـ 44 المشمولة بالمزامنة
    بين نظام الجامعات (UMS) وبوابة الطالب والمشرف (Portal).
    """
    return [
        # ═══════════════════════════════════════════════════════════════
        # 1. التصنيفات والمرجعيات العامة (UMS -> Portal, can_pull=False)
        # ═══════════════════════════════════════════════════════════════
        _reg(
            subject='GPMSOutputTypeMVS',
            model_class=OutputType,
            priority=10,
            remote_prefix_url='api/gpms/output-type',
            viewset='gpms.apis.classifications.OutputTypeMVS',
            label='GPMS — أنواع المخرجات',
        ),
        _reg(
            subject='GPMSProjectTrackMVS',
            model_class=ProjectTrack,
            priority=20,
            remote_prefix_url='api/gpms/project-track',
            viewset='gpms.apis.classifications.ProjectTrackMVS',
            label='GPMS — المسارات الإرشادية',
        ),
        _reg(
            subject='GPMSProjectTrackSpecializationMVS',
            model_class=ProjectTrackSpecialization,
            priority=30,
            remote_prefix_url='api/gpms/track-specialization',
            viewset='gpms.apis.classifications.ProjectTrackSpecializationMVS',
            label='GPMS — ربط المسارات بالتخصصات',
        ),
        _reg(
            subject='GPMSDifficultyLevelMVS',
            model_class=DifficultyLevel,
            priority=40,
            remote_prefix_url='api/gpms/difficulty-level',
            viewset='gpms.apis.classifications.DifficultyLevelMVS',
            label='GPMS — مستويات الصعوبة',
        ),
        _reg(
            subject='GPMSTargetSectorMVS',
            model_class=TargetSector,
            priority=50,
            remote_prefix_url='api/gpms/target-sector',
            viewset='gpms.apis.classifications.TargetSectorMVS',
            label='GPMS — القطاعات المستهدفة',
        ),
        _reg(
            subject='GPMSTagMVS',
            model_class=Tag,
            priority=60,
            remote_prefix_url='api/gpms/tag',
            viewset='gpms.apis.classifications.TagMVS',
            label='GPMS — الوسوم',
        ),

        # ═══════════════════════════════════════════════════════════════
        # 2. بنك المشاريع المقترحة ونطاق الإتاحة (UMS -> Portal, can_pull=False)
        # ═══════════════════════════════════════════════════════════════
        _reg(
            subject='GPMSSuggestedProjectMVS',
            model_class=SuggestedProject,
            priority=70,
            remote_prefix_url='api/gpms/suggested-project',
            viewset='gpms.apis.projects.SuggestedProjectMVS',
            label='GPMS — المشاريع المقترحة',
        ),
        _reg(
            subject='GPMSSuggestedProjectSpecialization',
            model_class=SuggestedProjectSpecialization,
            priority=80,
            remote_prefix_url='api/gpms/sync/suggested-project-specialization',
            viewset='gpms.apis.projects.SuggestedProjectMVS',
            label='GPMS — تخصصات المشاريع المقترحة',
        ),
        _reg(
            subject='GPMSSuggestedProjectLevel',
            model_class=SuggestedProjectLevel,
            priority=90,
            remote_prefix_url='api/gpms/sync/suggested-project-level',
            viewset='gpms.apis.projects.SuggestedProjectMVS',
            label='GPMS — مستويات المشاريع المقترحة',
        ),
        _reg(
            subject='GPMSSuggestedProjectUniversity',
            model_class=SuggestedProjectUniversity,
            priority=100,
            branch_field='fk_branch',
            remote_prefix_url='api/gpms/sync/suggested-project-university',
            viewset='gpms.apis.projects.SuggestedProjectMVS',
            label='GPMS — جامعات المشاريع المقترحة',
        ),
        _reg(
            subject='GPMSProjectTag',
            model_class=ProjectTag,
            priority=110,
            remote_prefix_url='api/gpms/sync/project-tag',
            viewset='gpms.apis.projects.SuggestedProjectMVS',
            label='GPMS — وسوم المشاريع',
        ),

        # ═══════════════════════════════════════════════════════════════
        # 3. الإرشاد، المعايير، الخطط السنوية، ومخطط الدرجات (UMS -> Portal)
        # ═══════════════════════════════════════════════════════════════
        _reg(
            subject='GPMSJourneyStepMVS',
            model_class=JourneyStep,
            priority=120,
            file_fields=['attachment'],
            remote_prefix_url='api/gpms/journey-step',
            viewset='gpms.apis.evaluation.JourneyStepMVS',
            label='GPMS — خطوات الرحلة الأكاديمية',
        ),
        _reg(
            subject='GPMSCriteriaSetMVS',
            model_class=CriteriaSet,
            priority=130,
            branch_field='fk_branch',
            remote_prefix_url='api/gpms/criteria-set',
            viewset='gpms.apis.evaluation.CriteriaSetMVS',
            label='GPMS — مجموعات معايير التقييم',
        ),
        _reg(
            subject='GPMSSelectionCriterionMVS',
            model_class=SelectionCriterion,
            priority=140,
            branch_field='fk_set__fk_branch',
            remote_prefix_url='api/gpms/selection-criterion',
            viewset='gpms.apis.evaluation.SelectionCriterionMVS',
            label='GPMS — معايير التقييم التفصيلية',
        ),
        _reg(
            subject='GPMSRoadmapTemplateMVS',
            model_class=RoadmapTemplate,
            priority=150,
            remote_prefix_url='api/gpms/roadmap-template',
            viewset='gpms.apis.roadmap.RoadmapTemplateMVS',
            label='GPMS — قوالب الخارطة الزمنية',
        ),
        _reg(
            subject='GPMSMasterRoadmapPhaseMVS',
            model_class=MasterRoadmapPhase,
            priority=160,
            remote_prefix_url='api/gpms/roadmap-phase',
            viewset='gpms.apis.roadmap.MasterRoadmapPhaseMVS',
            label='GPMS — مراحل القالب الرئيسي',
        ),
        _reg(
            subject='GPMSYearlyRoadmapMVS',
            model_class=YearlyRoadmap,
            priority=170,
            branch_field='fk_branch',
            remote_prefix_url='api/gpms/yearly-roadmap',
            viewset='gpms.apis.roadmap.YearlyRoadmapMVS',
            label='GPMS — الخطط السنوية للجامعات',
        ),
        _reg(
            subject='GPMSYearlyRoadmapPhaseMVS',
            model_class=YearlyRoadmapPhase,
            priority=180,
            branch_field='fk_yearly_roadmap__fk_branch',
            remote_prefix_url='api/gpms/yearly-roadmap-phase',
            viewset='gpms.apis.roadmap.YearlyRoadmapPhaseMVS',
            label='GPMS — مراحل الخطة السنوية',
        ),
        _reg(
            subject='GPMSSharedServiceMVS',
            model_class=SharedService,
            priority=190,
            remote_prefix_url='api/gpms/shared-service',
            viewset='gpms.apis.roadmap.SharedServiceMVS',
            label='GPMS — الخدمات المشتركة',
        ),
        _reg(
            subject='GPMSFAQCategoryMVS',
            model_class=FAQCategory,
            priority=200,
            remote_prefix_url='api/gpms/faq-category',
            viewset='gpms.apis.content.FAQCategoryMVS',
            label='GPMS — تصنيفات الأسئلة الشائعة',
        ),
        _reg(
            subject='GPMSFAQMVS',
            model_class=FAQ,
            priority=210,
            remote_prefix_url='api/gpms/faq',
            viewset='gpms.apis.content.FAQMVS',
            label='GPMS — الأسئلة الشائعة',
        ),
        _reg(
            subject='GPMSEcosystemNodeMVS',
            model_class=EcosystemNode,
            priority=220,
            remote_prefix_url='api/gpms/ecosystem-node',
            viewset='gpms.apis.content.EcosystemNodeMVS',
            label='GPMS — عناصر النظام البيئي',
        ),
        _reg(
            subject='GPMSGradeSchemeMVS',
            model_class=GradeScheme,
            priority=230,
            branch_field='fk_branch',
            remote_prefix_url='api/gpms/grade-scheme',
            viewset='gpms.apis.grading.GradeSchemeMVS',
            label='GPMS — مخططات توزيع الدرجات',
        ),

        # ═══════════════════════════════════════════════════════════════
        # 4. عمليات الطالب والمشرف ثنائية الاتجاه (Portal <-> UMS, can_pull=True)
        # ═══════════════════════════════════════════════════════════════
        _reg(
            subject='GPMSProjectTeamMVS',
            model_class=ProjectTeam,
            priority=250,
            branch_field='fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/team',
            viewset='gpms.apis.teams.ProjectTeamMVS',
            label='GPMS — فرق المشاريع',
        ),
        _reg(
            subject='GPMSTeamMemberMVS',
            model_class=TeamMember,
            priority=260,
            branch_field='fk_team__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/team-member',
            viewset='gpms.apis.teams.TeamMemberMVS',
            label='GPMS — أعضاء الفرق',
        ),
        _reg(
            subject='GPMSTeamInvitationMVS',
            model_class=TeamInvitation,
            priority=270,
            branch_field='fk_team__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/team-invitation',
            viewset='gpms.apis.teams.TeamInvitationMVS',
            label='GPMS — دعوات الانضمام للفرق',
        ),
        _reg(
            subject='GPMSTeamJoinRequestMVS',
            model_class=TeamJoinRequest,
            priority=280,
            branch_field='fk_team__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/join-request',
            viewset='gpms.apis.teams.TeamJoinRequestMVS',
            label='GPMS — طلبات الانضمام للفرق',
        ),
        _reg(
            subject='GPMSTeamWithdrawalRequestMVS',
            model_class=TeamWithdrawalRequest,
            priority=290,
            branch_field='fk_team__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/withdrawal-request',
            viewset='gpms.apis.teams.TeamWithdrawalRequestMVS',
            label='GPMS — طلبات الانسحاب من الفرق',
        ),
        _reg(
            subject='GPMSStudentSuggestionMVS',
            model_class=StudentSuggestion,
            priority=300,
            can_pull=True,
            remote_prefix_url='api/gpms/student-suggestion',
            viewset='gpms.apis.proposals.StudentSuggestionMVS',
            label='GPMS — مقترحات أفكار الطلاب',
        ),
        _reg(
            subject='GPMSStudentProposalMVS',
            model_class=StudentProposal,
            priority=310,
            branch_field='fk_team__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/proposal',
            viewset='gpms.apis.proposals.StudentProposalMVS',
            label='GPMS — بروبوزلات الفرق',
        ),
        _reg(
            subject='GPMSProposalVersionMVS',
            model_class=ProposalVersion,
            priority=320,
            branch_field='fk_proposal__fk_team__fk_branch',
            file_fields=['file'],
            can_pull=True,
            remote_prefix_url='api/gpms/proposal-version',
            viewset='gpms.apis.proposals.ProposalVersionMVS',
            label='GPMS — نسخ البروبوزل',
        ),
        _reg(
            subject='GPMSProposalReviewMVS',
            model_class=ProposalReview,
            priority=330,
            branch_field='fk_version__fk_proposal__fk_team__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/proposal-review',
            viewset='gpms.apis.proposals.ProposalReviewMVS',
            label='GPMS — مراجعات المشرف للبروبوزل',
        ),
        _reg(
            subject='GPMSTeamProgressUpdateMVS',
            model_class=TeamProgressUpdate,
            priority=340,
            branch_field='fk_team__fk_branch',
            file_fields=['attachment'],
            can_pull=True,
            remote_prefix_url='api/gpms/team-progress-update',
            viewset='gpms.apis.roadmap.TeamProgressUpdateMVS',
            label='GPMS — تحديثات تقدم الفرق',
        ),
        _reg(
            subject='GPMSSupervisionMeetingMVS',
            model_class=SupervisionMeeting,
            priority=350,
            branch_field='fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/supervision-meeting',
            viewset='gpms.apis.supervision.SupervisionMeetingMVS',
            label='GPMS — اجتماعات الإشراف الدوري',
        ),
        _reg(
            subject='GPMSMeetingAttendance',
            model_class=MeetingAttendance,
            priority=360,
            branch_field='fk_meeting__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/sync/meeting-attendance',
            viewset='gpms.apis.supervision.SupervisionMeetingMVS',
            label='GPMS — حضور اجتماعات الإشراف',
        ),
        _reg(
            subject='GPMSTeamGradeRecordMVS',
            model_class=TeamGradeRecord,
            priority=370,
            branch_field='fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/team-grade',
            viewset='gpms.apis.grading.TeamGradeRecordMVS',
            label='GPMS — سجلات درجات الفرق',
        ),
        _reg(
            subject='GPMSStudentIndividualGradeMVS',
            model_class=StudentIndividualGrade,
            priority=380,
            branch_field='fk_team_grade__fk_branch',
            can_pull=True,
            remote_prefix_url='api/gpms/student-grade',
            viewset='gpms.apis.grading.StudentIndividualGradeMVS',
            label='GPMS — درجات الطلاب الفردية',
        ),

        # ═══════════════════════════════════════════════════════════════
        # 5. القرارات واللجان والأرشيف المعتمدة من UMS (UMS -> Portal, can_pull=False)
        #    تعمل بعد ProjectTeam و StudentProposal لضمان سلامة الروابط الخارجية
        # ═══════════════════════════════════════════════════════════════
        _reg(
            subject='GPMSProposalChairDecision',
            model_class=ProposalChairDecision,
            priority=410,
            branch_field='fk_proposal__fk_team__fk_branch',
            remote_prefix_url='api/gpms/sync/proposal-chair-decision',
            viewset='gpms.apis.proposals.StudentProposalMVS',
            label='GPMS — قرارات رئيس القسم على البروبوزل',
        ),
        _reg(
            subject='GPMSDefenseCommitteeMVS',
            model_class=DefenseCommittee,
            priority=420,
            branch_field='fk_branch',
            remote_prefix_url='api/gpms/defense-committee',
            viewset='gpms.apis.defense.DefenseCommitteeMVS',
            label='GPMS — لجان المناقشة',
        ),
        _reg(
            subject='GPMSDefenseCommitteeMember',
            model_class=DefenseCommitteeMember,
            priority=430,
            branch_field='fk_committee__fk_branch',
            remote_prefix_url='api/gpms/sync/defense-committee-member',
            viewset='gpms.apis.defense.DefenseCommitteeMVS',
            label='GPMS — أعضاء لجان المناقشة',
        ),
        _reg(
            subject='GPMSDefenseSessionMVS',
            model_class=DefenseSession,
            priority=440,
            branch_field='fk_branch',
            remote_prefix_url='api/gpms/defense-session',
            viewset='gpms.apis.defense.DefenseSessionMVS',
            label='GPMS — جلسات المناقشة المجدولة',
        ),
        _reg(
            subject='GPMSExecutedProjectMVS',
            model_class=ExecutedProject,
            priority=450,
            branch_field='fk_branch',
            file_fields=['summary_file'],
            remote_prefix_url='api/gpms/executed-project',
            viewset='gpms.apis.projects.ExecutedProjectMVS',
            label='GPMS — أرشيف المشاريع المنفذة',
        ),

        # ═══════════════════════════════════════════════════════════════
        # 6. الإشعارات واستفسارات التواصل (Portal <-> UMS, can_pull=True)
        # ═══════════════════════════════════════════════════════════════
        _reg(
            subject='GPMSNotificationMVS',
            model_class=GPMSNotification,
            priority=460,
            branch_field='fk_recipient__fk_organization',
            can_pull=True,
            remote_prefix_url='api/gpms/notification',
            viewset='gpms.apis.notifications.GPMSNotificationMVS',
            label='GPMS — الإشعارات الداخلية',
        ),
        _reg(
            subject='GPMSContactInquiryMVS',
            model_class=ContactInquiry,
            priority=470,
            can_pull=True,
            remote_prefix_url='api/gpms/contact-inquiry',
            viewset='gpms.apis.content.ContactInquiryMVS',
            label='GPMS — استفسارات التواصل',
        ),
    ]


def register_gpms_sync_factories() -> List[RegisterModelType]:
    """
    يسجّل جميع موديلات مزامنة GPMS الـ 44 في سجل OpenSoftCoreV41.gate_sync.
    يُستدعى داخل نظام الجامعات (UMS) من sync/factories/default.py.
    """
    models_config = get_gpms_sync_models()
    GenericModelFactory.register_models(models_config)
    return models_config


__all__ = [
    'GPMS_SYNC_GROUP',
    'UMS_ONLY_MODELS',
    'EXTERNAL_UMS_REF_MAP',
    'CONFLICT_RESOLUTION_POLICY',
    'GPMSSyncBaseSerializer',
    'build_gpms_sync_serializer',
    'get_gpms_sync_models',
    'register_gpms_sync_factories',
]
