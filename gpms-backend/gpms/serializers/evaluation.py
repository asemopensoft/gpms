"""gpms/serializers/evaluation.py"""
from decimal import Decimal
from django.db.models import Sum
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import JourneyStep, CriteriaSet, SelectionCriterion


class JourneyStepSerializer(GPMSBaseSerializer):
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='')

    class Meta:
        model = JourneyStep
        fields = '__all__'


class SelectionCriterionSerializer(GPMSBaseSerializer):
    criteria_set_name = serializers.CharField(source='fk_set.name_ar', read_only=True, default='')

    class Meta:
        model = SelectionCriterion
        fields = '__all__'

    def validate(self, data):
        cset = data.get('fk_set') or getattr(self.instance, 'fk_set', None)
        weight = data.get('weight', getattr(self.instance, 'weight', Decimal('0.00')))
        if weight is not None and (Decimal(str(weight)) <= Decimal('0.00') or Decimal(str(weight)) > Decimal('100.00')):
            raise serializers.ValidationError({'weight': 'وزن المعيار يجب أن يكون أكبر من 0 ولا يتجاوز 100%.'})

        if cset:
            other_qs = cset.criteria.filter(is_deleted=False)
            if self.instance and self.instance.pk:
                other_qs = other_qs.exclude(pk=self.instance.pk)
            other_total = Decimal(str(other_qs.aggregate(total=Sum('weight'))['total'] or 0))
            new_total = (other_total + Decimal(str(weight))).quantize(Decimal('0.01'))
            if new_total > Decimal('100.00'):
                raise serializers.ValidationError({
                    'weight': f'إضافة هذا الوزن تجعل مجموع أوزان المجموعة ({new_total}%) يتجاوز 100% (BR30).'
                })
            if cset.is_published and new_total != Decimal('100.00'):
                raise serializers.ValidationError({
                    'weight': f'مجموعة المعايير منشورة حالياً؛ يجب أن يبقى مجموع الأوزان مساوياً لـ 100% تماماً (المجموع بعد التعديل: {new_total}%) (BR30).'
                })
        return data


class CriteriaSetSerializer(GPMSBaseSerializer):
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='')
    total_weight = serializers.SerializerMethodField(read_only=True)
    criteria = SelectionCriterionSerializer(many=True, read_only=True)

    class Meta:
        model = CriteriaSet
        fields = '__all__'
        read_only_fields = ['is_published']

    def get_total_weight(self, obj):
        """QA-020: حساب مجموع الأوزان من العلاقة المحملة مسبقاً دون استعلام SUM() إضافي لكل مجموعة."""
        total = sum(
            (c.weight for c in obj.criteria.all() if not c.is_deleted and c.weight is not None),
            Decimal('0.00'),
        )
        return f"{Decimal(str(total)).quantize(Decimal('0.01'))}"

    def validate(self, data):
        is_pub = data.get('is_published', getattr(self.instance, 'is_published', False))
        if is_pub:
            if not self.instance or not self.instance.pk:
                raise serializers.ValidationError({
                    'is_published': 'لا يمكن نشر مجموعة معايير جديدة قبل إضافة معاييرها واستيفاء وزن 100% (BR30).'
                })
            total = self.instance.total_weight
            if total != Decimal('100.00'):
                raise serializers.ValidationError({
                    'is_published': f'مجموع أوزان المعايير يجب أن يساوي 100% تماماً قبل النشر (الحالي: {total}%) (BR30).'
                })
        return data
