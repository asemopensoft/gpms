"""
gpms/migrations/0011_link_system_settings_view.py

ربط شاشة «إعدادات GPMS العامة» بالواجهة العربية المخصصة SystemSettingsView
بدلاً من جدول الـ CRUD العام، وتنظيف الأوصاف العربية للإعدادات.
"""
from django.db import migrations


ARABIC_DESCRIPTIONS = {
    'CURRENT_ACADEMIC_YEAR': 'السنة الأكاديمية والفصل الدراسي النشط حالياً',
    'CURRENT_ACADEMIC_YEAR_ID': 'السنة الأكاديمية المرجعية المعتمدة في نظام الجامعات',
    'PROPOSAL_SUBMISSION_OPEN': 'فتح أو إغلاق باب استقبال مقترحات المشاريع (البروبوزل) للطلاب',
    'MAX_TEAM_CAPACITY_DEFAULT': 'السعة الافتراضية لعدد أعضاء الفريق عند إنشاء مشروع مقترح جديد',
    'MAX_TEAM_MEMBERS_LIMIT': 'الحد الأقصى المطلق لعدد أعضاء الفريق الواحد وفق لائحة الكلية',
    'MIN_TEAM_MEMBERS_LIMIT': 'الحد الأدنى لعدد الطلاب المطلوب لتشكيل ورفع الفريق للاعتماد',
    'ALLOW_CROSS_SPECIALIZATION': 'السماح بتكوين فرق تضم طلاباً من تخصصات أكاديمية مختلفة',
    'REQUIRE_SUPERVISOR_APPROVAL': 'إلزامية موافقة المشرف الأكاديمي قبل رفع المقترح لرئيس القسم',
    'EVALUATION_PASSING_SCORE': 'الدرجة الدنيا المطلوبة للنجاح في تقييم مشروع التخرج',
    'PROPOSAL_MAX_FILE_SIZE_MB': 'الحد الأقصى المسموح به لحجم ملف البروبوزل بصيغة PDF بالميجابايت',
    'WITHDRAWAL_WINDOW_DAYS': 'المهلة الزمنية بالأيام المسموح خلالها بتقديم طلب انسحاب بعد اعتماد الفريق',
    'WITHDRAWAL_LOCK_PHASE_ORDER': 'رقم المرحلة في الخارطة السنوية التي يُقفل عندها الانسحاب من الفريق',
}


def link_system_settings_view(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    SystemSetting = apps.get_model('gpms', 'SystemSetting')

    sc = Screen.objects.filter(route='gpms-system-settings', fk_default_system_id=1).first()
    if sc:
        sc.component = 'SystemSettingsView'
        sc.name_ar = 'إعدادات وضوابط المنظومة'
        sc.save()

    for key, desc in ARABIC_DESCRIPTIONS.items():
        SystemSetting.objects.filter(key=key, fk_branch__isnull=True, is_deleted=False).update(
            description=desc
        )

    print("  Linked gpms-system-settings to SystemSettingsView and polished Arabic descriptions.")


def unlink_system_settings_view(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    sc = Screen.objects.filter(route='gpms-system-settings', fk_default_system_id=1).first()
    if sc:
        sc.component = None
        sc.name_ar = 'إعدادات GPMS العامة'
        sc.save()


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0010_group_process_screens_under_parents'),
    ]

    operations = [
        migrations.RunPython(link_system_settings_view, unlink_system_settings_view),
    ]
