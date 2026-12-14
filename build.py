"""Generate a Mihomo classical provider from the public Quantumult X list."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TYPES = {'host': 'DOMAIN', 'host-suffix': 'DOMAIN-SUFFIX',
         'host-keyword': 'DOMAIN-KEYWORD', 'host-wildcard': 'DOMAIN-REGEX'}


def convert(lines):
    seen = set()
    for number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith(('#', ';')):
            continue
        fields = [field.strip().lower() for field in line.split(',')]
        if len(fields) != 3 or fields[0] not in TYPES or fields[2] != 'reject':
            raise ValueError(f'Line {number}: expected a host-based reject rule')
        kind, domain, _ = fields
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


if __name__ == '__main__':
    rules = list(convert((ROOT / 'Ad.list').read_text(encoding='utf-8').splitlines()))
    if not rules:
        raise ValueError('Empty rule set')
    output = '# Generated from Ad.list by build.py\npayload:\n'
    output += ''.join(f"  - '{rule}'\n" for rule in rules)
    (ROOT / 'Ad.yaml').write_text(output, encoding='utf-8')
    print(f'{len(rules)} rules')
