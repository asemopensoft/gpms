"""gpms/serializers/classifications_ext.py — P3: Serializer لتخصصات المسارات"""
from rest_framework import serializers
from gpms.models import ProjectTrackSpecialization


class ProjectTrackSpecializationSerializer(serializers.ModelSerializer):
    track_name = serializers.CharField(source='fk_track.name_ar', read_only=True, default='')

    class Meta:
        model = ProjectTrackSpecialization
        fields = '__all__'

    def validate(self, data):
        track = data.get('fk_track') or getattr(self.instance, 'fk_track', None)
        spec_id = data.get('fk_ums_specialization_id') or getattr(
            self.instance, 'fk_ums_specialization_id', None
        )
        if track and spec_id:
            qs = ProjectTrackSpecialization.objects.filter(
                fk_track=track, fk_ums_specialization_id=spec_id
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    'هذا التخصص مرتبط بهذا المسار بالفعل.'
                )
        return data
