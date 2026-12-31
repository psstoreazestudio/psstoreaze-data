import re, unicodedata
def slug(t):
    """the same as gSlug in v.js"""
    t = re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFD", str(t or ""))).lower(); t = re.sub("[™®©]", "", t); return re.sub("^-+|-+$", "", re.sub("[^a-z0-9]+", "-", t))[:50] or "oyun"
