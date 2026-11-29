"""
gpms/apis/projects.py
APIs للمشاريع المقترحة، إصدارات التعديلات، والمشاريع المنفذة
تطبق القواعد: BR01–BR11 والمسارات: WF01–WF06, WF26.
"""
from django.db.models import Exists, OuterRef, Q
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.permissions import GPMSAccessControl
from gpms.models import (
    SuggestedProject,
    SuggestedProjectRevision,
    ExecutedProject,
    ProjectPublicationDecision,
    ProjectTrackSpecialization,
)
from gpms.serializers import (
    SuggestedProjectSerializer,
    SuggestedProjectListSerializer,
    SuggestedProjectRevisionSerializer,
    ExecutedProjectSerializer,
    ProjectPublicationDecisionSerializer,
)
from gpms.choices import (
    GPMSRoleChoices,
    PublicationStatusChoices,
    ExecutedProjectStatusChoices,
)
from gpms.services import ProjectService, EligibilityService


def _is_student_user(user) -> bool:
    """هل المستخدم طالب؟ (يعتمد على Core عبر GPMSAccessControl دون مطابقة اسم المستخدم)"""
    return GPMSAccessControl.is_student_user(user)


def _is_privileged_user(user) -> bool:
    """هل المستخدم مدير مركزي أو سوبريوزر؟"""
    return GPMSAccessControl.is_privileged_user(user)


class SuggestedProjectMVS(GPMSScopedMVS):
    queryset = SuggestedProject.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_output_type', 'fk_track', 'fk_difficulty', 'fk_sector', 'fk_created_by_org'
    ).prefetch_related('tags', 'specializations', 'levels', 'universities', 'revisions')

    serializer_class = SuggestedProjectSerializer
    list_serializer_class = SuggestedProjectListSerializer

    def get_queryset(self):
        qs = super(GPMSScopedMVS, self).get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return qs.none()

        # الزائر أو الطالب يرى فقط المشاريع المنشورة رسمياً (BR01 / BR33)
        if _is_student_user(user):
            qs = qs.filter(
                publication_status=PublicationStatusChoices.PUBLISHED,
                is_published=True,
            )
            # إذا كان طالباً مسجلاً، فلتر المشاريع المتاحة لجامعته وتخصصه ومستواه عند الطلب
            sb = EligibilityService.get_current_student_batch(user)
            if sb and self.request.query_params.get('eligible_only') in ('1', 'true', 'True'):
                qs = self._filter_for_student_eligibility(qs, sb)
            return qs

        # الأدوار المركزية (سوبريوزر / مدير) ترى جميع المشاريع بكل حالاتها
        if _is_privileged_user(user):
            return qs

        # أدوار الجامعة/القسم/المشرف/مدخل البيانات ترى المنشور العام أو المشاريع التابعة لجامعتهم/إنشائهم
        org = getattr(user, 'fk_organization', None)
        q_filter = Q(publication_status=PublicationStatusChoices.PUBLISHED, is_published=True) | Q(fk_created_by_id=user.id)
        if org:
            q_filter |= Q(fk_created_by_org_id=org.id) | Q(universities__fk_branch_id=org.id, universities__is_deleted=False)
        return qs.filter(q_filter).distinct()

    @staticmethod
    def _filter_for_student_eligibility(qs, student_batch):
        branch_id = EligibilityService.get_branch_id(student_batch)
        spec = EligibilityService.get_specialization(student_batch)
        spec_id = spec.id if spec else None
        level_number = EligibilityService.get_level_number(student_batch)

        qs = qs.filter(
            publication_status=PublicationStatusChoices.PUBLISHED,
            is_published=True,
        )
        qs = qs.filter(
            Q(is_all_universities=True)
            | Q(universities__fk_branch_id=branch_id, universities__is_deleted=False)
        ).filter(
            Q(is_all_specializations=True)
            | Q(specializations__fk_specialization_id=spec_id, specializations__is_deleted=False)
        ).filter(
            Q(is_all_levels=True)
            | Q(levels__level_number=level_number, levels__is_deleted=False)
        )
        # P3: فحص توافق تخصص الطالب مع مسار المشروع (ProjectTrackSpecialization)
        restricted_track_subq = ProjectTrackSpecialization.objects.filter(
            fk_track_id=OuterRef('fk_track_id')
        )
        matching_track_spec_subq = ProjectTrackSpecialization.objects.filter(
            fk_track_id=OuterRef('fk_track_id'),
            fk_ums_specialization_id=spec_id,
        )
        qs = qs.annotate(
            _has_track_spec_restriction=Exists(restricted_track_subq),
            _matches_track_spec=Exists(matching_track_spec_subq),
        ).filter(
            Q(_has_track_spec_restriction=False) | Q(_matches_track_spec=True)
        )
        return qs.distinct()

    def validate_destroy(self, instance):
        """BR03: منع حذف مشروع منشور أو مرتبط بفرق غير محذوفة."""
        user = self.request.user
        if not GPMSAccessControl.is_central_actor(user):
            GPMSAccessControl.require_roles(
                user,
                [
                    GPMSRoleChoices.R01_ADMIN,
                    GPMSRoleChoices.R02_MINISTRY,
                    GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                ],
                'حذف المشاريع المقترحة محصور بالإدارة المركزية أو إدارة الجامعة.',
            )
            allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
            if not allowed_branches or (instance.fk_created_by_org_id and instance.fk_created_by_org_id not in allowed_branches):
                raise PermissionDenied('لا يمكنك حذف مشروع يتبع لجامعة أخرى.')
            if instance.publication_status == PublicationStatusChoices.PUBLISHED or instance.is_published:
                raise PermissionDenied('لا يمكن حذف مشروع منشور إلا بواسطة الإدارة المركزية (BR03).')

        has_teams = instance.teams.filter(is_deleted=False).exists()
        if has_teams:
            raise ValidationException(
                'لا يمكن حذف مشروع مرتبط بفرق مشاريع قائمة (BR03).'
            )

    def perform_create(self, serializer):
        data = dict(serializer.validated_data)
        spec_ids = data.pop('specialization_ids', None)
        level_nos = data.pop('level_numbers', None)
        uni_ids = data.pop('university_branch_ids', None)
        tag_ids = data.pop('tag_ids', None)

        instance = ProjectService.create_project(
            actor_user=self.request.user,
            validated_data=data,
            specialization_ids=spec_ids,
            level_numbers=level_nos,
            university_branch_ids=uni_ids,
            tag_ids=tag_ids,
            request=self.request,
        )
        serializer.instance = instance
        return instance

    def perform_update(self, serializer):
        data = dict(serializer.validated_data)
        spec_ids = data.pop('specialization_ids', None)
        level_nos = data.pop('level_numbers', None)
        uni_ids = data.pop('university_branch_ids', None)
        tag_ids = data.pop('tag_ids', None)
        reason = self.request.data.get('reason', '')

        instance = ProjectService.update_project(
            project=self.get_object(),
            actor_user=self.request.user,
            validated_data=data,
            specialization_ids=spec_ids,
            level_numbers=level_nos,
            university_branch_ids=uni_ids,
            tag_ids=tag_ids,
            change_reason=reason,
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=False, methods=['get'], url_path='public-catalog', permission_classes=[AllowAny])
    def public_catalog(self, request):
        """دليل المشاريع المنشورة للزوار والطلاب (P02)"""
        qs = SuggestedProject.objects.filter(
            is_deleted=False,
            is_published=True,
            publication_status=PublicationStatusChoices.PUBLISHED,
        ).select_related('fk_output_type', 'fk_track', 'fk_difficulty', 'fk_sector')

        track_id = request.query_params.get('fk_track')
        output_type_id = request.query_params.get('fk_output_type')
        difficulty_id = request.query_params.get('fk_difficulty')
        search = (request.query_params.get('search') or '').strip()

        if track_id:
            qs = qs.filter(fk_track_id=track_id)
        if output_type_id:
            qs = qs.filter(fk_output_type_id=output_type_id)
        if difficulty_id:
            qs = qs.filter(fk_difficulty_id=difficulty_id)
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(number__icontains=search)
                | Q(description__icontains=search)
                | Q(problem__icontains=search)
            )

        return ResponseHandler.success(
            data=SuggestedProjectListSerializer(qs, many=True).data
        )

    @action(detail=False, methods=['get'], url_path='eligible-for-me')
    def eligible_for_me(self, request):
        """المشاريع المنشورة المتوافقة مع الأهلية الأكاديمية للطالب المتصل (WF06 / BR06–BR10)"""
        sb = EligibilityService.require_eligible_student(request.user)
        stu = sb.fk_student
        spec = EligibilityService.get_specialization(sb)
        sec = getattr(spec, 'fk_section', None) if spec else None
        qs = SuggestedProject.objects.filter(is_deleted=False).select_related(
            'fk_output_type', 'fk_track', 'fk_difficulty', 'fk_sector'
        )
        qs = self._filter_for_student_eligibility(qs, sb)
        return ResponseHandler.success(
            data={
                'student_profile': {
                    'student_id': sb.fk_student_id,
                    'full_name_ar': stu.full_name_ar if stu else '',
                    'academic_no': sb.academic_no or (stu.academice_no if stu else '') or str(sb.fk_student_id),
                    'branch_name': getattr(sb.fk_branch, 'name_ar', '') or '',
                    'section_name': sec.name_ar if sec else '',
                    'specialization_name': spec.name_ar if spec else '',
                    'level_number': EligibilityService.get_level_number(sb),
                    'status_label': EligibilityService.status_label(sb),
                },
                'projects': SuggestedProjectListSerializer(qs, many=True).data,
            }
        )

    @action(detail=True, methods=['patch', 'post'], url_path='submit-for-review')
    def submit_for_review(self, request, pk=None):
        """WF02: إرسال المسودة للمراجعة المركزية"""
        project = self.get_object()
        project = ProjectService.submit_for_review(
            project=project,
            actor_user=request.user,
            reason=request.data.get('reason', 'إرسال للمراجعة المركزية'),
            request=request,
        )
        return ResponseHandler.success(
            data=SuggestedProjectSerializer(project).data,
            message='تم إرسال المشروع للمراجعة المركزية بنجاح'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='publish')
    def publish(self, request, pk=None):
        """WF03: نشر مشروع مقترح مركزياً"""
        project = self.get_object()
        if project.is_published and project.publication_status == PublicationStatusChoices.PUBLISHED:
            raise ValidationException('المشروع منشور بالفعل.')

        project = ProjectService.review_publication(
            project=project,
            actor_user=request.user,
            decision=PublicationStatusChoices.PUBLISHED,
            reason=request.data.get('reason', 'اعتماد ونشر المشروع مركزياً'),
            request=request,
        )
        return ResponseHandler.success(
            data=SuggestedProjectSerializer(project).data,
            message='تم اعتماد ونشر المشروع بنجاح'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='review-publication')
    def review_publication(self, request, pk=None):
        """WF03: قرار المراجعة المركزية (نشر / طلب تعديلات / رفض / أرشفة)"""
        project = self.get_object()
        decision = request.data.get('decision') or request.data.get('publication_status')
        if not decision:
            raise ValidationException('يجب تحديد قرار المراجعة المركزية.')

        project = ProjectService.review_publication(
            project=project,
            actor_user=request.user,
            decision=int(decision),
            reason=request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=SuggestedProjectSerializer(project).data,
            message='تم تسجيل قرار المراجعة المركزية بنجاح'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='unpublish')
    def unpublish(self, request, pk=None):
        """WF05 & BR03: إلغاء نشر مشروع بشرط عدم وجود أي فرق نشطة أو قيد التشكيل"""
        project = self.get_object()
        project = ProjectService.unpublish_project(
            project=project,
            actor_user=request.user,
            reason=request.data.get('reason', 'إلغاء نشر المشروع'),
            request=request,
        )
        return ResponseHandler.success(
            data=SuggestedProjectSerializer(project).data,
            message='تم إلغاء نشر المشروع بنجاح'
        )

    @action(detail=True, methods=['get'], url_path='revisions')
    def revisions(self, request, pk=None):
        """استعراض سجل إصدارات التعديلات للمشروع (BR04)"""
        project = self.get_object()
        revs = project.revisions.filter(is_deleted=False).order_by('-revision_no')
        return ResponseHandler.success(
            data=SuggestedProjectRevisionSerializer(revs, many=True).data
        )

    @action(detail=True, methods=['patch', 'post'], url_path='review-revision')
    def review_revision(self, request, pk=None):
        """WF04: اعتماد أو رفض إصدار تعديل على مشروع منشور"""
        project = self.get_object()
        revision_id = request.data.get('revision_id')
        approve = bool(request.data.get('approve', True))
        reason = request.data.get('reason', '')

        rev_qs = project.revisions.filter(is_deleted=False)
        rev = rev_qs.filter(id=revision_id).first() if revision_id else rev_qs.order_by('-revision_no').first()
        if not rev:
            raise ValidationException('لم يتم العثور على إصدار التعديل المطلوب.')

        rev = ProjectService.review_revision(
            revision=rev,
            actor_user=request.user,
            approve=approve,
            reason=reason,
            request=request,
        )
        return ResponseHandler.success(
            data=SuggestedProjectRevisionSerializer(rev).data,
            message='تم البت في إصدار تعديل المشروع بنجاح'
        )


EXECUTED_PROJECT_EDITOR_ROLES = [
    GPMSRoleChoices.R01_ADMIN,
    GPMSRoleChoices.R02_MINISTRY,
    GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
    GPMSRoleChoices.R05_DEPT_HEAD,
]


class ExecutedProjectMVS(GPMSScopedMVS):
    queryset = ExecutedProject.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_branch', 'fk_suggested_project', 'fk_proposal', 'fk_team',
        'fk_academic_year', 'fk_section', 'fk_supervisor_employee',
    )
    serializer_class = ExecutedProjectSerializer
    branch_lookup_field = 'fk_branch_id'

    def _require_executed_editor(self, request):
        GPMSAccessControl.require_roles(
            request.user,
            EXECUTED_PROJECT_EDITOR_ROLES,
            'إدارة سجل المشاريع المنفذة محصورة بالإدارة المركزية أو إدارة الجامعة أو رئيس القسم فقط.',
        )

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        self._require_executed_editor(request)
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        self._require_executed_editor(request)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        self._require_executed_editor(request)
        return super().partial_update(request, *args, **kwargs)

    def validate_destroy(self, instance):
        self._require_executed_editor(self.request)

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return qs.none()
        if _is_student_user(user):
            return ExecutedProject.objects.filter(
                is_deleted=False,
                status__in=[ExecutedProjectStatusChoices.ACTIVE, ExecutedProjectStatusChoices.COMPLETED],
            ).select_related('fk_branch', 'fk_suggested_project', 'fk_proposal', 'fk_team')
        return qs

    @action(detail=False, methods=['get'], url_path='public-showcase', permission_classes=[AllowAny])
    def public_showcase(self, request):
        """معرض المشاريع المنفذة للزوار والطلاب (P03)"""
        qs = ExecutedProject.objects.filter(
            is_deleted=False,
            status__in=[ExecutedProjectStatusChoices.ACTIVE, ExecutedProjectStatusChoices.COMPLETED],
        ).select_related('fk_branch', 'fk_suggested_project', 'fk_proposal', 'fk_team')
        return ResponseHandler.success(
            data=ExecutedProjectSerializer(qs, many=True).data
        )
