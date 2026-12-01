# Routing Policy

Use this policy to decide the handling primitive with the least ceremony that still protects quality.

## Decision order

1. **Normal workflow**
   - Use when the task is one-off, simple, and does not need a reusable specialist process.

2. **Single specialist skill**
   - Use when one installed skill clearly owns the task.
   - Prefer the most specific skill over a general controller.

3. **Controller / front door**
   - Use when the work spans a persistent lifecycle, project package, multiple specialist departments, or stage routing.
   - Controllers preserve project truth and coordinate work; they should not add ceremony to simple specialist requests.

4. **Minimal skill chain**
   - Use when two or more distinct specialist outcomes are required.
   - State the order only when it helps the user.
   - Avoid parallel skills that duplicate the same judgment.

5. **Update an existing skill**
   - Prefer when an existing skill already owns the domain and the missing behavior is a natural extension of its scope.
   - Especially prefer an update when a new skill would share most triggers, inputs, outputs, or quality rules with the existing one.

6. **New skill recommendation**
   - Use only for a repeatable capability gap with a clear trigger boundary and durable value.
   - Provide a concrete build recommendation, not just a catchy name.

7. **Automation**
   - Use when the core need is time-based or condition-based repetition: recurring briefs, scheduled checks, alerts, reminders, periodic harvests.
   - A skill may define *how* to do the work while an automation defines *when* to run it.

8. **Plugin / connector**
   - Use when the blocker is authenticated external-system access or action.
   - Do not build a skill to imitate access the system does not have.

## Multi-skill chaining

A chain is justified when each step transforms the work for the next step.

Examples of legitimate patterns:

- failure reconstruction -> reproducible lab validation -> reusable architecture pattern
- publisher/creator -> independent reviewer -> remediation by creator
- project controller -> focused specialist -> project-state refresh

Avoid chains that exist only because the skills are related by topic.

## Capability gap classification

### Full match
An installed skill directly owns the job. Use it.

### Partial match
An installed skill owns the domain but lacks one repeatable behavior. Recommend updating it.

### Composite match
Several installed skills together cover the job with non-overlapping responsibilities. Use the smallest chain.

### No match, not reusable
Handle normally. Do not recommend skill growth.

### No match, reusable
Recommend a new skill with concrete scope and triggers.

### Access gap
Recommend the appropriate connector/plugin rather than a skill.

### Timing gap
Recommend an automation, optionally paired with an existing skill for execution behavior.

## New skill recommendation template

Use only the fields that help the user decide:

- **Proposed skill:** descriptive hyphenated name
- **Job:** one sentence
- **Triggers:** 3-6 realistic user phrases or conditions
- **Inputs:** what it consumes
- **Outputs:** what durable artifact or result it produces
- **Tools/connectors:** only those actually needed
- **Fits with:** relevant existing skills and boundaries
- **Why new:** why an update/automation/plugin/normal workflow is insufficient

## Library hygiene

When repeated routing ambiguity appears, recommend library maintenance rather than training the user to remember more names.

Watch for:

- duplicate trigger language across skills
- controllers competing with specialists for narrow tasks
- a specialist becoming an accidental controller
- one skill growing into unrelated domains
- two skills producing essentially the same output
- repeated user requests with no natural owner
- a recurring manual chain that deserves a controller

The goal is not the fewest skills. The goal is an organization the user can operate without memorizing the org chart.
