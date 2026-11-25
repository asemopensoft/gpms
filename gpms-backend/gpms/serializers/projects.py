"""gpms/serializers/projects.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import (
    SuggestedProject,
    SuggestedProjectRevision,
    SuggestedProjectSpecialization,
    SuggestedProjectLevel,
    SuggestedProjectUniversity,
    ProjectTag,
    ProjectPublicationDecision,
    ExecutedProject,
)
from gpms.services import ProjectService, UMSIntegrationBridge


class SuggestedProjectRevisionSerializer(GPMSBaseSerializer):
    review_status_label = serializers.CharField(source='get_review_status_display', read_only=True)
    changed_by_name = serializers.SerializerMethodField(read_only=True)
    decided_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = SuggestedProjectRevision
        fields = '__all__'
        read_only_fields = [
            'revision_no', 'fk_changed_by', 'submitted_at',
            'review_status', 'fk_decided_by', 'decided_at',
        ]

    def get_changed_by_name(self, obj):
        if obj.fk_changed_by:
            return UMSIntegrationBridge.format_user_name(obj.fk_changed_by)
        return 'غير محدد'

    def get_decided_by_name(self, obj):
        if obj.fk_decided_by:
            return UMSIntegrationBridge.format_user_name(obj.fk_decided_by)
        return ''


class SuggestedProjectListSerializer(GPMSBaseSerializer):
    """قائمة مختصرة للمشاريع مع أسماء الكيانات المفهومة"""
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='')
    output_type_name_en = serializers.CharField(source='fk_output_type.name_en', read_only=True, default='')
    track_name = serializers.CharField(source='fk_track.name_ar', read_only=True, default='')
    track_name_en = serializers.CharField(source='fk_track.name_en', read_only=True, default='')
    difficulty_name = serializers.CharField(source='fk_difficulty.name_ar', read_only=True, default='')
    difficulty_name_en = serializers.CharField(source='fk_difficulty.name_en', read_only=True, default='')
    sector_name = serializers.CharField(source='fk_sector.name_ar', read_only=True, default='')
    sector_name_en = serializers.CharField(source='fk_sector.name_en', read_only=True, default='')
    status_label = serializers.CharField(source='get_publication_status_display', read_only=True)
    org_name = serializers.CharField(source='fk_created_by_org.name_ar', read_only=True, default='عام لجميع الجامعات')

    class Meta:
        model = SuggestedProject
        fields = [
            'id', 'number', 'title', 'fk_output_type', 'output_type_name', 'output_type_name_en',
            'fk_track', 'track_name', 'track_name_en', 'fk_difficulty', 'difficulty_name', 'difficulty_name_en',
            'fk_sector', 'sector_name', 'sector_name_en', 'min_team_size', 'max_team_size',
            'is_published', 'publication_status', 'status_label', 'current_revision',
            'is_all_specializations', 'is_all_levels', 'is_all_universities',
            'fk_created_by_org', 'org_name',
            'problem', 'description', 'suggested_tech', 'student_benefits', 'created_at',
        ]


class SuggestedProjectSerializer(GPMSBaseSerializer):
    """تفاصيل كاملة للمشروع مع حماية حقول الاعتماد والنشر من التلاعب المباشر"""
    specializations = serializers.SerializerMethodField(read_only=True)
    levels = serializers.SerializerMethodField(read_only=True)
    universities = serializers.SerializerMethodField(read_only=True)
    revisions = SuggestedProjectRevisionSerializer(many=True, read_only=True)
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='')
    output_type_name_en = serializers.CharField(source='fk_output_type.name_en', read_only=True, default='')
    track_name = serializers.CharField(source='fk_track.name_ar', read_only=True, default='')
    track_name_en = serializers.CharField(source='fk_track.name_en', read_only=True, default='')
    difficulty_name = serializers.CharField(source='fk_difficulty.name_ar', read_only=True, default='')
    difficulty_name_en = serializers.CharField(source='fk_difficulty.name_en', read_only=True, default='')
    sector_name = serializers.CharField(source='fk_sector.name_ar', read_only=True, default='')
    sector_name_en = serializers.CharField(source='fk_sector.name_en', read_only=True, default='')
    status_label = serializers.CharField(source='get_publication_status_display', read_only=True)
    org_name = serializers.CharField(source='fk_created_by_org.name_ar', read_only=True, default='عام لجميع الجامعات')
    pending_revision_created = serializers.SerializerMethodField(read_only=True)
    pending_revision_id = serializers.SerializerMethodField(read_only=True)

    # حقول اختيارية لربط النطاقات عند الإنشاء/التعديل
    specialization_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    level_numbers = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    university_branch_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )

    class Meta:
        model = SuggestedProject
        fields = '__all__'
        read_only_fields = [
            'is_published',
            'publication_status',
            'current_revision',
            'fk_created_by',
            'fk_approved_by',
            'approved_at',
        ]
        extra_kwargs = {
            'number': {'required': False},
        }

    def get_specializations(self, obj):
        rows = list(obj.specializations.filter(is_deleted=False).values('id', 'fk_specialization_id'))
        spec_ids = [r['fk_specialization_id'] for r in rows]
        specs_map = UMSIntegrationBridge.get_specializations_map(spec_ids)
        for r in rows:
            r['specialization_name'] = specs_map.get(r['fk_specialization_id'], {}).get('name_ar', f"تخصص #{r['fk_specialization_id']}")
        return rows

    def get_levels(self, obj):
        return list(obj.levels.filter(is_deleted=False).values('id', 'level_number'))

    def get_universities(self, obj):
        return list(obj.universities.filter(is_deleted=False).values('id', 'fk_branch_id', 'fk_branch__name_ar'))

    def get_pending_revision_created(self, obj):
        return bool(getattr(obj, '_pending_revision', None))

    def get_pending_revision_id(self, obj):
        rev = getattr(obj, '_pending_revision', None)
        return rev.id if rev else None

    def validate(self, data):
        from gpms.services import SettingsService
        request = self.context.get('request')
        branch_id = getattr(getattr(request, 'user', None), 'fk_organization_id', None) if request else None

        # يُترك توليد الرقم التسلسلي ذرياً داخل ProjectService.create_project لتفادي التصادم
        # إلا إذا استُخدم الـ serializer خارج الخدمة مباشرة
        if 'number' in data and not (data.get('number') or '').strip():
            data.pop('number', None)

        # التحقق الصريح من وجود التصنيفات الأساسية وعدم اختيار أول سجل عشوائياً
        fk_output_type = data.get('fk_output_type') or getattr(self.instance, 'fk_output_type', None)
        fk_track = data.get('fk_track') or getattr(self.instance, 'fk_track', None)
        if not fk_output_type:
            raise serializers.ValidationError({'fk_output_type': 'يجب تحديد نوع المخرج للمشروع.'})
        if not fk_track:
            raise serializers.ValidationError({'fk_track': 'يجب تحديد المسار الإرشادي للمشروع.'})

        default_min = max(2, SettingsService.get_min_team_members_limit(branch_id=branch_id))
        default_max = SettingsService.get_max_team_capacity_default(branch_id=branch_id)
        min_size = data.get('min_team_size', getattr(self.instance, 'min_team_size', default_min))
        max_size = data.get('max_team_size', getattr(self.instance, 'max_team_size', default_max))
        if min_size > max_size:
            raise serializers.ValidationError({
                'min_team_size': 'الحد الأدنى لا يمكن أن يتجاوز الحد الأقصى للفريق.'
            })

        # BR05: التحقق من عدم تعارض السعة الجديدة مع الفرق النشطة القائمة وضوابط المنظومة
        ProjectService.validate_capacity_bounds(min_size, max_size, project=self.instance, branch_id=branch_id)
        return data


class ProjectPublicationDecisionSerializer(GPMSBaseSerializer):
    decision_label = serializers.CharField(source='get_decision_display', read_only=True)
    actor_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProjectPublicationDecision
        fields = '__all__'
        read_only_fields = ['fk_project', 'fk_actor', 'decision', 'reason']

    def get_actor_name(self, obj):
        if obj.fk_actor:
            return UMSIntegrationBridge.format_user_name(obj.fk_actor)
        return 'الإدارة المركزية'


class ExecutedProjectSerializer(GPMSBaseSerializer):
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='')
    academic_year_name = serializers.SerializerMethodField(read_only=True)
    section_name = serializers.SerializerMethodField(read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    suggested_project_title = serializers.CharField(source='fk_suggested_project.title', read_only=True, default='')
    suggested_project_number = serializers.CharField(source='fk_suggested_project.number', read_only=True, default='')

    class Meta:
        model = ExecutedProject
        fields = '__all__'

    def get_academic_year_name(self, obj):
        return UMSIntegrationBridge.get_academic_year_label(obj.fk_academic_year_id)

    def get_section_name(self, obj):
        if obj.fk_section_id:
            sec_map = UMSIntegrationBridge.get_sections_map([obj.fk_section_id])
            return sec_map.get(obj.fk_section_id, {}).get('name_ar', f'القسم #{obj.fk_section_id}')
        return 'عام'

    def get_supervisor_name(self, obj):
        if obj.fk_supervisor_employee_id:
            emp = UMSIntegrationBridge.get_employee_by_id(obj.fk_supervisor_employee_id)
            if emp:
                return emp.full_name_ar
            return f'د. المشرف الأكاديمي (#{obj.fk_supervisor_employee_id})'
        return 'غير محدد'
