"""Устранение дубликатов постоянных правил auditd без изменения правил ОС."""
import shlex


def _tokens(rule):
    try:
        return shlex.split(rule, posix=True)
    except ValueError:
        return rule.split()


def _without_key(rule):
    """Нормализует правило, исключая только имя ключа аудита."""
    tokens = _tokens(rule)
    result = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token == '-k' and index + 1 < len(tokens):
            index += 2
            continue
        if token == '-F' and index + 1 < len(tokens) and tokens[index + 1].startswith('key='):
            index += 2
            continue
        result.append(token)
        index += 1
    return ' '.join(result)


def _watch_signature(rule):
    """Возвращает путь для -w и эквивалентных -a ... -F path/dir= правил."""
    tokens = _tokens(rule)
    if not tokens:
        return None
    if tokens[0] == '-w' and len(tokens) >= 2:
        return tokens[1]
    if tokens[0] == '-a':
        for index, token in enumerate(tokens[:-1]):
            if token == '-F':
                field = tokens[index + 1]
                if field.startswith('path=') or field.startswith('dir='):
                    return field.split('=', 1)[1]
    return None


def dedup_audit_rules(candidates, existing_text):
    """Возвращает новые правила и перечень пропущенных дубликатов."""
    existing_rules = []
    for line in existing_text.splitlines():
        line = ' '.join(line.strip().split())
        if line and not line.startswith('#'):
            existing_rules.append(line)

    existing_semantics = {_without_key(rule) for rule in existing_rules}
    existing_watches = {
        signature for signature in map(_watch_signature, existing_rules)
        if signature is not None
    }
    selected = []
    skipped = []

    for candidate in candidates:
        rule = ' '.join(str(candidate).strip().split())
        if not rule or rule.startswith('#'):
            continue
        watch = _watch_signature(rule)
        semantic = _without_key(rule)
        if (watch is not None and watch in existing_watches) or semantic in existing_semantics:
            skipped.append(rule)
            continue
        selected.append(rule)
        existing_semantics.add(semantic)
        if watch is not None:
            existing_watches.add(watch)

    return {'rules': selected, 'skipped': skipped}


class FilterModule:
    def filters(self):
        return {'astra117_dedup_audit_rules': dedup_audit_rules}
