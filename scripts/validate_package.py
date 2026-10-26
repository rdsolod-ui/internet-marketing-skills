"""Validate this repository's text package without third-party dependencies."""
import json
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def main():
    errors = []
    skills = sorted((ROOT / 'skills').glob('*/SKILL.md'))
    if len(skills) != 12:
        errors.append(f'Expected 12 skills, found {len(skills)}')
    # These are heuristics; review the tracked file list and diff as well.
    secrets = [r'gh' + r'p_[A-Za-z0-9]{30,}',
               r'github_' + r'pat_[A-Za-z0-9_]{30,}',
               r'-----BEGIN ' + r'(?:RSA |OPENSSH |EC )?PRIVATE KEY-----',
               r'Bearer ' + r'[A-Za-z0-9_.-]{25,}',
               r'AK' + r'IA[0-9A-Z]{16}']
    for path in ROOT.rglob('*'):
        if not path.is_file() or any(p in {'.git', '__pycache__'} for p in path.parts):
            continue
        relative = path.relative_to(ROOT)
        if path.suffix not in {'.md', '.py', '.yaml', '.json'} and path.name not in {'LICENSE', '.gitignore'}:
            errors.append(f'Unexpected public file: {relative}')
            continue
        try:
            text = path.read_text(encoding='utf-8')
        except UnicodeError:
            errors.append(f'Not UTF-8: {relative}')
            continue
        if any(re.search(pattern, text) for pattern in secrets):
            errors.append(f'Potential secret: {relative}')
        if path.suffix == '.md':
            if re.search(r'[A-Z]:[\\/]' + r'Users[\\/]', text):
                errors.append(f'Local user path: {relative}')
            for destination in re.findall(r'\]\(([^)]+)\)', text):
                destination = destination.strip('<>').split('#')[0]
                if not destination or '://' in destination:
                    continue
                target = (path.parent / unquote(destination)).resolve()
                if not target.is_relative_to(ROOT) or not target.exists():
                    errors.append(f'Broken/escaping local link: {relative}: {destination}')
    for path in skills:
        text = path.read_text(encoding='utf-8')
        pieces = text.split('---', 2)
        if len(pieces) != 3 or pieces[0]:
            errors.append(f'Bad frontmatter: {path.parent.name}')
            continue
        fields = dict(line.split(':', 1) for line in pieces[1].strip().splitlines())
        name = fields.get('name', '').strip()
        if name != path.parent.name or not re.fullmatch(r'[a-z0-9-]{1,64}', name):
            errors.append(f'Invalid name: {name}')
        try:
            description = json.loads(fields['description'].strip())
            if not isinstance(description, str) or not description or len(description) > 1024:
                raise ValueError('bad description')
        except (KeyError, ValueError):
            errors.append(f'Invalid description: {name}')
        ui = path.parent / 'agents/openai.yaml'
        if not ui.exists():
            errors.append(f'Missing UI metadata: {name}')
        else:
            values = {}
            for line in ui.read_text(encoding='utf-8').splitlines():
                if line.startswith('  '):
                    key, value = line.strip().split(':', 1)
                    values[key] = json.loads(value.strip())
            if not 25 <= len(values.get('short_description', '')) <= 64:
                errors.append(f'Invalid short description: {name}')
            if '$' + name not in values.get('default_prompt', ''):
                errors.append(f'Missing invocation in UI prompt: {name}')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'PASS: {len(skills)} skills, UTF-8, metadata, local links, file allowlist, secret heuristics')


if __name__ == '__main__':
    main()
