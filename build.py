"""Generate Mihomo classical providers from Quantumult X lists."""
from pathlib import Path
import re
import ipaddress
import fnmatch

ROOT = Path(__file__).resolve().parent
TYPES = {'host': 'DOMAIN', 'host-suffix': 'DOMAIN-SUFFIX',
         'host-keyword': 'DOMAIN-KEYWORD', 'host-wildcard': 'DOMAIN-REGEX'}


def convert(lines, policy='reject', source='input'):
    seen = {}
    for number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith(('#', ';')):
            continue
        fields = [field.strip().lower() for field in line.split(',')]
        if len(fields) != 3 or fields[0] not in TYPES or fields[2] != policy:
            raise ValueError(f'Line {number}: expected a host-based {policy} rule')
        kind, domain, _ = fields
        if policy == 'direct':
            labels = domain.split('.')
            if (kind not in ('host', 'host-suffix') or len(labels) < 2
                    or len(domain) > 253 or labels[-1].isdigit()
                    or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', x)
                           for x in labels)):
                raise ValueError(f'Line {number}: use host or host-suffix with a full domain')
        if not re.fullmatch(r'[a-z0-9.*?-]+', domain) or not re.search('[a-z0-9]', domain):
            raise ValueError(f'Line {number}: invalid domain or keyword')
        if kind == 'host-wildcard':
            domain = '^' + ''.join('.*' if c == '*' else '.' if c == '?' else
                                   r'\.' if c == '.' else c for c in domain) + '$'
        elif '*' in domain or '?' in domain:
            raise ValueError(f'Line {number}: use host-wildcard')
        rule = f'{TYPES[kind]},{domain}'
        if rule in seen:
            print(f'{source}:{number}: skipped duplicate of line {seen[rule]}')
            continue
        seen[rule] = number
        yield rule


def build(name, policy):
    source = ROOT / f'{name}.list'
    rules = list(convert(source.read_text(encoding='utf-8').splitlines(), policy, source.name))
    if not rules:
        raise ValueError(f'{name}: empty rule set')
    output = f'# Generated from {name}.list by build.py\npayload:\n'
    output += ''.join(f"  - '{rule}'\n" for rule in rules)
    (ROOT / f'{name}.yaml').write_text(output, encoding='utf-8')
    print(f'{name}: {len(rules)} rules')


SOURCE = 'upstream/Advertising.list'
KINDS = {**TYPES, 'ip-cidr': 'IP-CIDR', 'ip6-cidr': 'IP-CIDR6'}


def entries(path):
    for line in (ROOT / path).read_text(encoding='utf-8').splitlines():
        line = line.strip().lower()
        if line and not line.startswith(('#', ';')):
            yield line


def merge():
    allow = set(entries('Allow.list'))
    for host in allow:
        list(convert([f'host,{host},direct'], 'direct'))
    rows = {}
    for line in entries('Ad.list'):
        kind, value, _ = map(str.strip, line.split(','))
        rows[kind, value] = next(convert([line]))
    for line in entries(SOURCE):
        kind, value, action = line.split(',')
        if action != 'advertising' or not re.fullmatch(r'[a-z0-9._:/?-]+', value):
            raise ValueError(line)
        if kind in ('ip-cidr', 'ip6-cidr'):
            ipaddress.ip_network(value, strict=False)
        rows.setdefault((kind, value), f'{KINDS[kind]},{value}')
    for host in allow:
        rows.pop(('host', host), None)
        rows.pop(('host-suffix', host), None)
        labels = host.split('.')
        if any(('host-suffix', '.'.join(labels[i:])) in rows for i in range(1, len(labels))):
            raise ValueError(f'Parent suffix would block {host}')
    for kind, value in rows:
        if kind == 'host-keyword' and any(value in h for h in allow):
            raise ValueError(f'Allow.list conflicts with keyword {value}')
        if kind == 'host-wildcard' and any(fnmatch.fnmatchcase(h, value) for h in allow):
            raise ValueError(f'Allow.list conflicts with wildcard {value}')
    if len(rows) < 290000:
        raise ValueError('Incomplete upstream snapshot')
    header = ('# HyAds | blackmatrix7/ios_rule_script + hyvasslli/AdRules | GPL-2.0\n'
              '# Modified 2026-12-16: merge, deduplicate, apply Allow.list, convert formats.\n'
              '# https://github.com/hyvasslli/AdRules/tree/main/upstream\n')
    with (ROOT / 'HyAds.list').open('w', encoding='utf-8') as qx, (ROOT / 'HyAds.yaml').open('w', encoding='utf-8') as meta:
        qx.write(header)
        meta.write(header + 'payload:\n')
        for (kind, value), rule in rows.items():
            qx.write(f'{kind}, {value}, reject\n')
            meta.write(f"  - '{rule}'\n")
    print(f'HyAds: {len(rows)} rules, {len(allow)} exceptions')


if __name__ == '__main__':
    build('Ad', 'reject')
    build('Direct', 'direct')
    merge()
