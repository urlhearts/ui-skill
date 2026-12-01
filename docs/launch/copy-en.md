# English launch copy

## Show HN

**Title**

```text
Show HN: UI Skill – one sentence to a 6–8 route, browser-tested site
```

**Body**

```text
I kept running into the same failure with AI-generated websites: the first screen looked plausible, then every page underneath was a thinner version of the homepage. Loading more reference templates into context made the output more expensive and more imitative, not more coherent.

UI Skill is a portable Agent Skill that turns a short brief into a structured design contract, then into a 6–8 route site. It composes from 303 distilled visual fingerprints, 39 structural pattern cards, principles, a style capsule, and an explicit negative pattern. It does not put 300 template documents in the prompt, and it does not redistribute the source corpus.

The part I care most about is the confidence gate. If the brief is ambiguous, it returns 2–3 candidate directions instead of forcing a template. When it builds, it writes DESIGN.md and prompt.md first, then checks routes, responsive behavior, keyboard access, and interactions in a browser.

Six industry demos and the 303-entry catalog are here:
https://urlhearts.github.io/ui-skill/

Source and install instructions:
https://github.com/urlhearts/ui-skill

It is early, non-commercial (CC BY-NC 4.0), and quality still depends on the host model. I would especially value feedback on the retrieval model, the multi-route output, and whether the six demos feel genuinely different rather than recolored.
```

## Reddit — agent workflow angle

**Suggested communities:** r/ClaudeAI, r/Codex (check current rules first)

**Title**

```text
I built a portable UI skill that refuses to dump 300 templates into context
```

**Body**

```text
I have been experimenting with a reusable frontend workflow for coding agents. The recurring problem was not that the model could not write CSS. It was that the output collapsed into the same hero / three cards / gradient pattern, and the second and third pages had no real page job.

The approach I landed on:

1. Parse the brief into scenario, audience, jobs, objects, and confidence.
2. If confidence is low, return 2–3 candidate directions instead of building.
3. Retrieve a small set of structural patterns, principles, one style capsule, and a few visual fingerprints.
4. Write DESIGN.md and prompt.md before code.
5. Build 6–8 connected routes with at least four substantive sections each.
6. Check routes, responsiveness, keyboard access, and interactions.

There are 303 fingerprints and 39 structural cards, but only a handful are retrieved for any direction. The source template corpus is not included; the public catalog is a distilled, design-bearing representation.

Live showcase with six industries: https://urlhearts.github.io/ui-skill/

I would be interested in where this still feels generic, and whether the direction-selection step is useful in practice.
```

## Reddit — design angle

**Suggested communities:** design engineering or web development communities that allow project posts

**Title**

```text
Six industries, six different spatial systems — testing a composable UI-generation skill
```

**Body**

```text
I wanted to test whether a UI-generation workflow could preserve genuine spatial variety instead of applying different colors to the same layout.

Six cases:

- Community healthcare — poster stack, soft pastel, appointment flow
- Cold-chain logistics — control-room density, exception-first hierarchy
- Museum — salon hanging, object-led editorial pacing
- Architecture — archive grid, drawing-led case files
- Personal finance — chapter route, numeric dashboard
- Specialty coffee — product pedestal, warm editorial commerce

Each has 4–7 routes and its own information architecture. I deliberately did not ask for “a beautiful landing page”; the workflow starts with page jobs and a design contract.

The showcase: https://urlhearts.github.io/ui-skill/

The underlying skill retrieves from 303 distilled fingerprints and 39 structural pattern cards, rather than loading 300 templates into context. I would value critique from a design perspective: which of these still feels like surface styling rather than a spatial argument?
```

## Reddit — builder angle

**Suggested communities:** r/SideProject or another community whose rules permit launches

**Title**

```text
One sentence → a multi-page site, with the prompt and design notes saved
```

**Body**

```text
Most AI site demos stop at a homepage. I built a workflow that treats the whole surface as the deliverable: 6–8 routes, four or more substantive sections per route, reusable content state, and a browser check.

It also saves the design contract and build prompt, so the result is inspectable rather than a one-off chat artifact. If the brief is ambiguous, it shows 2–3 candidate directions instead of guessing.

Six live examples and the source: https://urlhearts.github.io/ui-skill/

CC BY-NC 4.0, so free for non-commercial use. Feedback on where the workflow breaks would be more useful than a generic “cool.”
```

## X / Twitter thread

**Post 1**

```text
One sentence in.
A six-to-eight-route website out.

UI Skill is a portable design workflow for coding agents. Not 300 templates stuffed into context—303 distilled fingerprints composed into a real information architecture.

Six industries, six spatial systems:
https://urlhearts.github.io/ui-skill/
```

Attach `demo.gif`.

**Post 2**

```text
Most AI site generators stop at the hero.

UI Skill asks for the whole surface:
→ 6–8 connected routes
→ 4+ substantive sections per route
→ shared states and interactions
→ responsive and keyboard checks
→ DESIGN.md + prompt.md as inspectable artifacts
```

**Post 3**

```text
The core technical bet:

303 templates should not become 303 prompt attachments.

Pattern cards decide what the page must communicate.
Fingerprints decide how the composition can feel different.
Only a small deliberate set is retrieved for each direction.
```

**Post 4**

```text
Low confidence should not produce confident nonsense.

When the brief is ambiguous, the skill returns 2–3 candidate directions with a rationale instead of forcing a template onto the problem.
```

**Post 5**

```text
Same request format, six different outcomes:

Healthcare → Poster Stack
Logistics → Control Room
Museum → Salon Hanging
Architecture → Archive Grid
Finance → Chapter Route
Coffee → Product Pedestal

The difference is information architecture, not a color swap.
```

Attach the six-image grid or the comparison image.

**Post 6**

```text
It runs on the open SKILL.md convention.

Codex · Claude Code · Cursor · Gemini CLI · Cline · Zed · Warp · OpenCode

Install:
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
```

**Post 7**

```text
The repo is early. Quality still depends on the host model.

What I want to learn:
– where does the multi-route output get thin?
– when does the retrieval still collapse into “generic SaaS”?
– is the confidence gate useful or annoying?

Try it and tell me what breaks.
```

## LinkedIn

```text
AI-generated websites have a gravity problem. The first screen looks plausible, then every route underneath becomes a thinner version of the same hero-card-gradient page.

I built UI Skill to test a different workflow: start with page jobs and a design contract, retrieve a small set of structural and visual patterns, build 6–8 connected routes, then verify the result in a browser.

The corpus contains 303 templates. The skill does not load all of them into context. It distills them into visual fingerprints, combines them with structural pattern cards, and makes the selection visible in DESIGN.md and prompt.md.

Six industries are live in the showcase—healthcare, cold-chain logistics, a museum, an architecture studio, personal finance, and specialty coffee. The goal is not “six color palettes.” It is six different spatial and informational arguments.

Showcase: https://urlhearts.github.io/ui-skill/

For design and AI-tooling people: where should the design decision live—in the model, in the template, or in a reusable skill with an explicit contract?
```

## Dev.to / Medium

Use [`blog-post.md`](blog-post.md). Suggested tags: `ai`, `webdev`, `design`, `opensource`.

Suggested canonical URL: the GitHub repository or the live showcase. Add one GIF near the top and one comparison image after the six-case section.
