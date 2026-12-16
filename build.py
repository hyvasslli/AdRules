"""Generate Mihomo classical providers from Quantumult X lists."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TYPES = {'host': 'DOMAIN', 'host-suffix': 'DOMAIN-SUFFIX',
         'host-keyword': 'DOMAIN-KEYWORD', 'host-wildcard': 'DOMAIN-REGEX'}


def convert(lines, policy='reject'):
    seen = set()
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
            raise ValueError(f'Line {number}: duplicate rule')
        seen.add(rule)
        yield rule


def build(name, policy):
    source = ROOT / f'{name}.list'
    rules = list(convert(source.read_text(encoding='utf-8').splitlines(), policy))
    if not rules:
        raise ValueError(f'{name}: empty rule set')
    output = f'# Generated from {name}.list by build.py\npayload:\n'
    output += ''.join(f"  - '{rule}'\n" for rule in rules)
    (ROOT / f'{name}.yaml').write_text(output, encoding='utf-8')
    print(f'{name}: {len(rules)} rules')


if __name__ == '__main__':
    build('Ad', 'reject')
    build('Direct', 'direct')
