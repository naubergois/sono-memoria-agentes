"""M4 (DESENHO-NOVA-TESE.md §4.4): monitoramento da fonte.

Cada item (linha) da nota recebe, depois da geração e sem chamada extra ao VLM, uma marca de origem:
  V  = visto (>= 50 % das palavras de conteúdo do item aparecem na legenda/imagem das unidades que ele cita),
  T  = dito (>= 50 % no texto/diálogo/estado dessas unidades),
  VT = ambos, I = inferido (nenhum dos dois). Limiar 0,50 = o da verificação de fundamentação da v5.
Regra de estouro (decisão de implementação; o desenho diz que as marcas contam em S): se as marcas não cabem no teto, as marcas
são removidas na ordem T, VT, V, I (as de inferido são as últimas a sair); a marca removida vira "desconhecida" na verificação.
Verificação de fonte na consulta: se há itens recuperados que casam com a pergunta e TODOS têm marca `I` visível, escreve
`[source] only inferred, no observed record`.
"""
from __future__ import annotations

import re
from typing import Callable, Dict, List, Optional, Sequence, Set

from .coverage import stems
from .sleep import _lex_tokens

TAG_PRIORITY = {"I": 0, "V": 1, "VT": 2, "T": 3}     # menor = fica por último na remoção
_BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s*")


def content_tokens(text: str) -> Set[str]:
    """tokens de conteúdo (como a v5): `_lex_tokens` sem ids compostos inteiros."""
    return {t for t in _lex_tokens(text) if not re.search(r"[:=_]", t)}


def grounding(line: str, src_tokens: Set[str]) -> float:
    ct = content_tokens(line)
    return (sum(t in src_tokens for t in ct) / len(ct)) if ct else 0.0


def tag_line(line: str, vis_tokens: Set[str], txt_tokens: Set[str], theta: float = 0.5) -> Optional[str]:
    if not content_tokens(line):
        return None
    v, t = grounding(line, vis_tokens) >= theta, grounding(line, txt_tokens) >= theta
    return "VT" if (v and t) else "V" if v else "T" if t else "I"


def is_item(line: str) -> bool:
    s = line.strip()
    return bool(s) and not s.startswith("[memory note")


def render(line: str, tag: Optional[str]) -> str:
    return f"{line.rstrip()} [{tag}]" if tag else line


def fit_tags(lines: Sequence[str], tags: Sequence[Optional[str]], header: str, cap: int, ntok: Callable[[str], int]):
    """Escolhe quais marcas ficam visíveis para a nota (cabeçalho + linhas) caber em `cap` tokens.
    Retorna (texto, marcas_visíveis, n_removidas)."""
    vis = list(tags)
    def text_of(v):
        return "\n".join([header] + [render(l, t) for l, t in zip(lines, v)])
    order = sorted([i for i, t in enumerate(vis) if t], key=lambda i: (-TAG_PRIORITY[vis[i]], i))   # T, VT, V, I; antigas primeiro
    removed = 0
    txt = text_of(vis)
    k = 0
    while ntok(txt) > cap and k < len(order):
        vis[order[k]] = None; removed += 1; k += 1
        txt = text_of(vis)
    return txt, vis, removed


def source_check(query: str, items: Sequence[Dict[str, object]]) -> Optional[str]:
    """items: dicts(text, tag_visible). Casamento = ao menos um radical de conteúdo em comum com a pergunta."""
    q = set(stems(query))
    if not q:
        return None
    hit = [it for it in items if q & set(stems(str(it["text"])))]
    if hit and all(it.get("tag_visible") == "I" for it in hit):
        return "[source] only inferred, no observed record"
    return None
