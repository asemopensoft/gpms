"""
gpms/services/evaluation_service.py
P1: خدمة حل أولوية معايير التقييم متعددة الكليات

منطق الأولوية (من الأعلى تخصصاً إلى الأعم):
  1. فرع + نوع مخرج + مسار مشروع
  2. فرع + نوع مخرج
  3. نوع مخرج + مسار مشروع
  4. نوع مخرج فقط
  5. فرع فقط (global للفرع)
  6. عام (فرع=None، نوع مخرج=None)
"""
from __future__ import annotations
from typing import Optional
from gpms.models import CriteriaSet


class EvaluationService:
    """خدمة حل معايير التقييم ومعالجتها"""

    @staticmethod
    def resolve_criteria_set(
        output_type_id: Optional[int] = None,
        branch_id: Optional[int] = None,
        track_id: Optional[int] = None,
    ) -> Optional[CriteriaSet]:
        """
        يحل أفضل CriteriaSet منشور يتناسب مع السياق المُعطى.

        الأولوية:
          1. fk_branch + fk_output_type + fk_track
          2. fk_branch + fk_output_type
          3. fk_output_type + fk_track
          4. fk_output_type
          5. fk_branch (عام للفرع)
          6. عام كامل (None, None, None)

        المعاملات:
          output_type_id: معرف نوع مخرج المشروع
          branch_id:      معرف الكلية/الفرع من common.Organization
          track_id:       معرف مسار المشروع (ProjectTrack)

        يُرجع:
          CriteriaSet الأنسب أو None إن لم يوجد أي منشور
        """
        qs = CriteriaSet.objects.filter(is_deleted=False, is_published=True)

        # Priority 1: Branch + OutputType + Track (most specific)
        if branch_id and output_type_id and track_id:
            result = qs.filter(
                fk_branch_id=branch_id,
                fk_output_type_id=output_type_id,
                fk_track_id=track_id,
            ).order_by('-id').first()
            if result:
                return result

        # Priority 2: Branch + OutputType
        if branch_id and output_type_id:
            result = qs.filter(
                fk_branch_id=branch_id,
                fk_output_type_id=output_type_id,
                fk_track_id__isnull=True,
            ).order_by('-id').first()
            if result:
                return result

        # Priority 3: OutputType + Track
        if output_type_id and track_id:
            result = qs.filter(
                fk_branch_id__isnull=True,
                fk_output_type_id=output_type_id,
                fk_track_id=track_id,
            ).order_by('-id').first()
            if result:
                return result

        # Priority 4: OutputType only
        if output_type_id:
            result = qs.filter(
                fk_branch_id__isnull=True,
                fk_output_type_id=output_type_id,
                fk_track_id__isnull=True,
            ).order_by('-id').first()
            if result:
                return result

        # Priority 5: Branch-wide global
        if branch_id:
            result = qs.filter(
                fk_branch_id=branch_id,
                fk_output_type_id__isnull=True,
                fk_track_id__isnull=True,
            ).order_by('-id').first()
            if result:
                return result

        # Priority 6: Universal global (all None)
        result = qs.filter(
            fk_branch_id__isnull=True,
            fk_output_type_id__isnull=True,
            fk_track_id__isnull=True,
        ).order_by('-id').first()
        return result

    @staticmethod
    def resolve_criteria_set_dict(
        output_type_id: Optional[int] = None,
        branch_id: Optional[int] = None,
        track_id: Optional[int] = None,
    ) -> dict:
        """
        نفس resolve_criteria_set لكن يُرجع dict جاهز للـ API مع معلومات الحل.
        """
        result = EvaluationService.resolve_criteria_set(
            output_type_id=output_type_id,
            branch_id=branch_id,
            track_id=track_id,
        )
        if not result:
            return {
                'found': False,
                'criteria_set': None,
                'resolution_level': None,
                'message': 'لا توجد مجموعة معايير منشورة تتوافق مع هذا السياق.',
            }

        # Determine resolution level for transparency
        level = 'global'
        if result.fk_branch_id and result.fk_output_type_id and result.fk_track_id:
            level = 'branch+output_type+track'
        elif result.fk_branch_id and result.fk_output_type_id:
            level = 'branch+output_type'
        elif result.fk_output_type_id and result.fk_track_id:
            level = 'output_type+track'
        elif result.fk_output_type_id:
            level = 'output_type'
        elif result.fk_branch_id:
            level = 'branch'

        from gpms.serializers import CriteriaSetSerializer
        return {
            'found': True,
            'criteria_set': CriteriaSetSerializer(result).data,
            'resolution_level': level,
            'message': f'تم حل مجموعة المعايير بمستوى: {level}',
        }

