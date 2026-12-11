# sono-memoria-agentes

Pesquisa: **Dormir para lembrar, separar para esquecer** — consolidação offline com separação de padrões e esquecimento ativo para memória episódica visual em agentes VLM. Protocolo completo em [`PROTOCOLO.md`](PROTOCOLO.md).

## Estrutura

```
data/         README.md com fontes; data/raw/ (ignorado no git) com Mem-Gallery, MemEye e trajetórias EMemBench
src/sono/     código: backend VLM local (MLX), carregadores, memórias baseline, embeddings, pontuação oficial
eval/         scripts de execução: run_dialog_bench.py (Mem-Gallery, MemEye), run_emembench.py (Crafter)
models/       pesos locais (ignorados no git)
experiments/  uma pasta datada por execução: configs, predições brutas, metrics.json, results.md
tests/        testes mínimos (pytest)
third_party/  clones dos repositórios oficiais (ignorados no git; commits em data/README.md)
```

## Ambiente

```bash
export PATH=$HOME/.local/bin:$PATH
uv venv --python 3.11 .venv && source .venv/bin/activate
uv pip install -r requirements.txt     # versões exatas: requirements.lock.txt
python -m pytest -q tests
```

## Rodar as baselines zero

```bash
bash experiments/2026-12-11_baselines_zero/run.sh
```

Regras: sem treino pesado, sem nuvem/API paga, git só local (sem push).
