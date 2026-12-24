from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs" / "index.html"
SITE_DIR = SITE.parent
README = ROOT / "README.md"
ARCHITECTURE = ROOT / "docs" / "ARCHITECTURE.md"

class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.refs, self.missing_alt = [], [], []
        self.math_blocks = []
        self.equation_rows = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "math": self.math_blocks.append(a)
        if "equation-row" in a.get("class", "").split(): self.equation_rows.append(a)
        if "id" in a: self.ids.append(a["id"])
        if tag == "img":
            if not a.get("alt"): self.missing_alt.append(a.get("src"))
            if a.get("src"): self.refs.append(a["src"])
        if tag == "a" and a.get("href"): self.refs.append(a["href"])

def test_site_sections_are_unique():
    p=Parser(); p.feed(SITE.read_text(encoding="utf-8"))
    assert len(p.ids) == len(set(p.ids))
    assert {"top","model","tile","results","entangler","roadmap","evidence"} <= set(p.ids)

def test_local_assets_exist_and_images_have_alt():
    p=Parser(); p.feed(SITE.read_text(encoding="utf-8"))
    assert not p.missing_alt
    for ref in p.refs:
        u=urlparse(ref)
        if u.scheme or u.netloc or ref.startswith("#"): continue
        if not u.path: continue
        target=(SITE_DIR / unquote(u.path)).resolve()
        assert target.is_relative_to(SITE_DIR.resolve())
        assert target.is_file(), f"broken local reference: {ref}"

def test_site_contains_current_model_and_open_blocker():
    s=SITE.read_text(encoding="utf-8")
    for token in ("1.3937127 J","0.1770433","6.38074 μs","complex Z link","not a measured gate"):
        assert token.lower() in s.lower()
    assert "protected doublet" not in s.lower()
    assert "gauge protection" not in s.lower()


def test_mathematical_model_uses_accessible_display_equations():
    source = SITE.read_text(encoding="utf-8")
    p = Parser()
    p.feed(source)
    assert len(p.math_blocks) == 3
    assert len(p.equation_rows) == 3
    assert all(block.get("display") == "block" for block in p.math_blocks)
    assert all(block.get("aria-label") for block in p.math_blocks)
    assert "class=\"formula\"" not in source
    for label in ("EDGE TRANSPORT", "GRAPH HAMILTONIAN", "ANTIUNITARY SYMMETRY"):
        assert label in source
    assert "candidate logical subspace in this model" in source


def test_readme_and_architecture_use_github_native_math_blocks():
    for path in (README, ARCHITECTURE):
        source = path.read_text(encoding="utf-8")
        assert source.count(chr(96) * 3 + "math") == 3, f"{path} should contain three display-math blocks"
        assert "\\[" not in source and "\\]" not in source, f"{path} uses unsupported display delimiters"
        assert "\\(" not in source and "\\)" not in source, f"{path} uses unsupported inline delimiters"
