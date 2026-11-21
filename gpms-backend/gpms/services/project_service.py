"""
gpms/services/project_service.py
خدمة إدارة دورة حياة المشاريع المقترحة، الاعتماد المركزي، حماية السعة، وإصدارات التعديل بعد النشر
تطبق القواعد: BR01–BR05 والمسارات: WF01–WF05.
"""
from typing import Dict, Any, Optional, List
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    SuggestedProject,
    SuggestedProjectRevision,
    SuggestedProjectSpecialization,
    SuggestedProjectLevel,
    SuggestedProjectUniversity,
    ProjectPublicationDecision,
    ProjectTag,
    ProjectTeam,
)
from gpms.choices import (
    GPMSRoleChoices,
    PublicationStatusChoices,
    RevisionReviewStatusChoices,
    TeamStatusChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService


class ProjectService:
    """الخدمة المركزية لإدارة المشاريع المقترحة واعتماد نشرها وتعديلاتها"""

    ACTIVE_TEAM_STATUSES_BLOCKING_UNPUBLISH = [
        TeamStatusChoices.FORMING,
        TeamStatusChoices.PENDING_SECTION,
        TeamStatusChoices.PENDING_APPROVAL,
        TeamStatusChoices.APPROVED,
        TeamStatusChoices.IN_PROGRESS,
    ]

    SUBSTANTIVE_FIELDS = (
        'title', 'description', 'problem', 'example',
        'student_benefits', 'community_impact', 'suggested_tech',
        'post_graduation', 'prerequisites', 'min_team_size',
        'max_team_size', 'estimated_duration',
        'fk_output_type_id', 'fk_track_id', 'fk_difficulty_id', 'fk_sector_id',
        'is_all_specializations', 'is_all_levels', 'is_all_universities',
    )

    @classmethod
    def validate_capacity_bounds(
        cls,
        min_team_size: int,
        max_team_size: int,
        project: Optional[SuggestedProject] = None,
    ):
        """
        التحقق من حدود سعة الفريق وعدم تعارضها مع الفرق القائمة (BR05).
        """
        if min_team_size is None or max_team_size is None:
            return
        if int(min_team_size) < 1:
            raise ValidationException('الحد الأدنى لأعضاء الفريق يجب ألا يقل عن 1.')
        if int(min_team_size) > int(max_team_size):
            raise ValidationException('الحد الأدنى لا يمكن أن يتجاوز الحد الأقصى للفريق.')

        if project and project.pk:
            active_teams = ProjectTeam.objects.filter(
                fk_project=project,
                is_deleted=False,
                status__in=cls.ACTIVE_TEAM_STATUSES_BLOCKING_UNPUBLISH + [TeamStatusChoices.COMPLETED],
            )
            for team in active_teams:
                count = team.active_members_count
                if int(max_team_size) < count:
                    raise ValidationException(
                        f'لا يمكن تقليص الحد الأقصى للفريق إلى ({max_team_size}) لأن الفريق #{team.id} '
                        f'يضم حالياً ({count}) طلاب نشطين (BR05).'
                    )

    @classmethod
    def _sync_scope_relations(
        cls,
        project: SuggestedProject,
        specialization_ids: Optional[List[int]] = None,
        level_numbers: Optional[List[int]] = None,
        university_branch_ids: Optional[List[int]] = None,
        tag_ids: Optional[List[int]] = None,
    ):
        if specialization_ids is not None:
            project.specializations.all().delete()
            for sid in {int(x) for x in specialization_ids if x}:
                SuggestedProjectSpecialization.objects.create(
                    fk_project=project, fk_specialization_id=sid
                )
        if level_numbers is not None:
            project.levels.all().delete()
            for lvl in {int(x) for x in level_numbers if x}:
                SuggestedProjectLevel.objects.create(
                    fk_project=project, level_number=lvl
                )
        if university_branch_ids is not None:
            project.universities.all().delete()
            for bid in {int(x) for x in university_branch_ids if x}:
                SuggestedProjectUniversity.objects.create(
                    fk_project=project, fk_branch_id=bid
                )
        if tag_ids is not None:
            ProjectTag.objects.filter(fk_project=project).delete()
            for tid in {int(x) for x in tag_ids if x}:
                ProjectTag.objects.create(fk_project=project, fk_tag_id=tid)

    @classmethod
    @transaction.atomic
    def create_project(
        cls,
        *,
        actor_user,
        validated_data: Dict[str, Any],
        specialization_ids: Optional[List[int]] = None,
        level_numbers: Optional[List[int]] = None,
        university_branch_ids: Optional[List[int]] = None,
        tag_ids: Optional[List[int]] = None,
        request=None,
    ) -> SuggestedProject:
        """
        إنشاء مشروع مقترح جديد كمسودة (DRAFT) حصراً (BR01 / WF01).
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R03_DATA_ENTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                GPMSRoleChoices.R05_DEPT_HEAD,
                GPMSRoleChoices.R06_SUPERVISOR,
            ],
            'لا تملك صلاحية إدخال مشروع مقترح في بنك المشاريع.',
        )

        min_s = validated_data.get('min_team_size', 2)
        max_s = validated_data.get('max_team_size', 5)
        cls.validate_capacity_bounds(min_s, max_s)

        # فرض حالة المسودة عند الإنشاء بغض النظر عن المدخلات
        validated_data['publication_status'] = PublicationStatusChoices.DRAFT
        validated_data['is_published'] = False
        validated_data['current_revision'] = 1
        validated_data['fk_created_by'] = actor_user
        if not validated_data.get('fk_created_by_org') and getattr(actor_user, 'fk_organization_id', None):
            validated_data['fk_created_by_org_id'] = actor_user.fk_organization_id

        project = SuggestedProject.objects.create(**validated_data)
        cls._sync_scope_relations(
            project,
            specialization_ids=specialization_ids,
            level_numbers=level_numbers,
            university_branch_ids=university_branch_ids,
            tag_ids=tag_ids,
        )

        # حفظ النسخة التأسيسية v1 في سجل الإصدارات
        SuggestedProjectRevision.objects.create(
            fk_project=project,
            revision_no=1,
            snapshot_json=cls._build_project_snapshot(project),
            fk_changed_by=actor_user,
            review_status=RevisionReviewStatusChoices.APPROVED,
            fk_decided_by=actor_user,
            decided_at=timezone.now(),
            reason='النسخة التأسيسية للمشروع',
        )

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_PROJECT_DRAFT',
            entity_type='SuggestedProject',
            entity_id=project.id,
            new_values={
                'number': project.number,
                'title': project.title,
                'publication_status': project.publication_status,
            },
            reason='إنشاء مسودة مشروع مقترح',
            request=request,
        )
        return project

    @classmethod
    def _build_project_snapshot(cls, project: SuggestedProject, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        overrides = overrides or {}
        snap = {}
        for field in (
            'title', 'description', 'problem', 'example',
            'student_benefits', 'community_impact', 'suggested_tech',
            'post_graduation', 'prerequisites', 'min_team_size',
            'max_team_size', 'estimated_duration',
            'is_all_specializations', 'is_all_levels', 'is_all_universities',
        ):
            snap[field] = overrides.get(field, getattr(project, field))
        for fk_field in ('fk_output_type', 'fk_track', 'fk_difficulty', 'fk_sector'):
            val = overrides.get(fk_field)
            if val is not None:
                snap[f'{fk_field}_id'] = getattr(val, 'pk', val)
            else:
                snap[f'{fk_field}_id'] = getattr(project, f'{fk_field}_id')
        return snap

    @classmethod
    @transaction.atomic
    def update_project(
        cls,
        *,
        project: SuggestedProject,
        actor_user,
        validated_data: Dict[str, Any],
        specialization_ids: Optional[List[int]] = None,
        level_numbers: Optional[List[int]] = None,
        university_branch_ids: Optional[List[int]] = None,
        tag_ids: Optional[List[int]] = None,
        change_reason: str = '',
        request=None,
    ) -> SuggestedProject:
        """
        تحديث مشروع مقترح:
        - يتحقق من قيود السعة (BR05).
        - إذا كان المشروع منشوراً (PUBLISHED) والمستخدم ليس جهة اعتماد مركزية، ينشئ SuggestedProjectRevision
          بانتظار الاعتماد المركزي دون تشويه النسخة المنشورة حالياً (BR04 / WF04).
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R03_DATA_ENTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                GPMSRoleChoices.R05_DEPT_HEAD,
                GPMSRoleChoices.R06_SUPERVISOR,
            ],
        )

        # التحقق من أن غير المركزيين لا يعدلون مشروع جامعة أخرى
        if not GPMSAccessControl.is_central_actor(actor_user):
            allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
            if project.fk_created_by_org_id and allowed_branches and project.fk_created_by_org_id not in allowed_branches:
                raise PermissionDenied('لا يمكنك تعديل مشروع يتبع لجامعة أخرى.')

        min_s = validated_data.get('min_team_size', project.min_team_size)
        max_s = validated_data.get('max_team_size', project.max_team_size)
        cls.validate_capacity_bounds(min_s, max_s, project=project)

        # منع تمرير حقول الحالة مباشرة عبر التحديث العادي
        for protected_field in ('publication_status', 'is_published', 'fk_approved_by', 'approved_at', 'current_revision'):
            validated_data.pop(protected_field, None)

        # BR04 / WF04: إذا كان المشروع منشوراً والتعديل من غير الإدارة المركزية، يسجل كإصدار معلق
        if project.publication_status == PublicationStatusChoices.PUBLISHED and not GPMSAccessControl.is_central_actor(actor_user):
            cls.create_revision(
                project=project,
                actor_user=actor_user,
                proposed_changes=validated_data,
                reason=change_reason or 'تعديل على مشروع منشور بانتظار المراجعة المركزية',
                request=request,
            )
            return project

        old_snapshot = cls._build_project_snapshot(project)
        for k, v in validated_data.items():
            setattr(project, k, v)
        project.save()

        cls._sync_scope_relations(
            project,
            specialization_ids=specialization_ids,
            level_numbers=level_numbers,
            university_branch_ids=university_branch_ids,
            tag_ids=tag_ids,
        )

        AuditService.log(
            actor_user=actor_user,
            action='UPDATE_PROJECT',
            entity_type='SuggestedProject',
            entity_id=project.id,
            old_values={'title': old_snapshot.get('title'), 'max_team_size': old_snapshot.get('max_team_size')},
            new_values={'title': project.title, 'max_team_size': project.max_team_size},
            reason=change_reason or 'تحديث بيانات المشروع',
            request=request,
        )
        return project

    @classmethod
    @transaction.atomic
    def submit_for_review(
        cls,
        *,
        project: SuggestedProject,
        actor_user,
        reason: str = '',
        request=None,
    ) -> SuggestedProject:
        """
        WF02: إرسال المشروع المقترح من حالة المسودة أو طلب التعديلات إلى المراجعة المركزية (PENDING_REVIEW).
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R03_DATA_ENTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                GPMSRoleChoices.R05_DEPT_HEAD,
                GPMSRoleChoices.R06_SUPERVISOR,
            ],
        )

        allowed_from = {
            PublicationStatusChoices.DRAFT,
            PublicationStatusChoices.CHANGES_REQUESTED,
            PublicationStatusChoices.REJECTED,
        }
        if project.publication_status not in allowed_from:
            raise ValidationException(
                'لا يمكن إرسال المشروع للمراجعة المركزية إلا إذا كان مسودة أو طُلبت عليه تعديلات.'
            )

        old_status = project.publication_status
        project.publication_status = PublicationStatusChoices.PENDING_REVIEW
        project.is_published = False
        project.save()

        ProjectPublicationDecision.objects.create(
            fk_project=project,
            fk_actor=actor_user,
            decision=PublicationStatusChoices.PENDING_REVIEW,
            reason=reason or 'إرسال المشروع للمراجعة المركزية',
        )

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_PROJECT_FOR_REVIEW',
            entity_type='SuggestedProject',
            entity_id=project.id,
            old_values={'publication_status': old_status},
            new_values={'publication_status': project.publication_status},
            reason=reason or 'رفع المشروع للاعتماد المركزي',
            request=request,
        )
        return project

    @classmethod
    @transaction.atomic
    def review_publication(
        cls,
        *,
        project: SuggestedProject,
        actor_user,
        decision: int,
        reason: str = '',
        request=None,
    ) -> SuggestedProject:
        """
        WF03 & BR01–BR03:
        قرار الاعتماد المركزي على نشر المشروع (محصور بـ R01_ADMIN و R02_MINISTRY).
        يدعم: PUBLISHED, APPROVED, CHANGES_REQUESTED, REJECTED, ARCHIVED.
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'قرار نشر المشاريع أو رفضها محصور بالإدارة المركزية / الوزارة فقط (BR02).',
        )

        decision = int(decision)
        valid_decisions = {
            PublicationStatusChoices.PUBLISHED,
            PublicationStatusChoices.APPROVED,
            PublicationStatusChoices.CHANGES_REQUESTED,
            PublicationStatusChoices.REJECTED,
            PublicationStatusChoices.ARCHIVED,
        }
        if decision not in valid_decisions:
            raise ValidationException('قرار المراجعة المركزية غير صالح.')

        if decision in (PublicationStatusChoices.REJECTED, PublicationStatusChoices.CHANGES_REQUESTED):
            if not reason or not str(reason).strip():
                raise ValidationException('يجب كتابة سبب الرفض أو التعديلات المطلوبة.')

        # منع الاعتماد الذاتي لغير الأدوار المركزية (R01/R02) إذا كان هو منشئ المسودة
        if (
            decision in (PublicationStatusChoices.PUBLISHED, PublicationStatusChoices.APPROVED)
            and project.fk_created_by_id == actor_user.id
            and not GPMSAccessControl.is_central_actor(actor_user)
        ):
            raise PermissionDenied('لا يجوز لمنشئ المسودة غير المركزي اعتماد نشر مشروعه ذاتياً.')

        # BR03: في حال كان المشروع منشوراً ويُراد تحويله لحالة غير منشورة، تحقق من عدم وجود فرق نشطة
        if project.publication_status == PublicationStatusChoices.PUBLISHED and decision != PublicationStatusChoices.PUBLISHED:
            cls._assert_no_active_teams_blocking_unpublish(project)

        old_status = project.publication_status
        project.publication_status = decision
        if decision == PublicationStatusChoices.PUBLISHED:
            project.is_published = True
            project.fk_approved_by = actor_user
            project.approved_at = timezone.now()
        else:
            project.is_published = False
        project.save()

        ProjectPublicationDecision.objects.create(
            fk_project=project,
            fk_actor=actor_user,
            decision=decision,
            reason=reason or 'قرار مراجعة النشر المركزي',
        )

        AuditService.log(
            actor_user=actor_user,
            action='REVIEW_PROJECT_PUBLICATION',
            entity_type='SuggestedProject',
            entity_id=project.id,
            old_values={'publication_status': old_status},
            new_values={'publication_status': project.publication_status, 'is_published': project.is_published},
            reason=reason,
            request=request,
        )
        return project

    @classmethod
    def _assert_no_active_teams_blocking_unpublish(cls, project: SuggestedProject):
        """
        BR03 & WF05: يمنع إلغاء نشر مشروع مرتبط بأي فريق نشط أو قيد التشكيل أو بانتظار القسم/الاعتماد.
        """
        active_teams_count = project.teams.filter(
            status__in=cls.ACTIVE_TEAM_STATUSES_BLOCKING_UNPUBLISH,
            is_deleted=False,
        ).count()
        if active_teams_count > 0:
            raise ValidationException(
                f'لا يمكن إلغاء نشر المشروع: لديه ({active_teams_count}) فريق نشط أو قيد التشكيل مرتبط به (BR03).'
            )

    @classmethod
    @transaction.atomic
    def unpublish_project(
        cls,
        *,
        project: SuggestedProject,
        actor_user,
        reason: str = '',
        request=None,
    ) -> SuggestedProject:
        """
        WF05 & BR03: إلغاء نشر المشروع وإعادته إلى مسودة بشرط عدم وجود أي فرق نشطة أو قيد التشكيل.
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'إلغاء نشر المشاريع محصور بالإدارة المركزية فقط.',
        )

        if not project.is_published and project.publication_status != PublicationStatusChoices.PUBLISHED:
            raise ValidationException('المشروع غير منشور حالياً.')

        cls._assert_no_active_teams_blocking_unpublish(project)

        old_status = project.publication_status
        project.publication_status = PublicationStatusChoices.DRAFT
        project.is_published = False
        project.save()

        ProjectPublicationDecision.objects.create(
            fk_project=project,
            fk_actor=actor_user,
            decision=PublicationStatusChoices.DRAFT,
            reason=reason or 'إلغاء نشر المشروع',
        )

        AuditService.log(
            actor_user=actor_user,
            action='UNPUBLISH_PROJECT',
            entity_type='SuggestedProject',
            entity_id=project.id,
            old_values={'publication_status': old_status, 'is_published': True},
            new_values={'publication_status': project.publication_status, 'is_published': False},
            reason=reason or 'إلغاء نشر المشروع',
            request=request,
        )
        return project

    @classmethod
    @transaction.atomic
    def create_revision(
        cls,
        *,
        project: SuggestedProject,
        actor_user,
        proposed_changes: Dict[str, Any],
        reason: str = '',
        request=None,
    ) -> SuggestedProjectRevision:
        """
        BR04 & WF04: إنشاء إصدار تعديل على مشروع منشور دون المساس بالنسخة المنشورة حتى يُعتمد مركزياً.
        """
        min_s = proposed_changes.get('min_team_size', project.min_team_size)
        max_s = proposed_changes.get('max_team_size', project.max_team_size)
        cls.validate_capacity_bounds(min_s, max_s, project=project)

        last_rev = project.revisions.filter(is_deleted=False).order_by('-revision_no').first()
        next_rev_no = (last_rev.revision_no + 1) if last_rev else (project.current_revision + 1)

        snapshot = cls._build_project_snapshot(project, overrides=proposed_changes)
        revision = SuggestedProjectRevision.objects.create(
            fk_project=project,
            revision_no=next_rev_no,
            snapshot_json=snapshot,
            fk_changed_by=actor_user,
            review_status=RevisionReviewStatusChoices.PENDING,
            reason=reason or 'طلب تعديل على مشروع منشور',
        )

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_PROJECT_REVISION',
            entity_type='SuggestedProjectRevision',
            entity_id=revision.id,
            new_values={'project_id': project.id, 'revision_no': next_rev_no},
            reason=reason,
            request=request,
        )
        return revision

    @classmethod
    @transaction.atomic
    def review_revision(
        cls,
        *,
        revision: SuggestedProjectRevision,
        actor_user,
        approve: bool,
        reason: str = '',
        request=None,
    ) -> SuggestedProjectRevision:
        """
        WF04: مراجعة واعتماد أو رفض إصدار تعديل مشروع منشور من قبل الإدارة المركزية.
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'مراجعة تعديلات المشاريع المنشورة محصورة بالإدارة المركزية فقط.',
        )

        revision = SuggestedProjectRevision.objects.select_for_update().select_related('fk_project').get(pk=revision.pk)
        if revision.review_status != RevisionReviewStatusChoices.PENDING:
            raise ValidationException('تم البت في هذا الإصدار مسبقاً.')

        project = SuggestedProject.objects.select_for_update().get(pk=revision.fk_project_id)
        if approve:
            snap = revision.snapshot_json or {}
            cls.validate_capacity_bounds(
                snap.get('min_team_size', project.min_team_size),
                snap.get('max_team_size', project.max_team_size),
                project=project,
            )
            for field in (
                'title', 'description', 'problem', 'example',
                'student_benefits', 'community_impact', 'suggested_tech',
                'post_graduation', 'prerequisites', 'min_team_size',
                'max_team_size', 'estimated_duration',
                'is_all_specializations', 'is_all_levels', 'is_all_universities',
                'fk_output_type_id', 'fk_track_id', 'fk_difficulty_id', 'fk_sector_id',
            ):
                if field in snap and snap[field] is not None:
                    setattr(project, field, snap[field])
            project.current_revision = revision.revision_no
            project.save()
            revision.review_status = RevisionReviewStatusChoices.APPROVED
        else:
            if not reason or not str(reason).strip():
                raise ValidationException('يجب تحديد سبب رفض التعديل.')
            revision.review_status = RevisionReviewStatusChoices.REJECTED

        revision.fk_decided_by = actor_user
        revision.decided_at = timezone.now()
        if reason:
            revision.reason = reason
        revision.save()

        AuditService.log(
            actor_user=actor_user,
            action='REVIEW_PROJECT_REVISION',
            entity_type='SuggestedProjectRevision',
            entity_id=revision.id,
            new_values={
                'project_id': project.id,
                'revision_no': revision.revision_no,
                'review_status': revision.review_status,
            },
            reason=reason,
            request=request,
        )
        return revision
