"""
gpms/migrations/0010_group_process_screens_under_parents.py

ربط الشاشات المساندة (screen_type=2 PROCESS) بالشاشات الأب المنطقية داخل System 1:
- في OpenSoftCoreV41، دالة get_children_for_sidebar تستبعد تلقائياً screen_type=PROCESS
  من القائمة الجانبية، بينما الشاشات الجذرية (fk_parent_screen=None) كانت تظهر للسوبريوزر.
- بهذا الربط تختفي الـ 12 شاشة المساندة نهائياً من القائمة الجانبية لـ Coordinator وتظهر
  مرتبة هرمياً داخل مصفوفة الصلاحيات تماماً مثل نظام الجامعات (UMS).
"""
from django.db import migrations


PROCESS_PARENT_MAP = {
    'ProposalReviewMVS':             'gpms-proposals-group',
    'MasterRoadmapPhaseMVS':         'gpms-guide-group',
    'YearlyRoadmapPhaseMVS':         'gpms-guide-group',
    'TeamProgressUpdateMVS':         'gpms-guide-group',
    'ProjectTrackSpecializationMVS': 'gpms-classifications-group',
    'FAQCategoryMVS':                'gpms-settings-group',
    'ContentPageMVS':                'gpms-settings-group',
    'AnnouncementMVS':               'gpms-settings-group',
    'ContactInquiryMVS':             'gpms-settings-group',
    'EcosystemNodeMVS':              'gpms-settings-group',
    'UserRoleAssignmentMVS':         'gpms-settings-group',
    'UMSLookupsAPIView':             'gpms-settings-group',
}


def group_process_screens(apps, schema_editor):
    System = apps.get_model('screens', 'System')
    Screen = apps.get_model('screens', 'Screen')

    sys1 = (
        System.objects.filter(name_en__in=['GPMS System', 'GPMS']).order_by('id').first()
        or System.objects.filter(id=1).first()
        or System.objects.first()
    )
    if not sys1:
        return

    parents = {
        sc.route: sc
        for sc in Screen.objects.filter(
            fk_default_system_id=sys1.id,
            route__in=set(PROCESS_PARENT_MAP.values()),
            is_deleted=False,
        )
    }

    updated = 0
    for view_name, parent_route in PROCESS_PARENT_MAP.items():
        parent_sc = parents.get(parent_route)
        if not parent_sc:
            continue
        sc = Screen.objects.filter(view=view_name, fk_default_system_id=sys1.id, is_deleted=False).first()
        if sc:
            sc.fk_parent_screen = parent_sc
            sc.screen_type = 2  # PROCESS
            sc.save()
            updated += 1

    print(f"  Grouped {updated} PROCESS screens under logical parent folders.")


def ungroup_process_screens(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    Screen.objects.filter(
        view__in=list(PROCESS_PARENT_MAP.keys()),
        fk_default_system_id=1,
    ).update(fk_parent_screen=None)


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0009_unify_gpms_core_permissions'),
    ]

    operations = [
        migrations.RunPython(group_process_screens, ungroup_process_screens),
    ]
