# Nota de decisão (RASCUNHO) — Licença, Zenodo DOI e cópia `/workspace/sono-nt`

Data da preparação: 28/12/2026. Preparado por Kimi a pedido do Nauber (card #20).
**Status: nenhuma licença foi decidida, nenhum arquivo `LICENSE` foi criado/alterado, nenhum release ou upload no Zenodo foi feito e nenhum DOI foi gerado.** Publicar release, arquivar no Zenodo ou submeter ao Editorial Manager só com aprovação explícita do Nauber e dos coautores.

## 1. Versão correta do código e do manuscrito

- A versão vigente **não** é mais `rev2` (`f0c1bf9`). A versão que corresponde ao pacote da Information Fusion pronto é o commit **`50f4b04b94917141210307fd8caf3292d0b87a6b`** (Revisão 4), presente nas branches `main` e `revisao-lobo-2` de `~/Projetos/sono-memoria-agentes` (repositório remoto `https://github.com/naubergois/sono-memoria-agentes`).
- Verificações refeitas nesta data no commit `50f4b04`:
  - `python3 paper/audit_manuscript.py` → `checks: 699 failures: 0`, `49 cited keys, 49 bib entries`.
  - `paper/main.pdf` e `paper/submission_IF/Manuscript_Information_Fusion.pdf` são byte-idênticos: SHA-256 `5870b16e5a911460e64bfba288a4c738309b8948c4bf00254a8065a008d8f81d`, 35 páginas.
- **Atenção ao GitHub remoto:** não foi feito `git push` nesta rodada. Antes de arquivar no Zenodo (que lê o GitHub), o Nauber precisa verificar qual commit está no `main` do GitHub e autorizar o push da versão correta. Se o Zenodo arquivar um commit antigo (`f0c1bf9` ou anterior), o DOI apontará para o texto/manuscrito defasado.

## 2. Licença do repositório — comparação técnica para decisão dos autores

O `README.md` (linha 182) declara: *"License of this repository: to be confirmed by the authors. Planned: Apache-2.0 or MIT for code; CC-BY-4.0 for MemEye/Mem-Gallery derivatives; EMemBench-derived artifacts under CC BY-NC 4.0."*

| Aspecto | MIT | Apache-2.0 |
| --- | --- | --- |
| Simplicidade e permissividade | Muito simples (21 linhas), permissiva | Permissiva, texto mais longo e explícito |
| Licença de patente | Não tem cláusula explícita de concessão de patente | **Tem concessão explícita de licença de patente** e cláusula de retaliação (§3) |
| Atribuição / aviso de modificação | Exige manter aviso de copyright e licença | Exige aviso de licença e indicação de arquivos modificados (`NOTICE` opcional) |
| Adequação ao artigo | Suficiente se o objetivo for reúso máximo com mínima burocracia | **Recomendada se coautores quiserem clareza jurídica sobre patentes** em métodos de fusão/índice |

- **Recomendação técnica:** Apache-2.0 para o código (mais explícita em patente, relevante para um sistema com módulos M1–M4 e publicação em periódico), ou MIT se os coautores preferirem simplicidade máxima. A escolha pertence aos 6 autores.
- **Sub-licenças por origem (já previstas no README e na declaração de disponibilidade):**
  - Código próprio: Apache-2.0 **ou** MIT (a escolher).
  - Derivados de MemEye e Mem-Gallery: CC-BY-4.0 (Manuscript e Cover Letter informam licenças upstream MemEye Apache-2.0 e Mem-Gallery MIT; confirmar a consistência entre `CC-BY-4.0` para derivados e a licença upstream de cada benchmark antes de publicar).
  - Derivados de EMemBench: **CC BY-NC 4.0** obrigatoriamente (restrição não-comercial upstream — não publicar derivados EMemBench sob licença permissiva de código).

## 3. Zenodo DOI — rascunho de metadados (não arquivado)

O arquivo `draft.zenodo.json` nesta mesma pasta contém os metadados sugeridos para um depósito no Zenodo (título do manuscrito, 6 autores com ORCIDs quando conhecidos, palavras-chave, licença **em branco/provisória** até decisão e descrição curta). Não contém DOI porque nenhum DOI existe ainda.

Passos que **só o Nauber pode executar/autorizar**:
1. Decidir a licença com os coautores e commitar o `LICENSE` correspondente (atualizando a linha 182 do `README.md` e, se quiser, o `Data and code availability` — cuidado: qualquer alteração no `main.tex` exige recompilar e garantir que continua em **≤ 35 páginas** e com auditoria `699/699`; hoje o manuscrito já está exatamente em 35 páginas).
2. Fazer push da branch/commit aprovado para `github.com/naubergois/sono-memoria-agentes` (ação externa, não executada aqui).
3. No Zenodo (`zenodo.org`), conectar a conta do GitHub (`naubergois`), ativar o repositório e criar uma **Release** (ou usar "Upload" manual com zip do commit). Para obter um DOI reservado antes do upload final, criar o depósito como rascunho no Zenodo e clicar em "Reserve DOI" — esse DOI real (formato `10.5281/zenodo.XXXXXXX`) é o que pode entrar na submissão.
4. Somente se o DOI for incluído na submissão, atualizar `Data and code availability` no `main.tex` (e recompilar/validar 35 páginas e auditoria 699/699) ou informar o DOI no campo de dados/código do Editorial Manager.

## 4. Cópia `/workspace/sono-nt` (computador do bot)

- Neste Mac, `/workspace` **não existe** (`ls: /workspace: No such file or directory`): esse caminho fica no **computador do bot**, não neste Mac mini. Por isso não foi possível acessá-lo ou atualizá-lo daqui sem sessão remota autorizada.
- O card citava `/workspace/sono-nt` em `40d5b33` (auditoria 672/672) e a `rev2` (`f0c1bf9`). Ambas estão defasadas em relação a **`50f4b04`** (auditoria 699/699, 35 páginas, 12 referências da Information Fusion citadas).
- **Ação recomendada quando o Nauber abrir o computador do bot:** marcar `/workspace/sono-nt` como obsoleta (renomear para `sono-nt-OBSOLETO-40d5b33` ou colocar um `OBSOLETO_LEIA-ME.txt` na raiz avisando que a versão vigente é o commit `50f4b04` em `naubergois/sono-memoria-agentes`) ou atualizá-la com `git fetch origin && git checkout 50f4b04b94917141210307fd8caf3292d0b87a6b` (conferindo antes `git status` para não perder alterações locais de outras IAs).
