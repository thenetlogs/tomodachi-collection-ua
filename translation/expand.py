"""Shorthand -> game codes. <XX> = colour {08ff0000XX00}; N0..N5 = {08010100XX00}; ITEM, NUM."""
import re
def expand(s):
    s = re.sub(r'<([0-9a-f]{2})>', lambda m: '{08ff0000%s00}' % m.group(1), s)
    s = re.sub(r'(?<![A-Za-z])N([0-5])', lambda m: '{08010100%02x00}' % int(m.group(1)), s)
    return s.replace('ITEM', '{080115000000}').replace('NUM', '{080114000000}')
