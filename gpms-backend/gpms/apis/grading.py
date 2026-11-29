"""
gpms/apis/grading.py
APIs لمخططات الدرجات وسجلات درجات الفرق والدرجات الفردية للطلاب (P2)
"""
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices, GradeRatificationStatusChoices
from gpms.permissions import GPMSAccessControl
from gpms.models import GradeScheme, TeamGradeRecord, StudentIndividualGrade
from gpms.serializers import (
    GradeSchemeSerializer,
    TeamGradeRecordSerializer,
    StudentIndividualGradeSerializer,
)
from gpms.services import GradingService


class GradeSchemeMVS(GPMSScopedMVS):
    queryset = GradeScheme.objects.filter(
        is_deleted=False
    ).select_related('fk_branch', 'fk_output_type').order_by('-is_active', '-id')
    serializer_class = GradeSchemeSerializer
    branch_lookup_field = 'fk_branch_id'
    branch_allow_null = True

    def _require_scheme_manager(self, request, branch_id=None):
        GPMSAccessControl.require_roles(
            request.user,
            GradingService.SCHEME_MANAGER_ROLES,
            'إدارة مخططات توزيع الدرجات محصورة بإدارة الجامعة أو الإدارة المركزية.',
        )
        if not GPMSAccessControl.is_central_actor(request.user):
            allowed = GPMSAccessControl.get_user_branch_ids(request.user)
            if branch_id is not None and branch_id not in allowed:
                raise PermissionDenied('لا يمكنك تعديل أو إنشاء مخطط درجات خارج نطاق جامعتك.')

    def perform_create(self, serializer):
        branch = serializer.validated_data.get('fk_branch')
        branch_id = getattr(branch, 'id', None)
        if not GPMSAccessControl.is_central_actor(self.request.user):
            if branch_id is None:
                branch_id = getattr(self.request.user, 'fk_organization_id', None)
                serializer.validated_data['fk_branch_id'] = branch_id
        self._require_scheme_manager(self.request, branch_id=branch_id)
        return super().perform_create(serializer)

    def perform_update(self, serializer):
        self._require_scheme_manager(self.request, branch_id=serializer.instance.fk_branch_id)
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        self._require_scheme_manager(self.request, branch_id=instance.fk_branch_id)


class TeamGradeRecordMVS(GPMSScopedMVS):
    queryset = TeamGradeRecord.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project', 'fk_branch', 'fk_scheme', 'fk_ratified_by'
    ).prefetch_related('student_grades__fk_student', 'student_grades__fk_team_member__fk_student_batch')
    serializer_class = TeamGradeRecordSerializer
    branch_lookup_field = 'fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            # الطالب يرى سجل درجات فريقه فقط وبعد اعتماده رسمياً (RATIFIED)
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            return qs.filter(
                status=GradeRatificationStatusChoices.RATIFIED,
                fk_team__members__fk_student_id=student.id,
                fk_team__members__is_deleted=False,
            ).distinct()

        if GPMSAccessControl.is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id).distinct()

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed = GPMSAccessControl.get_chair_section_ids(user)
            if not headed:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed).distinct()

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        team = serializer.validated_data.get('fk_team')
        scheme = serializer.validated_data.get('fk_scheme')
        notes = serializer.validated_data.get('notes', '')
        record = GradingService.create_team_grade_record(
            team=team,
            scheme=scheme,
            notes=notes,
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = record
        return record

    def perform_update(self, serializer):
        GradingService._ensure_not_ratified(serializer.instance)
        GradingService._require_grader_access(self.request.user, serializer.instance.fk_team, allow_supervisor=True)
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        GradingService._ensure_not_ratified(instance)
        GradingService._require_grader_access(self.request.user, instance.fk_team, allow_supervisor=False)

    @action(detail=True, methods=['post'], url_path='initialize-students')
    @handle_exceptions
    def initialize_students(self, request, pk=None):
        team_grade = self.get_object()
        rows = GradingService.initialize_students(
            team_grade=team_grade,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=StudentIndividualGradeSerializer(rows, many=True, context={'request': request}).data,
            message='تمت تهيئة صفوف الدرجات الفردية لأعضاء الفريق بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='save-scores')
    @handle_exceptions
    def save_scores(self, request, pk=None):
        team_grade = self.get_object()
        kwargs = {
            'team_grade': team_grade,
            'actor_user': request.user,
            'request': request,
        }
        if 'supervisor_score' in request.data:
            kwargs['supervisor_score'] = request.data.get('supervisor_score')
        if 'midterm_score' in request.data:
            kwargs['midterm_score'] = request.data.get('midterm_score')
        if 'defense_score' in request.data:
            kwargs['defense_score'] = request.data.get('defense_score')
        if 'notes' in request.data:
            kwargs['notes'] = request.data.get('notes')
        if 'student_grades' in request.data:
            kwargs['student_grades'] = request.data.get('student_grades')

        team_grade = GradingService.save_scores(**kwargs)
        return ResponseHandler.success(
            data=TeamGradeRecordSerializer(team_grade, context={'request': request}).data,
            message='تم حفظ واحتساب درجات الفريق والطلاب بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='submit-for-ratification')
    @handle_exceptions
    def submit_for_ratification(self, request, pk=None):
        team_grade = self.get_object()
        team_grade = GradingService.submit_for_ratification(
            team_grade=team_grade,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamGradeRecordSerializer(team_grade, context={'request': request}).data,
            message='تم رفع سجل الدرجات للاعتماد الرسمي بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='ratify-and-lock')
    @handle_exceptions
    def ratify_and_lock(self, request, pk=None):
        team_grade = self.get_object()
        team_grade = GradingService.ratify_and_lock(
            team_grade=team_grade,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamGradeRecordSerializer(team_grade, context={'request': request}).data,
            message='تم اعتماد وقفل سجل الدرجات النهائي بنجاح',
        )


class StudentIndividualGradeMVS(GPMSScopedMVS):
    queryset = StudentIndividualGrade.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team_grade__fk_team__fk_project',
        'fk_team_grade__fk_scheme',
        'fk_team_member__fk_student_batch',
        'fk_student',
    )
    serializer_class = StudentIndividualGradeSerializer
    branch_lookup_field = 'fk_team_grade__fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            # عزل صارم: الطالب يرى درجته الفردية فقط وبعد اعتماد سجل الفريق (RATIFIED)
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            return qs.filter(
                fk_student_id=student.id,
                fk_team_grade__status=GradeRatificationStatusChoices.RATIFIED,
            )

        if GPMSAccessControl.is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team_grade__fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed = GPMSAccessControl.get_chair_section_ids(user)
            if not headed:
                return qs.none()
            return qs.filter(fk_team_grade__fk_team__fk_section_id__in=headed)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def _require_non_ratified_and_authorized(self, instance):
        GradingService._ensure_not_ratified(instance.fk_team_grade)
        GradingService._require_grader_access(self.request.user, instance.fk_team_grade.fk_team, allow_supervisor=True)

    def perform_create(self, serializer):
        team_grade = serializer.validated_data.get('fk_team_grade')
        if not team_grade:
            raise ValidationException('يجب تحديد سجل درجات الفريق.')
        GradingService._ensure_not_ratified(team_grade)
        GradingService._require_grader_access(self.request.user, team_grade.fk_team, allow_supervisor=True)
        instance = serializer.save()
        GradingService._recalculate_student_grade(instance, team_grade)
        instance.save(update_fields=['final_score', 'letter_grade', 'is_passed'])
        return instance

    def perform_update(self, serializer):
        self._require_non_ratified_and_authorized(serializer.instance)
        instance = serializer.save()
        GradingService._recalculate_student_grade(instance, instance.fk_team_grade)
        instance.save(update_fields=['final_score', 'letter_grade', 'is_passed'])
        return instance

    def validate_destroy(self, instance):
        GradingService._ensure_not_ratified(instance.fk_team_grade)
        GradingService._require_grader_access(self.request.user, instance.fk_team_grade.fk_team, allow_supervisor=False)
