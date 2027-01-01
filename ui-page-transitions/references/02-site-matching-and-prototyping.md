# Site Matching Rubric & 3-Option Interactive Prototype Workflow

This guide specifies how the agent inspects a real website, selects the **Top 3
best-fitting transitions**, builds a live **3-option interactive prototype**
using the site's actual DNA, and handles iterative **"Generate 3 More
Alternatives"** requests without ever repeating a transition.

---

## 1. Site DNA Inspection Checklist (Stage 1)

Before recommending transitions, inspect the project's files and record these 6
signals in a brief internal summary:

1. **Brand Tone & Industry:** Creative portfolio, editorial/magazine, SaaS/AI
   tech, architecture/photography, e-commerce/catalog, or experimental studio?
2. **Surface Polarity & Palette:** Light canvas, dark canvas, or alternating
   dark-hero ↔ light-content pages? Extract exact hex/OKLCH values for
   background, surface, ink, and primary accent.
3. **Typography Personality:** Expressive display serif, heavy condensed sans,
   or clean geometric/UI sans?
4. **Hero Media Density:** Full-bleed photography/video across routes, split
   product/hardware imagery, or mostly typography & structured UI?
5. **Navigation Pattern & Frequency:** High-frequency utility routes (need
   `450ms–650ms` fast transitions) vs. narrative browsing (`650ms–900ms`
   expressive curtains).
6. **Routing Stack:** Static MPA (`<a>`), Vanilla SPA, Next.js App Router,
   React Router, Astro (`<ClientRouter />`), Vue/Nuxt, or SvelteKit.

---

## 2. Site Archetype Matching Matrix (Top 3 + Batch 2 + Batch 3)

Never recommend 3 transitions from the same visual family. Pick **Batch 1 (Top
3)** from **3 distinct families**, pre-rank **Batch 2 (Next 3)** in case the
user asks for *"mais 3 exemplos de outros tipos"*, and keep **Batch 3 (Final
4)** ready so all 10 transitions are explorable with zero duplicates:

| Site Archetype | Batch 1: Top 3 Recommended *(3 Distinct Families)* | Batch 2: "+3 More Alternatives" | Batch 3: Remaining 4 |
| :--- | :--- | :--- | :--- |
| **Creative Portfolio / Freelancer** | `1. Curved Wipe` (Curtain) · `7. Image Slide` (Media Portal) · `5. Label Curtain` (Branded Interstitial) | `6. Panel Slide` · `4. Gradient Melt` · `8. Stretch Type` | `3. Block Wipe`, `9. Soft Wipe`, `2. Torn Paper`, `10. Liquid Type` |
| **Editorial / Magazine / Craft Brand** | `2. Torn Paper` (Editorial Craft) · `10. Liquid Type` (Experimental Type) · `7. Image Slide` (Media Portal) | `5. Label Curtain` · `1. Curved Wipe` · `6. Panel Slide` | `9. Soft Wipe`, `8. Stretch Type`, `3. Block Wipe`, `4. Gradient Melt` |
| **SaaS / AI Studio / Modern Tech** | `9. Soft Wipe` (Atmospheric) · `6. Panel Slide` (Structural Split) · `4. Gradient Melt` (Organic Atmosphere) | `1. Curved Wipe` · `5. Label Curtain` · `3. Block Wipe` | `7. Image Slide`, `8. Stretch Type`, `2. Torn Paper`, `10. Liquid Type` |
| **Architecture / Photography / Luxury** | `7. Image Slide` (Media Portal) · `6. Panel Slide` (Structural Split) · `9. Soft Wipe` (Atmospheric) | `1. Curved Wipe` · `5. Label Curtain` · `10. Liquid Type` | `8. Stretch Type`, `3. Block Wipe`, `4. Gradient Melt`, `2. Torn Paper` |
| **Design Studio / Brutalist / Swiss Grid** | `3. Block Wipe` (Geometric Grid) · `8. Stretch Type` (Kinetic Type) · `6. Panel Slide` (Structural Split) | `1. Curved Wipe` · `5. Label Curtain` · `7. Image Slide` | `9. Soft Wipe`, `4. Gradient Melt`, `10. Liquid Type`, `2. Torn Paper` |
| **Music / Culture / Experimental Agency** | `4. Gradient Melt` (Organic) · `10. Liquid Type` (Distortion) · `8. Stretch Type` (Kinetic Type) | `3. Block Wipe` · `1. Curved Wipe` · `2. Torn Paper` | `5. Label Curtain`, `7. Image Slide`, `9. Soft Wipe`, `6. Panel Slide` |

### Scoring Override Rules
Adjust the default matrix above when concrete site inspection reveals strong
constraints:
- **No full-bleed photos on outgoing/incoming routes?** Demote `Image Slide`
  out of Batch 1 (replace with `Panel Slide` or `Soft Wipe`).
- **Dark-to-light route switches (e.g., dark landing -> white case study)?**
  Boost `Soft Wipe`, `Curved Wipe`, and `Block Wipe`.
- **Strong named top-level nav (`Work`, `Studio`, `Journal`, `Contact`)?**
  Boost `Label Curtain` and `Curved Wipe`.
- **High-traffic conversion site (SaaS pricing/docs)?** Keep Batch 1 strictly
  in the `<= 680ms` fast tier (`Soft Wipe`, `Panel Slide`, `Block Wipe` /
  `Image Slide`), placing expressive editorial curtains in Batch 2.

---

## 3. Building the Live 3-Option Prototype (Stage 3)

The goal of the prototype is that **the user feels the transitions on their own
brand before touching production routing**.

### Prototype Requirements
1. **Use the User's Real Brand Skin:**
   - Copy the site's actual CSS variables (background, elevated surface, primary
     text, muted text, accent color, font family stack).
   - Mirror 2–3 real routes from the site (e.g., `Home`, `Work`, `About` or
     `Overview`, `Pricing`, `Case Study`) with real headlines and structure from
     the inspected codebase.
2. **Self-Contained Interactive Chooser:**
   - Build a single standalone `.html` file (for example
     `transition-prototype.html` in a preview/artifact directory, never
     polluting production `src/` unless requested) modeled on
     [../examples/transition-prototype-studio.html](../examples/transition-prototype-studio.html).
   - Display **3 side-by-side interactive browser preview cards** (one per
     recommended transition) PLUS a **Large Stage Preview** button so the user
     can feel full-viewport timing and scale.
   - Clicking any route pill inside a card (`Home → Work → About`) or pressing
     `Play Transition` fires that exact transition live.
   - Include global preview controls:
     - **Speed Preset:** `Snappy (0.8×)` · `Balanced (1.0×)` · `Editorial (1.2×)`
     - **Reduced Motion Toggle:** lets the user verify the `prefers-reduced-motion`
       fallback immediately.
     - **Batch Switcher / "Generate 3 More Types" Indicator:** shows which batch
       is active (`Batch 1 of 3 — Top 3 Recommended`, `Batch 2 — +3 Alternatives`,
       `Batch 3 — Remaining 4`) so the user can even preview other families on
       demand or ask the agent to customize a new batch.
3. **Clear Rationale Beside Each Card:**
   - Include a 1-line **Why it fits your site** badge/caption under each of the
     3 transitions (`"Matches your dark-to-light hero switch without harsh seams"`).

---

## 4. Handling the User's Decision Loop (Stage 4)

Always present the user with a crisp structured prompt right after generating
the prototype:

```text
Protótipo interativo pronto com as 3 melhores transições para o seu site:
1. <Transition A> — <1-line site-specific rationale>
2. <Transition B> — <1-line site-specific rationale>
3. <Transition C> — <1-line site-specific rationale>

Qual você quer implementar no site?
- Escolher 1, 2 ou 3 (implemento direto no projeto com View Transitions + reduced-motion + foco)
- Gerar mais 3 exemplos de outros tipos (próximo lote: <Preview of next 3 distinct families>)
- Ajustar velocidade, cor da cortina ou combinar detalhes antes de implementar
```

### Batch Tracking Rules
- **Never repeat** a transition from Batch 1 in Batch 2, or from Batches 1–2 in
  Batch 3.
- When the user asks for **"mais 3"** (*"generate 3 more"*):
  1. Keep Batch 1 accessible (as a tab or history toggle in the prototype) so
     the user can still compare Batch 2 against Batch 1!
  2. Render **Batch 2** (3 new transitions from distinct remaining families)
     with the same real site brand skin.
  3. Offer: pick any of the 6 shown so far, OR generate **Batch 3** (the final
     4 transitions from the 10-transition catalog).
- Once the user chooses one transition, move straight to **Stage 5**
  ([03-framework-adapters.md](03-framework-adapters.md)) and implement it cleanly
  in production.
