"""M2 (DESENHO-NOVA-TESE.md §4.2): registro de cobertura (vocabulário perdido) com sonda de consulta.

Escrita (determinística, sem VLM): radicais de palavras de conteúdo (minúsculas, >= 4 letras, fora da lista de parada) que
ocorrem nos textos originais e nas legendas e NÃO ocorrem em nenhuma nota; ordenados por frequência bruta decrescente e
truncados em L = floor(0,03*S) tokens (contados dentro de S), com a bandeira `complete`.
Consulta (determinística): termos da pergunta -> PRESENTE (em alguma nota), PERDIDO (no registro), SEM REGISTRO (em nenhum,
só afirmado quando o registro está COMPLETO). Linha de evidência curta no contexto; prompt de resposta inalterado.

Decisão de implementação (o desenho é omisso): a lista de parada é a `_STOP` da v3/v4 + a de palavras funcionais do scikit-learn
+ palavras genéricas de pergunta fixadas abaixo, construída SEM olhar nenhuma pergunta de teste.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any, Callable, Dict, List, Optional, Sequence, Set

from .sleep import _STOP

try:  # lista de palavras funcionais do scikit-learn (local); opcional
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as _SK
except Exception:  # pragma: no cover
    _SK = frozenset()

QUESTION_WORDS = set("""please tell give list name describe state answer question questions many much often long first last
earlier later before after during while whether between among across around within without again still ever never always
something anything everything someone anyone everyone thing things time times step steps round rounds turn turns
agent user assistant conversation memory remember mentioned mention previous previously recall recalled earlier""".split())
STOP4 = set(_STOP) | set(_SK) | QUESTION_WORDS

_ID = re.compile(r"[a-z0-9]+(?:[:=_][a-z0-9]+)+")
_WORD = re.compile(r"[a-z][a-z'\-]{3,}")
CRAFTER_VOCAB = ("water", "sand", "grass", "tree", "stone", "coal", "iron", "diamond", "lava", "cow", "zombie",
                 "skeleton", "table", "furnace", "plant", "sapling", "wood", "pickaxe", "sword")   # igual à v5 (ablação static_v5)


def stem(w: str) -> str:
    w = w.strip("'-")
    for suf, rep in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", ""), ("ly", "")):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: len(w) - len(suf)] + rep
    return w


def stems(text: str) -> List[str]:
    t = _ID.sub(" ", text.lower())
    return [stem(w) for w in _WORD.findall(t) if w not in STOP4 and stem(w) not in STOP4]


def build_ledger(raw_texts: Sequence[str], note_texts: Sequence[str], head: str, cap_tokens: int,
                 ntok: Callable[[str], int]) -> Dict[str, Any]:
    """Registro de vocabulário perdido, no máximo `cap_tokens` tokens (cabeçalho incluído)."""
    note_st: Set[str] = set()
    for t in note_texts:
        note_st |= set(stems(t))
    cnt = Counter(s for t in raw_texts for s in stems(t))
    lost = sorted(((s, c) for s, c in cnt.items() if s not in note_st), key=lambda x: (-x[1], x[0]))
    terms = [s for s, _ in lost]
    pre = f"[coverage] {head}. Seen in the sources but not kept in the notes: "
    if cap_tokens <= 0:
        return dict(text="", kept=[], complete=(len(terms) == 0), n_lost=len(terms), tokens=0, note_stems=sorted(note_st))
    if ntok(pre) > cap_tokens:                 # cabeçalho sozinho já passa do teto: só o cabeçalho, truncado por palavras
        w = pre.split(); 
        while w and ntok(" ".join(w)) > cap_tokens:
            w.pop()
        return dict(text=" ".join(w), kept=[], complete=(len(terms) == 0), n_lost=len(terms), tokens=ntok(" ".join(w)) if w else 0,
                    note_stems=sorted(note_st))
    lo, hi = 0, len(terms)                      # maior k com pre + ", ".join(terms[:k]) dentro do teto
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ntok(pre + ", ".join(terms[:mid])) <= cap_tokens:
            lo = mid
        else:
            hi = mid - 1
    text = pre + ", ".join(terms[:lo])
    return dict(text=text, kept=terms[:lo], complete=(lo == len(terms)), n_lost=len(terms), tokens=ntok(text), note_stems=sorted(note_st))


def probe(query: str, note_stems: Set[str], ledger: Dict[str, Any], max_terms: int = 4) -> Dict[str, Any]:
    """Classifica os termos de conteúdo da pergunta e devolve as linhas de evidência (sem o corte de tokens)."""
    q = list(dict.fromkeys(stems(query)))
    kept = set(ledger.get("kept", []))
    present = [s for s in q if s in note_stems]
    lost = [s for s in q if s not in note_stems and s in kept]
    none = [s for s in q if s not in note_stems and s not in kept] if ledger.get("complete") else []
    unknown = [s for s in q if s not in note_stems and s not in kept] if not ledger.get("complete") else []
    lines: List[str] = []
    if none:
        lines.append("[coverage] no record of: " + ", ".join(none[:max_terms]))
    if lost:
        lines.append("[coverage] seen but not kept in notes: " + ", ".join(lost[:max_terms]))
    return dict(present=present, lost=lost, none=none, unknown=unknown, lines=lines)


def static_v5_text(units_text: str, first_uid: str, last_uid: str, sessions: Sequence[str], agent_steps: bool) -> str:
    """Registro estático da v5 (ablação): faixa de passos + objetos nunca vistos (Crafter) ou sessões cobertas."""
    if agent_steps:
        never = [w for w in CRAFTER_VOCAB if not re.search(rf"\b{w}\b", units_text.lower())]
        return f"[coverage] steps {first_uid} .. {last_uid}." + (f" Never observed: {', '.join(never)}." if never else "")
    return f"[coverage] sessions: {', '.join(sessions)}. Anything not in these sessions was never mentioned."
