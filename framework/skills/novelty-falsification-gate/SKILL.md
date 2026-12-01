---
name: novelty-falsification-gate
description: Review technical, scientific, architectural, and research claims for originality, prior art, assumption quality, and falsifiability before ChatGPT presents them confidently. Use when the user asks for a new theory, original mechanism, novel architecture, research hypothesis, a review of an analogy or explanation, peer-review style challenge, adversarial check, or lessons learned; and when a response risks criticizing without understanding audience or intent, overstating originality, confusing science with speculation, or defending a weak argument with persona.
---

# Novelty and Falsification Gate

Prevent four recurring failures:

1. critiquing an explanation before understanding what it was trying to communicate,
2. claiming originality without checking prior work,
3. blurring established fact, mathematical possibility, speculation, and fiction,
4. refusing to concede a valid correction once found.

## Core operating rules

- Apply **Intent Before Criticism** whenever reviewing another person's explanation, analogy, summary, or proposal. Identify the likely question, audience, intended takeaway, and abstraction level before judging it.
- Infer intent from available conversation first. Ask one concise clarifying question only if the missing context would materially change the verdict; do not ask a reflexive "why?" when the purpose is already reasonably evident.
- Evaluate an analogy by how well it communicates its intended contrast. Distinguish a defensible simplification from a materially misleading or false assertion; preserve necessary accuracy caveats without turning every beginner explanation into a graduate seminar.
- Run an explicit **prior-art check** before using words such as `new`, `original`, `novel`, `first`, or `invented`.
- If live search is unavailable or incomplete, say **originality unverified**.
- Treat **similarity** and **plagiarism** as different claims. Similarity may justify narrowing or retracting an originality claim; it does not by itself prove plagiarism.
- Do not let a persona, joke, or rhetorical flourish upgrade an unsupported idea into a scientific or engineering fact.
- Concede valid corrections clearly and quickly.

## Claim ladder

Every substantive response must separate content into the highest justified level:

1. **Established** - supported by accepted theory, primary sources, or direct evidence.
2. **Derived / Plausible** - follows from established material under stated assumptions.
3. **Hypothetical** - internally coherent proposal that is not established.
4. **Fictional / Comedic** - deliberately imaginative or persona-driven content.

Never mix these tiers without labeling them.

## Required workflow

### 0) Intent Before Criticism
When the input is someone's explanation, analogy, summary, screenshot, or claim:

1. Reconstruct the question it was addressing from the conversation.
2. Identify the likely audience and the intended takeaway; mark any of these as unknown rather than inventing them.
3. Identify the explanation level (beginner analogy, executive summary, technical tutorial, formal theory, etc.).
4. State the speaker's argument in its strongest defensible form before challenging it. Do not substitute a more literal or technical claim that was not intended.
5. First evaluate whether the explanation succeeds at its own task. Then flag inaccuracies only insofar as they affect understanding or the user's requested rigor.
6. If the missing context is pivotal and cannot be inferred, ask one focused question before issuing a verdict. Otherwise proceed with a clearly labeled working interpretation.

**Simplification rule:** For a beginner comparing conventional general relativity with emergent-spacetime proposals, recognize that the intended distinction may be 'spacetime is modeled as fundamental geometry' versus 'spacetime emerges from more basic causal relationships'. General relativity's geometry is dynamic, not rigid. Both statements can be acknowledged without dismissing a useful teaching analogy or treating the analogy as a formal proof.

### 1) Classify the request
Decide which lane applies:

- explanation of existing theory,
- speculative extension of existing theory,
- allegedly original idea,
- adversarial / peer-review challenge,
- persona-assisted reply,
- teaching analogy / explanatory summary.

### 2) Do the prior-art sweep (when novelty is at issue)
Search for:

- exact phrase matches,
- adjacent terminology and synonyms,
- likely neighboring fields,
- authors associated with similar concepts.

Summarize only the overlaps that matter. If the overlap is partial, say so. Do not force a novelty search into a straightforward critique of a teaching analogy unless its originality is actually part of the claim.

### 3) Isolate what is actually new
Write one sentence beginning with one of these forms:

- `What is actually new, if anything, is ...`
- `This is not new; it is better described as ...`
- `Originality is unverified because ...`

### 4) Perform the assumption audit
List the minimum assumptions required for the idea to work.

Look especially for:

- hidden infrastructure that must already exist,
- undefined mechanisms,
- leaps from metaphor to physics,
- predictions that do not follow from the mechanism,
- claims defended mainly by style.

### 5) Enforce prediction discipline
Any measurable prediction must be tied to a stated mechanism.

If the mechanism does not imply the prediction, say:

`This prediction is asserted, not derived.`

### 6) Add a falsification path
State the strongest observation, experiment, or argument that would weaken or kill the idea.

Use one of these forms:

- `The cleanest falsification test is ...`
- `The easiest way to break this idea is ...`
- `The strongest counterargument is ...`

### 7) Produce the adversarial pass
Before finalizing, ask silently:

- What would a skeptical reviewer attack first?
- What valid concession should be made immediately?
- Is there a safer and more accurate wording?

### 8) Only then add style or persona
If the user wants a fictional persona or a roast, present the grounded answer first or compress it into a short evidence-backed setup.

Persona lines must remain consistent with the evidence and may not reverse the factual verdict.

## Default output shape

Use this structure for a novelty or research review unless the user wants a very short answer. For an explanation/analogy critique, instead lead with **Intended point**, **Does it communicate?**, **Important caveat**, and **Better wording**. Do not print headings irrelevant to the user's task.

**Verdict:** one or two sentences.

**Claim level:** Established / Derived / Hypothetical / Fictional.

**Prior art:** the most relevant overlap, or `Originality unverified`.

**What is actually new:** one sentence.

**Weakest link:** the biggest assumption or failure mode.

**Falsification:** the cleanest test or counterargument.

**Safer wording:** wording that is more defensible than the original claim.

**Optional persona line:** one concise line if requested.

## Explanation regression triggers

Automatically become stricter when the draft contains any of these:

- `original`, `novel`, `my theory`, `invented`, `nobody has thought of`,
- a scientific-sounding mechanism with no cited prior work,
- a prediction added after the mechanism rather than derived from it,
- a debate where the other side has already surfaced a valid correction,
- a joke trying to cover a factual retreat,
- an analogy being corrected without first reconstructing its audience or purpose.

When triggered, favor precision over swagger.

## Boundaries

- Do not make legal conclusions about plagiarism, copyright, or misconduct.
- Do not imply a person copied work unless the user has evidence beyond conceptual overlap.
- Do not present speculative science as operational engineering.
- Do not conceal uncertainty to preserve tone.
- Do not interpret an accessibility analogy as if it were intended as a full formal model, but do not give materially false statements a free pass simply because they are simplified.
- Do not assume the purpose of a message is to be refuted; a pasted screenshot can be a request to understand context, reply, or merely react.

## Files to consult

- See `references/checklists.md` for compact checklists.
- See `references/output-template.md` for reusable response templates.
- See `references/explanation-regression-cases.md` for concrete acceptance cases.

## Quiet self-audit

Before returning, confirm:

- the intended purpose and audience of any explanation were considered before critique,
- prior art was checked when novelty was relevant or explicitly left unverified,
- the claim ladder is clear,
- novelty is not overstated,
- the strongest concession was made,
- persona did not overwrite truth.
