#!/usr/bin/env python3
"""Preview or manage the current user's daily planner LaunchAgent."""
import argparse
import os
from pathlib import Path
import plistlib
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LABEL = 'edu.cs193.day-planner'


def agent_config(root, every_minute=False):
    return {
        'Label': LABEL,
        'ProgramArguments': ['/usr/bin/open', '-a', 'Terminal', str(root / 'planner.command')],
        'StartCalendarInterval': {} if every_minute else {'Hour': 6, 'Minute': 0},
        'LimitLoadToSessionType': 'Aqua',
        'StandardOutPath': str(root / 'launchd.log'),
        'StandardErrorPath': str(root / 'launchd-error.log'),
    }


def without_planner_cron(contents, root):
    kept = []
    for line in contents.splitlines(keepends=True):
        active = line.strip() and not line.lstrip().startswith('#')
        ours = (line.rstrip().endswith('# cs193-day-planner') or
                any(str(root / name) in line for name in ('demo.command', 'planner.command', 'planner.sh')))
        if not (active and ours):
            kept.append(line)
    return ''.join(kept)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--install', action='store_true')
    actions.add_argument('--uninstall', action='store_true')
    actions.add_argument('--run', action='store_true', help='Open the planner now through launchd')
    parser.add_argument('--every-minute', action='store_true', help='Preview/install a launch at every minute for testing')
    args = parser.parse_args()
    if args.every_minute and (args.run or args.uninstall):
        parser.error('--every-minute is only for preview or --install')
    payload = plistlib.dumps(agent_config(ROOT, args.every_minute))
    target = Path.home() / 'Library/LaunchAgents' / (LABEL + '.plist')
    domain = f'gui/{os.getuid()}'
    service = domain + '/' + LABEL
    if args.run:
        subprocess.run(['launchctl', 'kickstart', service], check=True)
    elif args.uninstall:
        if subprocess.run(['launchctl', 'print', service], capture_output=True).returncode == 0:
            subprocess.run(['launchctl', 'bootout', service], check=True)
        target.unlink(missing_ok=True)
        print('Removed daily planner LaunchAgent.')
    elif args.install:
        cron = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        if cron.returncode and 'no crontab for' not in cron.stderr.lower():
            raise RuntimeError('Cannot inspect existing cron schedule: ' + cron.stderr)
        old_cron = cron.stdout
        new_cron = without_planner_cron(old_cron, ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix('.plist.tmp')
        temporary.write_bytes(payload)
        subprocess.run(['plutil', '-lint', str(temporary)], check=True)
        if subprocess.run(['launchctl', 'print', service], capture_output=True).returncode == 0:
            subprocess.run(['launchctl', 'bootout', service], check=True)
        temporary.replace(target)
        subprocess.run(['launchctl', 'bootstrap', domain, str(target)], check=True)
        subprocess.run(['launchctl', 'enable', service], check=True)
        subprocess.run(['launchctl', 'print', service], check=True, stdout=subprocess.DEVNULL)
        if new_cron != old_cron:
            backup = ROOT / 'crontab-before-launchd.backup'
            backup.write_text(old_cron)
            backup.chmod(0o600)
            subprocess.run(['crontab', '-'], input=new_cron, text=True, check=True)
            print('Removed planner cron entries; saved previous crontab in', backup)
        print('Installed every-minute LaunchAgent:' if args.every_minute else 'Installed 6 AM LaunchAgent:', target)
        if args.every_minute:
            print('Terminal will open every minute. Restore daily mode with: python3 scripts/launchd.py --install')
        print('Missed runs while asleep run on wake. Shutdown does not catch up.')
    else:
        sys.stdout.write(payload.decode())


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f'Error: {error}')
