#!/usr/bin/env python3
"""Runner sequencial da replicação da nova tese no 3º VLM local (Ministral-3-3B-Instruct-2512-4bit).

Espelha experiments/2026-12-18_replicacao_vlm2/run_vlm2.sh com:
- execução sequencial (1 etapa por vez), nice -n 10, máx. 2 threads;
- retomada segura (pula qualquer execução com metrics.json válido);
- isolamento completo de caches em SONO_DATA_ROOT=/Users/naubergois/Projetos/sono-memoria-agentes-vlm3
  com dados e modelo em /Volumes/My Passport/sono-memoria-agentes-offload/;
- proteção contra concorrência com processos de inferência do usuário;
- sentinela clara VLM3_<STAGE>_DONE ao concluir.

Uso:
  python3 experiments/2026-12-19_replicacao_vlm3/run_vlm3.py [ALL|H3|RAG|FULL] [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MAIN_PROJ = Path("/Users/naubergois/Projetos/sono-memoria-agentes")
VENV_PYTHON = MAIN_PROJ / ".venv/bin/python"
OFFLOAD_ROOT = Path("/Volumes/My Passport/sono-memoria-agentes-offload")
VLM3_EXT = OFFLOAD_ROOT / "sono-memoria-agentes-vlm3"
VLM3_ROOT = Path(os.environ.get("VLM3_ROOT", "/Users/naubergois/Projetos/sono-memoria-agentes-vlm3"))
MODEL_NAME = "Ministral-3-3B-Instruct-2512-4bit"
MODEL_DIR = Path(os.environ.get("MODEL", str(VLM3_ROOT / "models" / MODEL_NAME)))
EXP_DIR = REPO_ROOT / "experiments/2026-12-19_replicacao_vlm3"
LOG_DIR = EXP_DIR / "logs"

MG4 = [
    "Academic_Animal_Pet_Research_Life",
    "Fashion_Personal_Care_Lifestyle_Shopping",
    "Home_Repair_Maintenance_Cleaning",
    "Landscape_Travel_Architecture_Nature",
]
H3P = [
    "--store-ratio", "0.6",
    "--chunk-input-tokens", "1500",
    "--summ-top-k", "3",
    "--summ-token-budget", "16000",
]

NT_ARGS = {
    "C1": ["--nt-mechs=", "--nt-notes", "idx"],
    "FULL": ["--nt-mechs", "m1,m2,m3,m4", "--nt-notes", "idx"],
    "M1_h3": ["--nt-mechs", "m1", "--nt-notes", "h3"],
}

CONFLICT_PATTERN = r"eval/run_(emembench|dialog_bench)|run_modelos_unidades_ouro|benchmark-caatinga-cerrado-gfm|mlx_vlm"


def now_str() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg: str) -> None:
    print(msg, flush=True)


def ensure_symlinks() -> None:
    (VLM3_ROOT / "models").mkdir(parents=True, exist_ok=True)
    (VLM3_ROOT / "data").mkdir(parents=True, exist_ok=True)
    (VLM3_EXT / "data/cache").mkdir(parents=True, exist_ok=True)

    links = {
        VLM3_ROOT / "models" / MODEL_NAME: VLM3_EXT / "models" / MODEL_NAME,
        VLM3_ROOT / "models/all-MiniLM-L6-v2": OFFLOAD_ROOT / "sono-memoria-agentes/models/all-MiniLM-L6-v2",
        VLM3_ROOT / "models/siglip2-base-patch16-384": OFFLOAD_ROOT / "sono-memoria-agentes/models/siglip2-base-patch16-384",
        VLM3_ROOT / "data/raw": OFFLOAD_ROOT / "sono-memoria-agentes/data/raw",
        VLM3_ROOT / "data/cache": VLM3_EXT / "data/cache",
    }
    for dst, src in links.items():
        if not src.exists():
            log(f"ABORT: caminho alvo não existe no My Passport: {src}")
            sys.exit(1)
        if not dst.exists() and not dst.is_symlink():
            dst.symlink_to(src)
        if not dst.is_symlink():
            log(f"ABORT: {dst} precisa ser symlink apontando para {src}")
            sys.exit(1)

    if not (MODEL_DIR / "config.json").is_file():
        log(f"ABORT: modelo não encontrado em {MODEL_DIR}")
        sys.exit(1)
    if not VENV_PYTHON.is_file():
        log(f"ABORT: Python da venv não encontrado em {VENV_PYTHON}")
        sys.exit(1)


def check_no_conflict() -> None:
    res = subprocess.run(["pgrep", "-fl", CONFLICT_PATTERN], capture_output=True, text=True)
    if res.returncode == 0 and res.stdout.strip():
        log(f"ABORT: outra inferência ativa {now_str()}")
        log(res.stdout.strip())
        sys.exit(1)


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    env["SONO_DATA_ROOT"] = str(VLM3_ROOT)
    env["TOKENIZERS_PARALLELISM"] = "false"
    env["HF_HUB_OFFLINE"] = "1"
    for var in (
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "MLX_NUM_THREADS",
        "TORCH_NUM_THREADS",
        "RAYON_NUM_THREADS",
    ):
        env[var] = "2"
    return env


def build_plan(stage: str) -> list[tuple[str, str, list[str]]]:
    py = str(VENV_PYTHON)
    model_str = str(MODEL_DIR)

    def me(run_name: str, baseline: str, extra: list[str]) -> tuple[str, str, list[str]]:
        cmd = [
            py, "eval/run_dialog_bench.py",
            "--benchmark", "memeye",
            "--baseline", baseline,
            *extra,
            "--n-per-task", "0", "--seed", "0",
            *H3P,
            "--model", model_str,
            "--out", str(EXP_DIR / "memeye"),
        ]
        return ("memeye", run_name, cmd)

    def mg(run_name: str, baseline: str, extra: list[str]) -> tuple[str, str, list[str]]:
        cmd = [
            py, "eval/run_dialog_bench.py",
            "--benchmark", "memgallery",
            "--baseline", baseline,
            *extra,
            "--tasks", *MG4,
            "--n-per-task", "0", "--seed", "0",
            *H3P,
            "--model", model_str,
            "--out", str(EXP_DIR / "memgallery"),
        ]
        return ("memgallery", run_name, cmd)

    def em(run_name: str, baseline: str, extra: list[str]) -> list[tuple[str, str, list[str]]]:
        out = []
        for s in (1, 2, 3, 4):
            cmd = [
                py, "eval/run_emembench.py", "answer",
                "--seed", str(s),
                "--difficulties", "-1", "50",
                "--baseline", baseline,
                "--batch-size", "1",
                *extra,
                *H3P,
                "--model", model_str,
                "--out", str(EXP_DIR / f"emembench_s{s}"),
            ]
            out.append((f"emembench_s{s}", run_name, cmd))
        return out

    def nt(sys_name: str, mode: str) -> list[tuple[str, str, list[str]]]:
        extra = [*NT_ARGS[sys_name], "--tag", f"_{sys_name}"]
        rname = f"nt_{mode}_{sys_name}"
        bline = f"nt_{mode}"
        return [me(rname, bline, extra), mg(rname, bline, extra), *em(rname, bline, extra)]

    h3_jobs = [
        me("summ_rag", "summ_rag", []),
        mg("summ_rag", "summ_rag", []),
        *em("summ_rag", "summ_rag", []),
        *em("summ_full", "summ_full", []),
    ]
    rag_jobs = [job for s in ("M1_h3", "C1", "FULL") for job in nt(s, "rag")]
    full_jobs = em("nt_full_FULL", "nt_full", [*NT_ARGS["FULL"], "--tag", "_FULL"])

    if stage == "H3":
        return h3_jobs
    if stage == "RAG":
        return rag_jobs
    if stage == "FULL":
        return full_jobs
    return [*h3_jobs, *rag_jobs, *full_jobs]


def metrics_valid(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        json.loads(path.read_text(encoding="utf-8"))
        return True
    except Exception:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Runner sequencial VLM 3 (Ministral-3-3B-Instruct-2512-4bit)")
    parser.add_argument("stage", nargs="?", default="ALL", choices=["ALL", "H3", "RAG", "FULL"])
    parser.add_argument("--dry-run", action="store_true", default=(os.environ.get("DRYRUN") == "1"))
    args = parser.parse_args()

    plan = build_plan(args.stage)
    if args.dry_run:
        for d, b, cmd in plan:
            log(f"[dry] {d}/{b} :: {shlex.join(cmd)}")
        log(f"[dry] fim ({args.stage}) total={len(plan)}")
        return 0

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ensure_symlinks()
    check_no_conflict()
    env = build_env()

    os.chdir(REPO_ROOT)
    log(f"VLM3_START stage={args.stage} total={len(plan)} model={MODEL_DIR} {now_str()}")

    for idx, (d, b, cmd) in enumerate(plan, start=1):
        mpath = EXP_DIR / d / b / "metrics.json"
        if metrics_valid(mpath):
            log(f"skip [{idx}/{len(plan)}] {d}/{b}")
            continue
        log(f"start [{idx}/{len(plan)}] {d}/{b} {now_str()}")
        run_log = LOG_DIR / f"{d}_{b}.log"
        with run_log.open("w", encoding="utf-8") as lf:
            proc = subprocess.run(["nice", "-n", "10", *cmd], stdout=lf, stderr=subprocess.STDOUT, env=env)
        log(f"done [{idx}/{len(plan)}] {d}/{b} rc={proc.returncode} {now_str()}")
        if proc.returncode != 0 or not metrics_valid(mpath):
            log(f"ABORT: {d}/{b} falhou (rc={proc.returncode}) {now_str()} — ver {run_log}")
            return 1

    log(f"VLM3_{args.stage}_DONE {now_str()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
