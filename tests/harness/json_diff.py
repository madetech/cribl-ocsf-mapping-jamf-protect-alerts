"""Lists the differences between two JSON values as readable 'path: expected X, got Y' lines."""

_MISSING = object()


def json_diff(expected, actual, path: str = "") -> list[str]:
    if isinstance(expected, dict) and isinstance(actual, dict):
        lines = []
        for key in list(expected) + [k for k in actual if k not in expected]:
            child = f"{path}.{key}" if path else str(key)
            lines += json_diff(expected.get(key, _MISSING), actual.get(key, _MISSING), child)
        return lines
    if isinstance(expected, list) and isinstance(actual, list):
        lines = []
        for index in range(max(len(expected), len(actual))):
            e = expected[index] if index < len(expected) else _MISSING
            a = actual[index] if index < len(actual) else _MISSING
            lines += json_diff(e, a, f"{path}[{index}]")
        return lines
    if expected is _MISSING:
        return [f"{path}: unexpected, got {actual!r}"]
    if actual is _MISSING:
        return [f"{path}: missing"]
    if type(expected) is not type(actual) or expected != actual:
        return [f"{path}: expected {expected!r}, got {actual!r}"]
    return []
