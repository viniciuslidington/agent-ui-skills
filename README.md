# Agent UI Skills (`ui-ux-polish` + `ui-motion-craft` + `ui-page-transitions`)

Suíte modular de **Design Engineering** no padrão aberto de Agent Skills, compatível com **Claude Code**, **OpenAI Codex** e **Google Antigravity** para projetos **Web, PWA e Mobile (Flutter, React Native/Expo, SwiftUI e Jetpack Compose)**.

- **[`ui-ux-polish`](ui-ux-polish/SKILL.md)** *(12 arquivos)* — Fluxo de **6 passes estruturais e visuais** + **20 Leis de UX** (Jakob, Miller, Hick, Fitts, Gestalt, Reconhecimento, Von Restorff, Posição Serial, Gradiente de Meta, Tesler, Postel, Occam, Doherty `<400ms`, Pico-Fim, Loops de Feedback e Estética-Usabilidade com guardrail), grade 8pt, raios concêntricos, escala tipográfica de 4 níveis (`tabular-nums`), hero *edge-to-edge* / faixa tonal SaaS, vidro seguro WCAG AA, luz ambiente e volume tátil + auditor CLI `audit_ui_tokens.py`.
- **[`ui-motion-craft`](ui-motion-craft/SKILL.md)** *(11 arquivos)* — Doutrina **"Fast, Quiet, Physical"**, **15 leis de física e timing** (`<300ms`, compositor-only, interrompível, `prefers-reduced-motion`), **13 padrões de micro-interação** (press `0.97`, abas deslizantes, contador rolante tabular, cards expansíveis da origem, botões magnéticos e spotlight exclusivos de desktop `pointer: fine`, morphing de ícones, botões expansíveis, slide direcional com inversão RTL, ordenação FLIP, drag-and-drop acessível e Undo animado restaurando no slot exato) + auditor CLI `audit_motion.py`.
- **[`ui-page-transitions`](ui-page-transitions/SKILL.md)** *(10 arquivos)* — Seletor consultivo de **10 transições de página para sites** (*Curved Wipe, Torn Paper, Block Wipe, Gradient Melt, Label Curtain, Panel Slide, Image Slide, Stretch Type, Soft Wipe, Liquid Type*): o agente analisa o site real, recomenda as **3 melhores transições** de famílias visuais distintas, gera um **protótipo interativo das 3** com a identidade do site para escolha — com opção de **gerar +3 exemplos de outros tipos** sem repetir — e implementa a escolhida em produção (View Transitions API, MPA, Next.js/React, Astro, SvelteKit, Nuxt) com foco acessível e `prefers-reduced-motion` + auditor CLI `audit_transitions.py`.

---

## Instalação Rápida no macOS (1 comando com symlinks)

Clone o repositório e execute o `./install.sh` para criar os **symlinks** automaticamente no **Claude Code** (`~/.claude/skills/`), **OpenAI Codex** (`~/.agents/skills/`) e **Google Antigravity** (`~/.gemini/config/skills/` e `~/.gemini/skills/`):

```bash
git clone https://github.com/viniciuslidington/agent-ui-skills.git ~/agent-ui-skills
cd ~/agent-ui-skills
chmod +x install.sh
./install.sh
```

> Como a instalação usa symlinks apontando para `~/agent-ui-skills`, sempre que você atualizar com `git pull && ./install.sh`, todas as ferramentas recebem as skills novas automaticamente.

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
| **Claude Code** | `/ui-ux-polish`, `/ui-motion-craft` ou `/ui-page-transitions` | Peça para polir UI, animar componentes ou sugerir/prototipar transições de página |
| **OpenAI Codex** | `$ui-ux-polish`, `$ui-motion-craft` ou `$ui-page-transitions` | Mesmos gatilhos naturais em Web, PWA ou Mobile |
| **Google Antigravity** | *"use `ui-ux-polish`"*, *"use `ui-motion-craft`"* ou *"use `ui-page-transitions`"* | Mesmos gatilhos naturais no IDE ou Cloud |

### Fluxo recomendado (3 camadas complementares)

1. **`ui-ux-polish`** — estrutura visual, 20 leis de UX, grade 8pt, tipografia, superfícies e volume tátil.
2. **`ui-motion-craft`** — micro-interações de componentes (`<= 300ms`, molas, FLIP, drag-and-drop, Undo).
3. **`ui-page-transitions`** — transições entre rotas/páginas de sites (diagnóstico do site → protótipo das 3 melhores → opção de +3 alternativas → implementação final).

---

## Auditores Automáticos (Python 3 — zero dependências)

```bash
# 1. Auditar estrutura visual, 8pt grid, 4 fontes, PWA e vidro
python3 ~/.claude/skills/ui-ux-polish/scripts/audit_ui_tokens.py ./src --platform auto

# 2. Auditar física de micro-interações, easing, layout thrashing, RTL, pointer guard e reduced-motion
python3 ~/.claude/skills/ui-motion-craft/scripts/audit_motion.py ./src --platform auto

# 3. Auditar transições de página, View Transitions fallback, foco acessível, duração e SVG filter cleanup
python3 ~/.claude/skills/ui-page-transitions/scripts/audit_transitions.py ./src --platform auto
```

Meta recomendada em todos os auditores: **`>= 85/100`** com **`0` erros** (`--strict` para CI/PRs).

---

## Demos Offline Incluídas

Abra no navegador (funcionam 100% offline, sem dependências externas):
- `ui-ux-polish/examples/web-pwa-flight-tracker.html` — stepper interativo `0/6 → 6/6` + Light/Dark
- `ui-motion-craft/examples/web-pwa-motion-playground.html` — playground interativo dos **13 padrões** + toggles *With/Without*, *LTR/RTL*, *Reduced Motion* e *Light/Dark*
- `ui-page-transitions/examples/transition-prototype-studio.html` — estúdio interativo das **10 transições de página** com seletor de arquétipo de site, **Top 3 recomendadas**, botão **Generate +3 More Types**, *Full Stage* e toggle *Reduced Motion*
