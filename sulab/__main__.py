"""python3 -m sulab: offline audit and cooperative work leases."""
import argparse
import json
import sqlite3
from pathlib import Path
from .foundation import WorkRegistry, inventory, inspect_content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('inventory')
    check = sub.add_parser('check')
    check.add_argument('folder', type=Path)
    for name in ('claim', 'release', 'leases'):
        cmd = sub.add_parser(name)
        cmd.add_argument('--db', type=Path)
        if name != 'leases':
            for key in ('task', 'owner', 'branch'):
                cmd.add_argument('--' + key, required=True)
        if name == 'claim':
            cmd.add_argument('--resource', action='append', required=True)
            cmd.add_argument('--ttl', type=int, default=1800)
    args = parser.parse_args()
    try:
        if args.command in ('inventory', 'check'):
            result = inventory(args.root) if args.command == 'inventory' else inspect_content(args.folder)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return int(bool(result.get('error_count') or result.get('errors')))
        registry = WorkRegistry(args.db or args.root / '.sulab' / 'work.sqlite3')
        try:
            if args.command == 'claim':
                registry.claim(args.task, args.owner, args.branch, args.resource, args.ttl)
                result = {'claimed': True, 'leases': registry.list()}
            elif args.command == 'release':
                result = {'released': registry.release(args.task, args.owner, args.branch)}
            else:
                result = {'leases': registry.list()}
            print(json.dumps(result, ensure_ascii=False, indent=2))
        finally:
            registry.close()
        return 0
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(2, f'error: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
