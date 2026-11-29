"""
gpms/services/proposal_service.py
منطق الأعمال لخطط المشاريع: تقديم النسخ، التحقق من ملف PDF، مراجعة المشرف، وقرار رئيس القسم.
يطبق القواعد: BR25–BR29 والمسارات: WF12–WF16 والقرار المعماري D-16.
"""
import json
import os
from decimal import Decimal, InvalidOperation
from typing import Dict, Any, Optional, List
from django.db import transaction
from django.db.models import Max
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    ProjectTeam,
    StudentProposal,
    ProposalVersion,
    ProposalReview,
    ProposalChairDecision,
    CriteriaSet,
)
from gpms.choices import (
    ProposalStatusChoices,
    DecisionChoices,
    TeamStatusChoices,
    MemberStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .notification_service import NotificationService
from .settings_service import SettingsService


class ProposalService:
    """الخدمة المركزية الموحدة لإدارة دورة حياة خطط المشاريع ومراجعاتها"""

    @classmethod
    def validate_pdf_file(cls, uploaded_file, branch_id: Optional[int] = None):
        """
        BR27: كل نسخة من خطة المشروع تتطلب ملف PDF صالحاً بامتداد `.pdf` وترويسة `%PDF-`
        وحجم لا يتجاوز `PROPOSAL_MAX_FILE_SIZE_MB` من `SystemSetting`.
        """
        if not uploaded_file:
            raise ValidationException('إرفاق ملف خطة المشروع بصيغة PDF إلزامي لكل نسخة (BR27).')

        filename = getattr(uploaded_file, 'name', '') or ''
        ext = os.path.splitext(filename)[1].lower()
        if ext != '.pdf':
            raise ValidationException('يجب أن يكون مرفق خطة المشروع بصيغة PDF حصراً (.pdf) (BR27).')

        max_mb = SettingsService.get_proposal_max_file_size_mb(branch_id=branch_id)
        max_bytes = max_mb * 1024 * 1024
        size = getattr(uploaded_file, 'size', 0) or 0
        if size <= 0:
            raise ValidationException('ملف PDF المرفق فارغ.')
        if size > max_bytes:
            raise ValidationException(
                f'حجم ملف خطة المشروع يتجاوز الحد الأقصى المسموح به ({max_mb} ميجابايت) (BR27).'
            )

        if hasattr(uploaded_file, 'read'):
            pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else 0
            header = uploaded_file.read(5)
            if hasattr(uploaded_file, 'seek'):
                uploaded_file.seek(pos)
            if isinstance(header, bytes) and not header.startswith(b'%PDF-'):
                raise ValidationException(
                    'الملف المرفق ليس ملف PDF صالحاً (توقيع الملف غير مطابق لـ %PDF-) (BR27).'
                )

    @classmethod
    def build_team_snapshot(cls, team: ProjectTeam) -> List[Dict[str, Any]]:
        active_members = list(
            team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            )
            .select_related(
                'fk_student__fk_coordinations_specialization',
                'fk_student_batch__fk_batch__fk_specialization',
            )
            .order_by('-is_representative', 'joined_at', 'id')
        )
        snapshot = []
        for m in active_members:
            stu = getattr(m, 'fk_student', None)
            sb = getattr(m, 'fk_student_batch', None)
            spec = (
                getattr(getattr(sb, 'fk_batch', None), 'fk_specialization', None)
                or getattr(stu, 'fk_coordinations_specialization', None)
            )
            snapshot.append({
                'student_id': m.fk_student_id,
                'student_batch_id': m.fk_student_batch_id,
                'full_name_ar': (stu.full_name_ar if stu and stu.full_name_ar else f'طالب #{m.fk_student_id}'),
                'academic_no': (
                    (sb.academic_no if sb and sb.academic_no else None)
                    or (stu.academice_no if stu and stu.academice_no else str(m.fk_student_id))
                ),
                'section_id': (spec.fk_section_id if spec and spec.fk_section_id else team.fk_section_id),
                'specialization_id': spec.id if spec else None,
                'is_representative': m.is_representative,
            })
        return snapshot

    @classmethod
    @transaction.atomic
    def create_proposal(
        cls,
        *,
        team: ProjectTeam,
        title: str,
        actor_user=None,
        request=None,
    ) -> StudentProposal:
        """
        QA-005 / WF12 / BR25:
        إنشاء سجل خطة مشروع جديدة لفريق بعد التحقق الكامل من:
        - وجود الفريق وعدم حذفه.
        - أن الطالب ينتمي للفريق وأنه ممثل الفريق النشط (لغير المركزيين).
        - أن حالة الفريق تسمح بإنشاء خطة مشروع (ليس FORMING أو REJECTED أو ARCHIVED أو COMPLETED).
        - عدم وجود خطة مشروع نشطة أخرى لنفس الفريق وحماية علاقة OneToOne.
        """
        if not team:
            raise ValidationException('يجب تحديد الفريق المرتبط بخطة المشروع.')

        team = ProjectTeam.objects.select_for_update().filter(
            pk=team.pk, is_deleted=False
        ).select_related('fk_project').first()
        if not team:
            raise ValidationException('الفريق المحدد غير موجود أو تم حذفه.')

        if not SettingsService.is_proposal_submission_open(branch_id=team.fk_branch_id):
            raise ValidationException('باب استقبال خطط المشاريع مغلق حالياً وفق إعدادات المنظومة.')

        if actor_user and not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_team_representative(actor_user, team)

        if team.status == TeamStatusChoices.FORMING:
            raise ValidationException(
                'لا يمكن إنشاء خطة المشروع بينما الفريق لا يزال قيد التشكيل (FORMING)؛ يجب رفع الفريق للاعتماد أولاً (BR25).'
            )
        if team.status in (
            TeamStatusChoices.REJECTED,
            TeamStatusChoices.ARCHIVED,
            TeamStatusChoices.COMPLETED,
        ):
            raise ValidationException(
                f'لا يمكن إنشاء خطة مشروع لفريق في حالة ({team.get_status_display()}).'
            )

        clean_title = (title or '').strip()
        if not clean_title:
            raise ValidationException('يجب إدخال عنوان خطة المشروع.')

        existing_active = StudentProposal.objects.filter(fk_team=team, is_deleted=False).first()
        if existing_active:
            raise ValidationException('توجد خطة مشروع مسجلة بالفعل لهذا الفريق ولا يمكن إنشاء خطة مكررة.')

        # حماية علاقة OneToOne في حال وجود سجل محذوف ناعماً سابقاً
        all_mgr = getattr(StudentProposal.objects, 'all_objects', None)
        soft_deleted = (
            all_mgr().filter(fk_team=team, is_deleted=True).first()
            if callable(all_mgr)
            else StudentProposal.objects.filter(fk_team=team, is_deleted=True).first()
        )
        if soft_deleted:
            soft_deleted.is_deleted = False
            soft_deleted.title = clean_title
            soft_deleted.status = ProposalStatusChoices.NOT_SUBMITTED
            soft_deleted.current_version = 0
            soft_deleted.save(update_fields=['is_deleted', 'title', 'status', 'current_version'])
            proposal = soft_deleted
        else:
            proposal = StudentProposal.objects.create(
                fk_team=team,
                title=clean_title,
                status=ProposalStatusChoices.NOT_SUBMITTED,
                current_version=0,
            )

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_PROPOSAL',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            new_values={'team_id': team.id, 'title': proposal.title, 'status': proposal.status},
            reason='إنشاء سجل خطة مشروع للفريق',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return proposal

    @classmethod
    def normalize_technologies(cls, raw_value) -> List[str]:
        """تطبيع حقل technologies القادم من JSON أو multipart/form-data إلى قائمة نصوص نظيفة."""
        if not raw_value:
            return []
        if isinstance(raw_value, list):
            return [str(x).strip() for x in raw_value if str(x).strip()]
        if isinstance(raw_value, str):
            text = raw_value.strip()
            if not text:
                return []
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return [str(x).strip() for x in parsed if str(x).strip()]
            except (ValueError, TypeError):
                pass
            return [part.strip() for part in text.split(',') if part.strip()]
        return []

    @classmethod
    @transaction.atomic
    def create_proposal_with_initial_version(
        cls,
        *,
        team: ProjectTeam,
        title: str,
        version_data: dict,
        submitted_by_student_id: Optional[int] = None,
        actor_user=None,
        request=None,
    ):
        """
        WF12–WF13 / QA-016:
        إنشاء سجل خطة المشروع ورفع النسخة الأولى (v1 PDF) داخل معاملة ذرية واحدة؛
        إذا فشل التحقق من الملف أو أي شرط عمل يتم التراجع الكامل دون ترك خطة مشروع يتيمة.
        """
        proposal = cls.create_proposal(
            team=team,
            title=title,
            actor_user=actor_user,
            request=request,
        )
        version = cls.submit_proposal_version(
            proposal=proposal,
            version_data=version_data,
            submitted_by_student_id=submitted_by_student_id,
            actor_user=actor_user,
            request=request,
        )
        proposal.refresh_from_db()
        return proposal, version

    @classmethod
    @transaction.atomic
    def submit_proposal_version(
        cls,
        proposal: StudentProposal,
        version_data: dict,
        submitted_by_student_id: Optional[int] = None,
        actor_user=None,
        request=None,
    ) -> ProposalVersion:
        """
        WF12, WF16, BR25–BR29:
        تقديم نسخة جديدة (v1, v2, ...) من خطة المشروع.
        - يتحقق من أن مقدم النسخة هو ممثل الفريق النشط (BR25).
        - يمنع الرفع إذا كان الفريق لا يزال في حالة FORMING أو REJECTED أو ARCHIVED.
        - إذا كان الفريق في PENDING_SECTION أو PENDING_APPROVAL تدخل خطة المشروع في WAITING_TEAM_APPROVAL.
        - إذا كان الفريق APPROVED أو IN_PROGRESS تدخل خطة المشروع مباشرة في PENDING_SUPERVISOR_REVIEW.
        """
        proposal = StudentProposal.objects.select_for_update().select_related('fk_team__fk_project').get(pk=proposal.pk)
        team = ProjectTeam.objects.select_for_update().get(pk=proposal.fk_team_id)

        # التحقق من هوية ممثل الفريق النشط
        if actor_user and not GPMSAccessControl.is_central_actor(actor_user):
            rep_student_id = GPMSAccessControl.require_team_representative(actor_user, team)
            submitted_by_student_id = rep_student_id
        else:
            rep_member = team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_representative=True,
                is_deleted=False,
            ).first()
            if not rep_member:
                raise ValidationException('لا يوجد ممثل نشط للفريق لتقديم خطة المشروع.')
            if submitted_by_student_id and int(submitted_by_student_id) != rep_member.fk_student_id:
                raise PermissionDenied('تقديم نسخ خطة المشروع محصور بممثل الفريق النشط فقط (BR25).')
            submitted_by_student_id = rep_member.fk_student_id

        # BR25: لا يُسمح بتقديم خطة المشروع أثناء التشكيل الأولي قبل رفع الفريق للاعتماد
        if team.status == TeamStatusChoices.FORMING:
            raise ValidationException(
                'لا يمكن رفع خطة المشروع بينما الفريق لا يزال قيد التشكيل (FORMING)؛ يجب رفع الفريق للاعتماد أولاً (BR25).'
            )
        if team.status in (TeamStatusChoices.REJECTED, TeamStatusChoices.ARCHIVED, TeamStatusChoices.COMPLETED):
            raise ValidationException(
                f'لا يمكن تقديم نسخة خطة مشروع لفريق في حالة ({team.get_status_display()}).'
            )

        # BR28: التحقق من أن حالة خطة المشروع تسمح بتقديم نسخة جديدة
        allowed_proposal_statuses = {
            ProposalStatusChoices.NOT_SUBMITTED,
            ProposalStatusChoices.CHANGES_REQUESTED,
            ProposalStatusChoices.WAITING_TEAM_APPROVAL,
        }
        if proposal.status not in allowed_proposal_statuses:
            raise ValidationException(
                f'لا يمكن تقديم نسخة جديدة في الحالة الحالية لخطة المشروع ({proposal.get_status_display()})؛ '
                f'يُسمح بالرفع فقط عند التقديم الأول أو عند طلب تعديلات (BR28).'
            )

        # QA-014: التحقق من فتح باب استقبال خطط المشاريع
        if not SettingsService.is_proposal_submission_open(branch_id=team.fk_branch_id):
            raise ValidationException('باب استقبال خطط المشاريع مغلق حالياً وفق إعدادات المنظومة.')

        # BR27: التحقق الصارم من ملف PDF
        uploaded_file = version_data.get('file')
        cls.validate_pdf_file(uploaded_file, branch_id=team.fk_branch_id)

        # حساب رقم النسخة الآمن حتى بعد استعادة بروبوزل محذوف ناعماً لتجنب IntegrityError
        all_ver_mgr = getattr(ProposalVersion.objects, 'all_objects', None)
        ver_qs = (
            all_ver_mgr().filter(fk_proposal=proposal)
            if callable(all_ver_mgr)
            else ProposalVersion.objects.filter(fk_proposal=proposal)
        )
        max_existing_ver = ver_qs.aggregate(m=Max('version_number'))['m'] or 0
        next_version = max(proposal.current_version or 0, max_existing_ver) + 1
        version = ProposalVersion.objects.create(
            fk_proposal=proposal,
            version_number=next_version,
            fk_submitted_by_id=int(submitted_by_student_id),
            file=uploaded_file,
            problem_statement=version_data.get('problem_statement') or 'انظر ملف خطة المشروع المرفق',
            proposed_solution=version_data.get('proposed_solution') or 'انظر ملف خطة المشروع المرفق',
            methodology=version_data.get('methodology') or 'انظر ملف خطة المشروع المرفق',
            technologies=cls.normalize_technologies(version_data.get('technologies', [])),
            work_plan=version_data.get('work_plan', ''),
            team_snapshot=cls.build_team_snapshot(team),
        )

        old_status = proposal.status
        proposal.current_version = next_version
        if team.status in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            proposal.status = ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW
        else:
            proposal.status = ProposalStatusChoices.WAITING_TEAM_APPROVAL
        proposal.save()

        AuditService.log(
            actor_user=actor_user,
            actor_user_id=actor_user.id if actor_user else int(submitted_by_student_id),
            action='SUBMIT_PROPOSAL_VERSION',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status, 'version': next_version - 1},
            new_values={'status': proposal.status, 'version': next_version, 'version_id': version.id},
            reason=f'تقديم النسخة v{next_version} من خطة المشروع',
            branch_id=team.fk_branch_id,
            request=request,
        )
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        if sup_uid:
            NotificationService.notify(
                recipients=[sup_uid],
                title_ar=f'تم رفع نسخة خطة المشروع v{next_version}',
                title_en=f'Proposal Version v{next_version} Submitted',
                body_ar=f'قام الفريق #{team.id} برفع النسخة v{next_version} من خطة المشروع ({proposal.title}) للمراجعة.',
                body_en=f'Team #{team.id} submitted version v{next_version} of proposal "{proposal.title}".',
                category=NotificationCategoryChoices.PROPOSAL,
                severity=NotificationSeverityChoices.INFO,
                action_route='gpms-proposals',
                entity_type='StudentProposal',
                entity_id=proposal.id,
            )
        return version

    @classmethod
    @transaction.atomic
    def supervisor_review(
        cls,
        proposal: StudentProposal,
        version: ProposalVersion,
        reviewer_employee_id: Optional[int],
        decision: int,
        score=None,
        criterion_scores: dict = None,
        review_notes: str = '',
        criteria_set_id: int = None,
        actor_user=None,
        request=None,
    ) -> ProposalReview:
        """
        WF14 & BR26–BR29:
        مراجعة المشرف الأكاديمي المعين على الفريق لأحدث نسخة من خطة المشروع.
        """
        proposal = StudentProposal.objects.select_for_update().select_related('fk_team').get(pk=proposal.pk)
        team = ProjectTeam.objects.select_for_update().get(pk=proposal.fk_team_id)

        if team.status not in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            raise ValidationException('لا يمكن للمشرف مراجعة خطة المشروع قبل اعتماد الفريق وتعيين المشرف رسمياً (BR26).')

        if proposal.status != ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW:
            raise ValidationException(
                f'خطة المشروع ليست في حالة انتظار مراجعة المشرف (الحالة الحالية: {proposal.get_status_display()}).'
            )

        if version.fk_proposal_id != proposal.id or version.version_number != proposal.current_version:
            raise ValidationException(
                f'المراجعة يجب أن تتم حصراً على أحدث نسخة مرفوعة (v{proposal.current_version}).'
            )

        # التحقق من أن المراجع هو المشرف الأكاديمي المعين على الفريق فعلياً
        if actor_user and not GPMSAccessControl.is_central_actor(actor_user):
            resolved_emp_id = GPMSAccessControl.require_assigned_supervisor(actor_user, team)
        else:
            resolved_emp_id = int(reviewer_employee_id or team.fk_supervisor_employee_id or 0)
            if not team.fk_supervisor_employee_id or resolved_emp_id != team.fk_supervisor_employee_id:
                raise PermissionDenied('المراجع المحدد ليس هو المشرف الأكاديمي المعين على هذا الفريق.')

        decision = int(decision)
        if decision in (DecisionChoices.CHANGES_REQUESTED, DecisionChoices.REJECTED):
            if not review_notes or not str(review_notes).strip():
                raise ValidationException('يجب إدخال ملاحظات المراجعة عند طلب التعديلات أو الرفض.')

        cset = None
        if criteria_set_id:
            cset = CriteriaSet.objects.prefetch_related('criteria').filter(
                pk=criteria_set_id, is_deleted=False
            ).first()
            if not cset or not cset.is_published:
                raise ValidationException('مجموعة المعايير المختارة غير منشورة أو غير موجودة (BR30).')

        # التحقق من criterion_scores واحتساب الدرجة الموزونة عند تمرير مجموعة معايير منشورة
        normalized_criterion_scores = criterion_scores or {}
        if cset and normalized_criterion_scores:
            active_criteria = [c for c in cset.criteria.all() if not c.is_deleted]
            by_id = {c.id: c for c in active_criteria}
            by_id_str = {str(c.id): c for c in active_criteria}
            by_name = {c.name_ar.strip(): c for c in active_criteria if c.name_ar}

            entries = []
            if isinstance(normalized_criterion_scores, dict):
                for k, v in normalized_criterion_scores.items():
                    entries.append((k, v))
            elif isinstance(normalized_criterion_scores, list):
                for item in normalized_criterion_scores:
                    if not isinstance(item, dict):
                        raise ValidationException('تنسيق درجات المعايير غير صالح.')
                    key = item.get('criterion_id') or item.get('id') or item.get('name_ar')
                    entries.append((key, item.get('score')))
            else:
                raise ValidationException('تنسيق درجات المعايير غير صالح.')

            weighted_total = Decimal('0.00')
            seen_criteria_ids = set()
            for raw_key, raw_val in entries:
                crit = by_id.get(raw_key) or by_id_str.get(str(raw_key)) or by_name.get(str(raw_key).strip())
                if not crit:
                    raise ValidationException(f'المعيار ({raw_key}) غير موجود ضمن مجموعة المعايير المحددة.')
                if crit.id in seen_criteria_ids:
                    raise ValidationException(f'تم تكرار درجة المعيار ({crit.name_ar}).')
                try:
                    c_score = Decimal(str(raw_val))
                except (InvalidOperation, TypeError, ValueError):
                    raise ValidationException(f'درجة المعيار ({crit.name_ar}) غير صالحة.')
                if c_score < Decimal('0') or c_score > Decimal('100'):
                    raise ValidationException(f'درجة المعيار ({crit.name_ar}) يجب أن تكون بين 0 و 100.')
                seen_criteria_ids.add(crit.id)
                weighted_total += (c_score * crit.weight) / Decimal('100')

            score = weighted_total.quantize(Decimal('0.01'))

        # التحقق من حدود الدرجة (0..100) في جميع المراجعات وإلزاميتها عند الاعتماد
        num_score = None
        if score is not None and str(score).strip() != '':
            try:
                num_score = Decimal(str(score))
            except (InvalidOperation, TypeError, ValueError):
                raise ValidationException('درجة تقييم خطة المشروع غير صالحة.')
            if num_score < Decimal('0') or num_score > Decimal('100'):
                raise ValidationException('درجة تقييم خطة المشروع يجب أن تكون بين 0 و 100.')
        elif decision == DecisionChoices.APPROVED:
            raise ValidationException('يجب إدخال درجة تقييم خطة المشروع (0 إلى 100) عند الموافقة.')

        if decision == DecisionChoices.APPROVED and num_score is not None:
            passing_score = SettingsService.get_evaluation_passing_score(branch_id=team.fk_branch_id)
            if num_score < passing_score:
                raise ValidationException(
                    f'لا يمكن اعتماد خطة المشروع بدرجة ({num_score}) أقل من درجة النجاح المعتمدة ({passing_score}) وفق إعدادات المنظومة.'
                )

        review = ProposalReview.objects.create(
            fk_version=version,
            fk_criteria_set_id=criteria_set_id,
            fk_reviewer_employee_id=resolved_emp_id,
            decision=decision,
            score=num_score,
            criterion_scores=normalized_criterion_scores,
            review_notes=review_notes or '',
        )

        old_status = proposal.status
        if decision == DecisionChoices.APPROVED:
            proposal.status = ProposalStatusChoices.PENDING_HEAD_DECISION
        elif decision == DecisionChoices.CHANGES_REQUESTED:
            proposal.status = ProposalStatusChoices.CHANGES_REQUESTED
        elif decision == DecisionChoices.REJECTED:
            proposal.status = ProposalStatusChoices.REJECTED
        else:
            raise ValidationException('قرار مراجعة المشرف غير صالح.')

        proposal.save()

        AuditService.log(
            actor_user=actor_user,
            actor_user_id=actor_user.id if actor_user else resolved_emp_id,
            action='SUPERVISOR_PROPOSAL_REVIEW',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status},
            new_values={'status': proposal.status, 'decision': decision, 'version': version.version_number},
            reason=review_notes,
            branch_id=team.fk_branch_id,
            request=request,
        )
        member_uids = NotificationService.get_team_member_user_ids(team)
        chair_uids = (
            NotificationService.get_branch_chairs_and_admins_user_ids(
                branch_id=team.fk_branch_id, section_id=team.fk_section_id
            )
            if decision == DecisionChoices.APPROVED
            else []
        )
        NotificationService.notify(
            recipients=member_uids + chair_uids,
            title_ar=f'مراجعة المشرف لخطة المشروع v{version.version_number}',
            title_en=f'Supervisor Reviewed Proposal v{version.version_number}',
            body_ar=f'أصدر المشرف قراره على النسخة v{version.version_number} من خطة المشروع ({proposal.title}): {proposal.get_status_display()}.',
            body_en=f'Supervisor reviewed version v{version.version_number} of "{proposal.title}".',
            category=NotificationCategoryChoices.PROPOSAL,
            severity=(
                NotificationSeverityChoices.SUCCESS
                if decision == DecisionChoices.APPROVED
                else NotificationSeverityChoices.WARNING
            ),
            action_route='gpms-proposals',
            entity_type='StudentProposal',
            entity_id=proposal.id,
        )
        return review

    @classmethod
    @transaction.atomic
    def chair_decision(
        cls,
        proposal: StudentProposal,
        version: ProposalVersion,
        actor_user_id: int,
        decision: int,
        reason: str = '',
        actor_user=None,
        request=None,
    ) -> ProposalChairDecision:
        """
        WF15 & BR28–BR29:
        قرار رئيس القسم العلمي المسؤول على خطة المشروع بعد موافقة المشرف الأكاديمي على نفس النسخة.
        - عند APPROVED: تتحول خطة المشروع إلى FINAL_APPROVED ويتحول الفريق إلى IN_PROGRESS.
        - عند CHANGES_REQUESTED: تتحول خطة المشروع إلى CHANGES_REQUESTED وتعود النسخة الجديدة للمشرف أولاً (BR29).
        - عند REJECTED: تتحول خطة المشروع إلى REJECTED.
        """
        from OpenSoftCoreV41.usermanager.models.User import User

        user = actor_user or User.objects.filter(id=actor_user_id).first()
        proposal = StudentProposal.objects.select_for_update().select_related('fk_team').get(pk=proposal.pk)
        team = ProjectTeam.objects.select_for_update().get(pk=proposal.fk_team_id)

        if user and not GPMSAccessControl.is_central_actor(user):
            GPMSAccessControl.require_department_head_for_section(
                user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

        require_sup = SettingsService.require_supervisor_approval(branch_id=team.fk_branch_id)
        allowed_chair_statuses = (
            {ProposalStatusChoices.PENDING_HEAD_DECISION}
            if require_sup
            else {ProposalStatusChoices.PENDING_HEAD_DECISION, ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW}
        )
        if proposal.status not in allowed_chair_statuses:
            raise ValidationException(
                f'خطة المشروع ليست في حالة انتظار قرار رئيس القسم (الحالة الحالية: {proposal.get_status_display()}).'
            )

        if version.fk_proposal_id != proposal.id or version.version_number != proposal.current_version:
            raise ValidationException(
                f'قرار رئيس القسم يجب أن يصدر على أحدث نسخة (v{proposal.current_version}).'
            )

        # BR29: التحقق من أن المشرف الأكاديمي وافق فعلياً على هذه النسخة بالتحديد (حسب إعداد REQUIRE_SUPERVISOR_APPROVAL)
        if require_sup:
            sup_approved = ProposalReview.objects.filter(
                fk_version=version,
                decision=DecisionChoices.APPROVED,
                is_deleted=False,
            ).exists()
            if not sup_approved:
                raise ValidationException(
                    f'لا يمكن لرئيس القسم اعتماد النسخة (v{version.version_number}) قبل موافقة المشرف الأكاديمي عليها (BR29).'
                )

        decision = int(decision)
        if decision in (DecisionChoices.CHANGES_REQUESTED, DecisionChoices.REJECTED):
            if not reason or not str(reason).strip():
                raise ValidationException('يجب كتابة سبب طلب التعديلات أو الرفض النهائي.')

        chair_dec = ProposalChairDecision.objects.create(
            fk_proposal=proposal,
            fk_version=version,
            fk_actor_id=actor_user_id,
            decision=decision,
            reason=reason or '',
        )

        old_status = proposal.status
        if decision == DecisionChoices.APPROVED:
            proposal.status = ProposalStatusChoices.FINAL_APPROVED
            if team.status == TeamStatusChoices.APPROVED:
                team.status = TeamStatusChoices.IN_PROGRESS
                team.version = (team.version or 1) + 1
                team.save(update_fields=['status', 'version'])
        elif decision == DecisionChoices.CHANGES_REQUESTED:
            proposal.status = ProposalStatusChoices.CHANGES_REQUESTED
        elif decision == DecisionChoices.REJECTED:
            proposal.status = ProposalStatusChoices.REJECTED
        else:
            raise ValidationException('قرار رئيس القسم غير صالح.')

        proposal.save()

        AuditService.log(
            actor_user=user,
            actor_user_id=actor_user_id,
            action='CHAIR_PROPOSAL_DECISION',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status},
            new_values={
                'status': proposal.status,
                'team_status': team.status,
                'decision': decision,
                'version': version.version_number,
            },
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        member_uids = NotificationService.get_team_member_user_ids(team)
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        NotificationService.notify(
            recipients=member_uids + ([sup_uid] if sup_uid else []),
            title_ar=f'قرار رئيس القسم بشأن خطة المشروع ({proposal.title})',
            title_en=f'Department Chair Decision on Proposal',
            body_ar=f'صدر قرار رئيس القسم على النسخة v{version.version_number} من خطة المشروع: {proposal.get_status_display()}.',
            body_en=f'Department Chair issued decision on version v{version.version_number} of "{proposal.title}".',
            category=NotificationCategoryChoices.PROPOSAL,
            severity=(
                NotificationSeverityChoices.SUCCESS
                if decision == DecisionChoices.APPROVED
                else NotificationSeverityChoices.WARNING
            ),
            action_route='gpms-proposals',
            entity_type='StudentProposal',
            entity_id=proposal.id,
        )
        return chair_dec

    @classmethod
    @transaction.atomic
    def reopen_rejected_proposal(
        cls,
        *,
        proposal: StudentProposal,
        actor_user,
        reason: str,
        request=None,
    ) -> StudentProposal:
        """
        D-16: إعادة فتح خطة مشروع مرفوضة (REJECTED -> CHANGES_REQUESTED) بقرار مبرر من رئيس القسم أو المنسق المركزي
        للسماح للفريق بتقديم نسخة مصححة جديدة تمر عبر المشرف.
        """
        if not reason or not str(reason).strip():
            raise ValidationException('يجب إدخال مبرر أكاديمي لإعادة فتح خطة المشروع المرفوضة.')

        proposal = StudentProposal.objects.select_for_update().select_related('fk_team').get(pk=proposal.pk)
        team = proposal.fk_team

        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

        if team.status not in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            raise ValidationException(
                f'لا يمكن إعادة فتح خطة المشروع لأن حالة الفريق ({team.get_status_display()}) لا تسمح بذلك.'
            )

        if proposal.status != ProposalStatusChoices.REJECTED:
            raise ValidationException('إعادة الفتح متاحة فقط لخطط المشاريع المرفوضة (REJECTED).')

        if not SettingsService.allow_chair_reopen_rejected(branch_id=team.fk_branch_id):
            raise ValidationException('سياسة المنظومة الحالية لا تسمح بإعادة فتح خطة المشروع المرفوضة.')

        old_status = proposal.status
        proposal.status = ProposalStatusChoices.CHANGES_REQUESTED
        proposal.save(update_fields=['status'])

        AuditService.log(
            actor_user=actor_user,
            action='REOPEN_REJECTED_PROPOSAL',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status},
            new_values={'status': proposal.status},
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        member_uids = NotificationService.get_team_member_user_ids(team)
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        NotificationService.notify(
            recipients=member_uids + ([sup_uid] if sup_uid else []),
            title_ar='إعادة فتح خطة المشروع للتعديل',
            title_en='Rejected Proposal Reopened',
            body_ar=f'تمت إعادة فتح خطة المشروع ({proposal.title}) لتقديم نسخة مصححة. السبب: {reason}',
            body_en=f'Proposal "{proposal.title}" has been reopened for revision.',
            category=NotificationCategoryChoices.PROPOSAL,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-proposals',
            entity_type='StudentProposal',
            entity_id=proposal.id,
        )
        return proposal
