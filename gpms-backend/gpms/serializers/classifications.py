"""gpms/serializers/classifications.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag


class OutputTypeSerializer(GPMSBaseSerializer):
    class Meta:
        model = OutputType
        fields = '__all__'


class ProjectTrackSerializer(GPMSBaseSerializer):
    ums_specialization_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProjectTrack
        fields = '__all__'

    def get_ums_specialization_name(self, obj):
        if obj.fk_ums_specialization_id and getattr(obj, 'fk_ums_specialization', None):
            return obj.fk_ums_specialization.name_ar
        return ''


class DifficultyLevelSerializer(GPMSBaseSerializer):
    class Meta:
        model = DifficultyLevel
        fields = '__all__'


class TargetSectorSerializer(GPMSBaseSerializer):
    class Meta:
        model = TargetSector
        fields = '__all__'


class TagSerializer(GPMSBaseSerializer):
    class Meta:
        model = Tag
        fields = '__all__'
