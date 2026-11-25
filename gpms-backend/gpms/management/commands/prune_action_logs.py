"""
gpms/management/commands/prune_action_logs.py
أمر إدارة لتقليص سجلات قاعدة البيانات log (ActionLog / Operation / SecurityAuditLog)
مع الاحتفاظ بأحدث N سجل وتشغيل VACUUM لاستعادة المساحة في SQLite.
"""
import os
from django.core.management.base import BaseCommand
from django.db import connections


TARGET_TABLES = (
    'log_actionlog',
    'log_operation',
    'log_securityauditlog',
)


class Command(BaseCommand):
    help = 'تقليص جداول قاعدة بيانات السجلات (log) والاحتفاظ بأحدث N سجل مع تنفيذ VACUUM في SQLite'

    def add_arguments(self, parser):
        parser.add_argument(
            '--keep',
            type=int,
            default=500,
            help='عدد أحدث السجلات المحتفظ بها في كل جدول (الافتراضي: 500)',
        )
        parser.add_argument(
            '--database',
            type=str,
            default='log',
            help='اسم قاعدة البيانات المستهدفة (الافتراضي: log)',
        )

    def handle(self, *args, **options):
        keep = max(0, int(options['keep']))
        db_alias = options['database']
        conn = connections[db_alias]
        db_name = conn.settings_dict.get('NAME')
        is_sqlite = 'sqlite3' in (conn.settings_dict.get('ENGINE') or '')

        size_before = os.path.getsize(db_name) if (is_sqlite and db_name and os.path.exists(db_name)) else None
        if size_before is not None:
            self.stdout.write(f'حجم قاعدة البيانات قبل التقليص: {size_before / (1024 * 1024):.2f} MB')

        existing_tables = set(conn.introspection.table_names())
        total_deleted = 0

        with conn.cursor() as cursor:
            for table in TARGET_TABLES:
                if table not in existing_tables:
                    continue
                cursor.execute(f'SELECT COUNT(*) FROM "{table}"')
                count_before = cursor.fetchone()[0]
                if count_before <= keep:
                    self.stdout.write(f'  • {table}: {count_before} سجل (لا حاجة للتقليص)')
                    continue

                if keep == 0:
                    cursor.execute(f'DELETE FROM "{table}"')
                    deleted = count_before
                else:
                    cursor.execute(
                        f'SELECT id FROM "{table}" ORDER BY id DESC LIMIT 1 OFFSET %s',
                        [keep - 1],
                    )
                    row = cursor.fetchone()
                    if not row:
                        continue
                    cutoff_id = row[0]
                    cursor.execute(f'DELETE FROM "{table}" WHERE id < %s', [cutoff_id])
                    deleted = cursor.rowcount if cursor.rowcount is not None else (count_before - keep)

                total_deleted += max(0, deleted)
                cursor.execute(f'SELECT COUNT(*) FROM "{table}"')
                count_after = cursor.fetchone()[0]
                self.stdout.write(
                    self.style.SUCCESS(
                        f'  • {table}: {count_before} → {count_after} سجل (تم حذف {count_before - count_after})'
                    )
                )

        if is_sqlite:
            self.stdout.write('جارٍ تنفيذ VACUUM لاستعادة المساحة...')
            conn.close()
            import sqlite3
            raw_conn = sqlite3.connect(str(db_name))
            raw_conn.isolation_level = None
            raw_conn.execute('VACUUM')
            raw_conn.close()

            size_after = os.path.getsize(db_name) if (db_name and os.path.exists(db_name)) else None
            if size_before is not None and size_after is not None:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ حجم قاعدة البيانات بعد VACUUM: {size_after / (1024 * 1024):.2f} MB '
                        f'(تم توفير {(size_before - size_after) / (1024 * 1024):.2f} MB)'
                    )
                )
        else:
            self.stdout.write(self.style.SUCCESS(f'✓ تم حذف {total_deleted} سجل من قاعدة البيانات {db_alias}.'))
