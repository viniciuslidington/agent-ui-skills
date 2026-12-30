# Agent UI Skills (`ui-ux-polish` + `ui-motion-craft`)

Suíte modular de **Design Engineering** no padrão aberto de Agent Skills, compatível com **Claude Code**, **OpenAI Codex** e **Google Antigravity** para projetos **Web, PWA e Mobile (Flutter, React Native/Expo, SwiftUI e Jetpack Compose)**.

- **[`ui-ux-polish`](ui-ux-polish/SKILL.md)** *(12 arquivos)* — Fluxo de **6 passes estruturais e visuais** + **20 Leis de UX** (Jakob, Miller, Hick, Fitts, Gestalt, Reconhecimento, Von Restorff, Posição Serial, Gradiente de Meta, Tesler, Postel, Occam, Doherty `<400ms`, Pico-Fim, Loops de Feedback e Estética-Usabilidade com guardrail), grade 8pt, raios concêntricos, escala tipográfica de 4 níveis (`tabular-nums`), hero *edge-to-edge* / faixa tonal SaaS, vidro seguro WCAG AA, luz ambiente e volume tátil + auditor CLI `audit_ui_tokens.py`.
- **[`ui-motion-craft`](ui-motion-craft/SKILL.md)** *(11 arquivos)* — Doutrina **"Fast, Quiet, Physical"**, **15 leis de física e timing** (`<300ms`, compositor-only, interrompível, `prefers-reduced-motion`), **13 padrões de micro-interação** (press `0.97`, abas deslizantes, contador rolante tabular, cards expansíveis da origem, botões magnéticos e spotlight exclusivos de desktop `pointer: fine`, morphing de ícones, botões expansíveis, slide direcional com inversão RTL, ordenação FLIP, drag-and-drop acessível e Undo animado restaurando no slot exato) + auditor CLI `audit_motion.py`.

---

## Instalação Rápida no macOS (1 comando com symlinks)

Clone o repositório e execute o `./install.sh` para criar os **symlinks** automaticamente no **Claude Code** (`~/.claude/skills/`), **OpenAI Codex** (`~/.agents/skills/`) e **Google Antigravity** (`~/.gemini/config/skills/` e `~/.gemini/skills/`):

```bash
git clone https://github.com/viniciuslidington/agent-ui-skills.git ~/agent-ui-skills
cd ~/agent-ui-skills
chmod +x install.sh
./install.sh
```

> Como a instalação usa symlinks apontando para `~/agent-ui-skills`, sempre que você atualizar com `git pull`, todas as ferramentas recebem a versão nova automaticamente.

### Instalação dentro de um projeto específico (opcional)

```bash
~/agent-ui-skills/install.sh --project /caminho/do/seu/projeto
```

Outras opções úteis:
- `./install.sh --copy` — copia as pastas em vez de criar symlinks
- `./install.sh --uninstall` — remove os symlinks instalados

---

## Como Usar

| Ferramenta | Invocação Explícita | Ativação Automática |
| :--- | :--- | :--- |
| **Claude Code** | `/ui-ux-polish` ou `/ui-motion-craft` | Peça para polir, redesenhar, auditar UX ou animar uma tela |
| **OpenAI Codex** | `$ui-ux-polish` ou `$ui-motion-craft` | Mesmos gatilhos naturais em Web, PWA ou Mobile |
| **Google Antigravity** | *"use a skill `ui-ux-polish`"* / *"use `ui-motion-craft`"* | Mesmos gatilhos naturais no IDE ou Cloud |

### Fluxo recomendado (2 em 1)

1. Rode primeiro **`ui-ux-polish`** para corrigir hierarquia, leis cognitivas, grade 8pt, tipografia, superfícies e volume tátil.
2. Rode em seguida **`ui-motion-craft`** para adicionar física de mola, transições `< 300ms` e micro-interações.

---

## Auditores Automáticos (Python 3 — zero dependências)

```bash
# Auditar estrutura visual, 8pt grid, 4 fontes, PWA e vidro
python3 ~/.claude/skills/ui-ux-polish/scripts/audit_ui_tokens.py ./src --platform auto

# Auditar física de movimento, easing, layout thrashing, RTL, pointer guard e reduced-motion
python3 ~/.claude/skills/ui-motion-craft/scripts/audit_motion.py ./src --platform auto
```

Meta recomendada em ambos os auditores: **`>= 85/100`** com **`0` erros** (`--strict` para CI/PRs).

---

## Demos Offline Incluídas

Abra no navegador (funcionam 100% offline, sem dependências externas):
- `ui-ux-polish/examples/web-pwa-flight-tracker.html` — stepper interativo `0/6 → 6/6` + Light/Dark
- `ui-motion-craft/examples/web-pwa-motion-playground.html` — playground interativo dos **13 padrões** + toggles *With/Without*, *LTR/RTL*, *Reduced Motion* e *Light/Dark*
