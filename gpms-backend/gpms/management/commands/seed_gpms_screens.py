"""
أمر إدارة آمن ومتكرر التشغيل (Idempotent) لتسجيل نظام GPMS وشاشاته وصلاحياته في قاعدة شاشات OpenSoftCoreV41.

المزايا المعمارية للدمج في UMS والبوابة:
- لا يعتمد مطلقاً على أرقام IDs ثابتة (مثل System id=1 أو Screen id=28).
- يربط جميع الشاشات والأنظمة حصراً عبر `System.name_en='GPMS System'` و`Screen.route` و`Screen.view`.
- لا يمسّ ولا يحذف أي نظام أو شاشة غير تابعة لـ GPMS في قاعدة `screen`.
- يدعم `--target=all` (الافتراضي)، `--target=ums` (كامل نظام الجامعات)، و`--target=portal` (شاشات الطالب R07 والمشرف R06 فقط).
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.screens.models.screen import (
    GroupScreenPermission,
    RelatedScreenPermission,
    Screen,
    ScreenPermission,
    UserTypeScreens,
)
from OpenSoftCoreV41.screens.models.system import System
from OpenSoftCoreV41.usermanager.models.Group import CustomGroup


MANIFEST_PATH = Path(__file__).resolve().parents[2] / 'fixtures' / 'gpms_screens_manifest.json'
PORTAL_USER_TYPES = {2, 5}  # 2=طالب (R07), 5=مدرس/مشرف (R06)
PORTAL_GROUPS = {'GPMS Students', 'GPMS Supervisors'}
# شاشات إدارة المستخدمين المكررة للتشغيل المستقل فقط — في UMS توجد ضمن نظام «12 — إدارة المستخدمين» ولا يجوز سرقتها أو تكرارها
UMS_EXCLUDED_STANDALONE_ROUTES = {'gpms-users', 'gpms-user-types', 'gpms-groups'}


class Command(BaseCommand):
    help = 'Register GPMS System, Screens, ScreenPermissions, RelatedScreenPermissions, and Role Groups safely by route.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--target',
            choices=['all', 'ums', 'portal'],
            default='all',
            help='Target deployment profile: all/ums (full GPMS) or portal (Student R07 + Supervisor R06 screens only).',
        )
        parser.add_argument(
            '--org-id',
            type=int,
            default=None,
            help='Optional Organization ID to attach GPMS CustomGroups to (defaults to first active Organization).',
        )
        parser.add_argument(
            '--skip-groups',
            action='store_true',
            help='Skip creating/updating CustomGroup and GroupScreenPermission records.',
        )

    def _select_target_routes(self, manifest: dict, target: str) -> set:
        all_screens = manifest.get('screens') or []
        if target == 'all':
            return {s['route'] for s in all_screens}
        if target == 'ums':
            return {s['route'] for s in all_screens if s['route'] not in UMS_EXCLUDED_STANDALONE_ROUTES}

        # Portal profile: screens accessible to Student (2) or Teacher/Supervisor (5) + parent folders + related PROCESS screens
        uts = manifest.get('user_type_screens') or {}
        rels = manifest.get('related_permissions') or []
        by_route = {s['route']: s for s in all_screens}

        selected = set()
        for route, ut_ids in uts.items():
            if route in UMS_EXCLUDED_STANDALONE_ROUTES:
                continue
            if set(ut_ids).intersection(PORTAL_USER_TYPES):
                selected.add(route)

        # Include related PROCESS screens referenced by selected parent screens
        changed = True
        while changed:
            changed = False
            for parent_route, _p_op, child_route, _c_op in rels:
                if parent_route in selected and child_route not in selected:
                    selected.add(child_route)
                    changed = True

        # Include ancestor folder screens (screen_type=3)
        for route in list(selected):
            curr = by_route.get(route)
            while curr and curr.get('parent_route'):
                parent_r = curr['parent_route']
                selected.add(parent_r)
                curr = by_route.get(parent_r)

        return selected

    def handle(self, *args, **options):
        if not MANIFEST_PATH.exists():
            self.stderr.write(self.style.ERROR(f'Manifest file not found: {MANIFEST_PATH}'))
            return

        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        target = options['target']
        target_routes = self._select_target_routes(manifest, target)

        sys_defaults = {
            'name_ar': 'إدارة مشاريع التخرج',
            'name_en': 'GPMS System',
            'description': 'إدارة مشاريع التخرج والفرق البحثية، الإشراف الأكاديمي، لجان المناقشة، وتقييم النتائج.',
            'is_main': True,
            'icon': 'mdi-school',
            'is_deleted': False,
            'for_admin': True,
            'for_ministry': True,
            'for_governorate': True,
            'for_company': True,
            'for_college': True,
        }
        system = (
            System.objects.filter(name_en='GPMS System', is_deleted=False).first()
            or System.objects.filter(name_en='GPMS', is_deleted=False).first()
        )
        if system is None:
            system = System.objects.create(**sys_defaults)
            sys_created = True
        else:
            for field, val in sys_defaults.items():
                setattr(system, field, val)
            system.save()
            sys_created = False
        self.stdout.write(
            f"[GPMS System] {'Created' if sys_created else 'Verified'} System id={system.id} ({system.name_en})"
        )

        all_screens = [s for s in (manifest.get('screens') or []) if s['route'] in target_routes]
        # Pass 1: root screens first, then children (guarantees parent exists before FK assignment)
        roots = [s for s in all_screens if not s.get('parent_route')]
        children = [s for s in all_screens if s.get('parent_route')]

        route_to_screen = {}
        created_screens = 0
        updated_screens = 0

        def upsert_screen(item: dict):
            nonlocal created_screens, updated_screens
            parent = route_to_screen.get(item.get('parent_route')) if item.get('parent_route') else None
            # Match by route first; fallback to unique view name ONLY within GPMS System (never steal a foreign UMS system's screen!)
            existing = Screen.objects.filter(route=item['route'], is_deleted=False).first()
            if existing is not None and existing.fk_default_system_id not in (None, system.id):
                # Do not overwrite a screen owned by another system
                return
            if existing is None and item.get('view'):
                foreign_view = Screen.objects.filter(view=item['view'], is_deleted=False).exclude(fk_default_system=system).first()
                if foreign_view is not None:
                    # Another UMS system already owns this unique view (e.g. UserMVS); skip cleanly
                    return
                existing = Screen.objects.filter(view=item['view'], fk_default_system=system, is_deleted=False).first()

            defaults = {
                'route': item['route'],
                'path': item.get('path') or item['route'],
                'component': item.get('component'),
                'view': item.get('view'),
                'name_ar': item['name_ar'],
                'name_en': item['name_en'],
                'icon': item.get('icon') or 'mdi-circle-small',
                'screen_type': item.get('screen_type', 1),
                'order_in_default_system': item.get('order') or 1,
                'fk_default_system': system,
                'fk_parent_screen': parent,
                'back_end_link': item.get('back_end_link'),
                'type_of_main_system': 'access-login-role-university-management-system',
                'company_level': 50,
                'for_admin': bool(item.get('for_admin', True)),
                'for_ministry': bool(item.get('for_ministry', True)),
                'for_governorate': True,
                'for_company': bool(item.get('for_company', True)),
                'for_college': bool(item.get('for_college', True)),
                'is_active': True,
                'is_deleted': False,
            }
            if existing is None:
                scr = Screen.objects.create(**defaults)
                created_screens += 1
            else:
                for field, val in defaults.items():
                    setattr(existing, field, val)
                existing.save()
                scr = existing
                updated_screens += 1
            route_to_screen[item['route']] = scr

        for item in roots:
            upsert_screen(item)
        for item in children:
            upsert_screen(item)

        # Ensure standard CRUD ScreenPermissions exist for every seeded GPMS screen
        sp_cache = {}
        for route, scr in route_to_screen.items():
            for op in (1, 2, 3, 4, 10):
                sp, _ = ScreenPermission.objects.get_or_create(
                    fk_screen=scr,
                    operation_type=op,
                )
                sp_cache[(route, op)] = sp

        # Seed UserTypeScreens (filtered to PORTAL_USER_TYPES when target == 'portal')
        uts_created = 0
        for route, ut_ids in (manifest.get('user_type_screens') or {}).items():
            scr = route_to_screen.get(route)
            if not scr:
                continue
            for ut_id in ut_ids:
                if target == 'portal' and ut_id not in PORTAL_USER_TYPES:
                    continue
                _, was_created = UserTypeScreens.objects.get_or_create(
                    fk_screen=scr,
                    user_type_id=int(ut_id),
                )
                if was_created:
                    uts_created += 1

        # Seed RelatedScreenPermissions between seeded GPMS screens
        rel_created = 0
        for p_route, p_op, c_route, c_op in (manifest.get('related_permissions') or []):
            p_scr = route_to_screen.get(p_route)
            c_scr = route_to_screen.get(c_route)
            if not p_scr or not c_scr:
                continue
            p_sp = sp_cache.get((p_route, int(p_op)))
            if p_sp is None:
                p_sp, _ = ScreenPermission.objects.get_or_create(fk_screen=p_scr, operation_type=int(p_op))
                sp_cache[(p_route, int(p_op))] = p_sp
            c_sp = sp_cache.get((c_route, int(c_op)))
            if c_sp is None:
                c_sp, _ = ScreenPermission.objects.get_or_create(fk_screen=c_scr, operation_type=int(c_op))
                sp_cache[(c_route, int(c_op))] = c_sp
            _, was_created = RelatedScreenPermission.objects.get_or_create(
                fk_screen_permission=p_sp,
                fk_related_permission=c_sp,
            )
            if was_created:
                rel_created += 1

        # Seed GPMS Role CustomGroups & GroupScreenPermissions
        groups_synced = 0
        gsp_created = 0
        if not options['skip_groups']:
            org = None
            if options['org_id']:
                org = Organization.objects.filter(id=options['org_id'], is_deleted=False).first()
            if org is None:
                org = Organization.objects.filter(is_deleted=False).order_by('id').first()
            if org is not None:
                for g_en, g_cfg in (manifest.get('groups') or {}).items():
                    if target == 'portal' and g_en not in PORTAL_GROUPS:
                        continue
                    with transaction.atomic():
                        grp = CustomGroup.objects.filter(
                            name_en=g_en,
                            fk_organization=org,
                            is_deleted=False,
                        ).first()
                        if grp is None:
                            grp = CustomGroup.objects.create(
                                name_en=g_en,
                                name_ar=g_cfg.get('name_ar') or g_en,
                                fk_organization=org,
                                is_active=True,
                            )
                        groups_synced += 1
                        desired_sp_ids = set()
                        for route, ops in (g_cfg.get('perms') or {}).items():
                            scr = route_to_screen.get(route)
                            if not scr:
                                continue
                            for op in ops:
                                sp = sp_cache.get((route, int(op)))
                                if sp is None:
                                    sp, _ = ScreenPermission.objects.get_or_create(
                                        fk_screen=scr, operation_type=int(op)
                                    )
                                    sp_cache[(route, int(op))] = sp
                                desired_sp_ids.add(sp.id)
                                _, was_created = GroupScreenPermission.objects.get_or_create(
                                    group_id=grp.id,
                                    fk_screen_permission=sp,
                                )
                                if was_created:
                                    gsp_created += 1

                        # إزالة أي صلاحيات GPMS قديمة/مخالفة للمصفوفة لهذه المجموعة (على شاشات GPMS System فقط)
                        GroupScreenPermission.objects.filter(
                            group_id=grp.id,
                            fk_screen_permission__fk_screen__fk_default_system=system,
                        ).exclude(
                            fk_screen_permission_id__in=desired_sp_ids
                        ).delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"GPMS screens sync complete (target={target}): "
                f"screens created={created_screens}, updated={updated_screens}, "
                f"UserTypeScreens+={uts_created}, RelatedPerms+={rel_created}, "
                f"Groups={groups_synced}, GroupPerms+={gsp_created}."
            )
        )
