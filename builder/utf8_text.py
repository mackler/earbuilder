"""Whether decoded text can be encoded as UTF-8.

json.loads turns the ASCII escape \\ud800 into a lone surrogate, a Python
string that cannot be written as UTF-8. These pure checks find such text.
"""


def encodable(text):
    """True when text encodes as UTF-8."""
    try:
        text.encode('utf-8')
        return True
    except UnicodeEncodeError:
        return False


def _member_path(path, key):
    return path + '.' + (key if encodable(key) else ascii(key))


def unencodable_path(value, path='$'):
    """The path of the first string, key or value, in a decoded JSON value that
    does not encode as UTF-8, or None. The returned path itself always encodes."""
    if isinstance(value, str):
        return None if encodable(value) else path
    if isinstance(value, dict):
        for key, member in value.items():
            at = _member_path(path, key)
            if isinstance(key, str) and not encodable(key):
                return at
            found = unencodable_path(member, at)
            if found:
                return found
        return None
    if isinstance(value, list):
        for i, element in enumerate(value):
            found = unencodable_path(element, '%s[%d]' % (path, i))
            if found:
                return found
    return None
