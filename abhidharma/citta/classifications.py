from dataclasses import dataclass

@dataclass(frozen=True)
class CittaClass:
    kind: str
    roots: tuple
    feeling: str
    english: str
    singlish: str

def classify_javana(kind="kusala", root="alobha", feeling="upekkha"):
    kind = kind.lower()
    root = root.lower()
    if kind not in {"kusala", "akusala", "kiriya"}:
        raise ValueError("kind must be kusala, akusala, or kiriya")
    allowed = {
        "kusala": {"alobha", "adosa", "amoha"},
        "akusala": {"lobha", "dosa", "moha"},
        "kiriya": {"alobha", "adosa", "amoha", "none"},
    }
    if root not in allowed[kind]:
        raise ValueError(f"{root!r} is not a compatible illustrative root for {kind}")
    if feeling not in {"somanassa", "upekkha", "domanassa"}:
        raise ValueError("feeling must be somanassa, upekkha, or domanassa")
    labels = {
        "kusala": ("Wholesome impulsion", "Kusala javana chiththaya"),
        "akusala": ("Unwholesome impulsion", "Akusala javana chiththaya"),
        "kiriya": ("Functional impulsion", "Kiriya javana chiththaya"),
    }
    return CittaClass(kind, () if root == "none" else (root,), feeling, *labels[kind])
