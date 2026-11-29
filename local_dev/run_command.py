"""
local_dev/run_command.py
مشغّل أوامر التطوير والبذر المحلية خارج تطبيق gpms الإنتاجي.

الاستخدام:
    python local_dev/run_command.py seed_ums_local_environment
    python local_dev/run_command.py seed_gpms_demo_data
    python local_dev/run_command.py prune_action_logs --keep=500
"""
import importlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UMS_DIR = ROOT / 'نظام الجامعات'

for p in (str(UMS_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'local_dev.ums_settings')

import django  # noqa: E402
django.setup()


def main():
    if len(sys.argv) < 2:
        print('Usage: python local_dev/run_command.py <command_name> [args...]')
        sys.exit(1)
    cmd_name = sys.argv[1]
    mod = importlib.import_module(f'local_dev.commands.{cmd_name}')
    cmd = mod.Command()
    cmd.run_from_argv([sys.argv[0], cmd_name, *sys.argv[2:]])


if __name__ == '__main__':
    main()
