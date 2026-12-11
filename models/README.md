# models/

Pesos locais (ignorados pelo git). Baixados com `huggingface_hub.snapshot_download`:

| Pasta | Repo HF | Uso |
|---|---|---|
| Qwen3-VL-4B-Instruct-4bit | mlx-community/Qwen3-VL-4B-Instruct-4bit | VLM de resposta e de legendagem (MLX, 4 bits) |
| all-MiniLM-L6-v2 | sentence-transformers/all-MiniLM-L6-v2 | embeddings de texto (RAG denso) |
| siglip2-base-patch16-384 | google/siglip2-base-patch16-384 | embeddings imagem-texto (RAG denso) |

As revisões exatas (sha) estão em `experiments/<run>/env.json`.
