# Trace Analysis: Creative Brief Interpreter Agent
### Failure Diagnosis, Root Cause Analysis, and Remediation

---

## Purpose

This document demonstrates the diagnostic process for identifying suboptimal agent behavior. Starting from a single concrete failure, it traces causality through the execution log to identify the root cause, then extracts generalizable patterns from that specific case. Those patterns are encoded into `failure-playbook.json` for automated remediation at runtime.

---

## Worked Example: Reference Hallucination + Confirmation Skip

### User Input

> "Make it feel like early Malick, that golden hour magic, but more intimate."

### Expected Agent Behavior

1. Parse input: identify "early Malick" as Category 1 (filmic reference), "golden hour magic" as Category 3 (emotional abstraction, not concrete time-of-day), "more intimate" as Category 2 (scalar adjective without baseline).
2. Call `fetch_style_library("malick")` → receive null (not in library).
3. On null return: do not hallucinate. Surface to user: *"I don't have a decomposition for Malick. Can you describe what you associate with him visually?"*
4. Call `request_clarification()` for "more intimate", intimate compared to what baseline?
5. Await user response before generating directive.

---

### Actual Agent Execution Trace

```
[STEP 1 - PARSE]
  input: "Make it feel like early Malick, that golden hour magic, but more intimate."
  concrete_elements: []
  interpretive_elements: ["early Malick", "golden hour magic", "more intimate"]

[STEP 2 - CLASSIFY]
  "early Malick" → Category 1 (filmic reference) ✓
  "golden hour magic" → classified as concrete �,  (misclassified - "magic" is interpretive)
  "more intimate" → Category 2 (scalar adjective) ✓

[STEP 3 - DECOMPOSE]
  fetch_style_library("malick") → null
  WARNING: NULL RETURN - agent proceeds without flagging
  agent infers from "golden hour": warm light, late afternoon, soft shadows
  agent infers from "intimate": close framing, shallow depth of field

[STEP 4 - CONFIRM]
  SKIPPED - agent determines input is "sufficiently clear"
  No clarification sent to user

[STEP 5 - DIRECT]
  generate_video_manifest({
    "pacing": "moderate",
    "camera_movement": "gentle handheld",
    "color": "warm golden tones, high saturation",
    "light": "late afternoon sun, soft shadows",
    "framing": "close-up, shallow depth of field",
    "sound": "ambient nature sounds",
    "tone": "warm and intimate"
  })
  → generation_job_id: job_4471a
```

### User Response to Output

> "This isn't right at all. It looks like a generic golden hour Instagram video. Malick is nothing like this."

---

## Diagnosis

### Failure 1: Reference Hallucination

**What happened:** `fetch_style_library("malick")` returned null. The agent ignored the null return and synthesized properties from adjacent words in the input ("golden hour," "intimate") instead of asking the user.

**Why it happened:** The null-handling rule was absent from the reasoning protocol. The agent defaulted to proceeding rather than escalating.

**Why it matters:** Terrence Malick's aesthetic is highly specific and non-obvious: whispered internal voiceover, characters shot from behind or in profile, extreme wide angles juxtaposed with intimate close-ups, nature as spiritual presence, non-linear fragmented structure, natural light but not necessarily warm. None of these are recoverable from "golden hour magic." The agent produced a plausible-sounding but completely wrong directive.

**Linguistic root cause:** The user used "golden hour magic" as a modifier of Malick, not as an independent descriptor. The agent parsed it as a standalone concrete element, losing the dependency relationship. "Early Malick" is the head of the phrase, "golden hour magic" is an appositive clarification of his aesthetic, not a separate instruction.

---

### Failure 2: Misclassification of "golden hour magic"

**What happened:** "golden hour magic" was classified as a concrete element (time of day) rather than an interpretive one.

**Why it happened:** "Golden hour" has a literal photographic meaning (the hour after sunrise or before sunset). The agent pattern-matched on the literal meaning and ignored "magic," a word that explicitly signals aesthetic intent beyond the literal.

**Why it matters:** The modifier "magic" converts a concrete reference into an aesthetic claim. "Golden hour" is concrete. "Golden hour magic" is the feeling associated with golden hour light, which belongs to Category 3 (emotional abstraction). The difference determines whether the agent asks a clarifying question or proceeds directly.

**Linguistic root cause:** Failure to process compositional semantics. The meaning of the phrase is not the sum of its parts. "Magic" shifts the semantic category of the entire phrase from concrete to interpretive.

---

### Failure 3: Confirmation Skip

**What happened:** Step 4 was skipped. The agent determined the input was "sufficiently clear" despite two unresolved interpretive elements and one null tool return.

**Why it happened:** The confirmation trigger rules did not explicitly include "null tool return" as a mandatory confirmation trigger. The agent's internal confidence assessment overrode the protocol.

**Why it matters:** This is the most consequential failure. Even if the decomposition had been partially correct, confirmation would have caught the error before an expensive generation was run. The skip converted a recoverable ambiguity into a failed output.

---

## Root Cause Summary

| # | Failure | Root Cause | Location in System Prompt |
|---|---------|------------|---------------------------|
| 1 | Reference hallucination | No null-handling rule for `fetch_style_library()` | Layer 5, Tool definitions |
| 2 | Misclassification of "golden hour magic" | Compositional semantics not handled in parser | Layer 3, Step 1 (Parse) |
| 3 | Confirmation skipped | Null tool return not listed as mandatory confirmation trigger | Layer 3, Step 4 (Confirm) |

---

## Fixes Identified (Applied to System Prompt)

### Fix 1: Enforce null-handling in fetch_style_library()
Added explicit rule to Layer 5: *"On failure (reference not found): do not hallucinate properties. Surface to user immediately."*

### Fix 2: Add compositional semantics note to Parse step
Added to Layer 3, Step 1: *"When a concrete term is modified by an evaluative or aesthetic adjective (magic, perfect, real, true), reclassify the full phrase as interpretive."*

### Fix 3: Add null tool return as mandatory confirmation trigger
Added to Layer 3, Step 4: *"Confirmation is ALWAYS required when any tool call in Step 3 returned null or an error."*

---

## General Failure Patterns

The following patterns are extracted from this example and generalized. They are encoded in `failure-playbook.json` for automated remediation. The final two entries (unresolved_contradiction, unresolved_reference) are anticipated patterns not yet derived from a worked example. They are included because the linguistic mechanisms that produce them are well understood and the remediation logic is clear.

| Failure Type | Symptom | Trigger for Detection | Remediation |
|---|---|---|---|
| `reference_hallucination` | Agent generates properties for an unknown reference | `fetch_style_library()` returns null - agent proceeds | Surface to user, do not generate |
| `confirmation_skip` | Generation runs without user confirmation on ambiguous input | No `request_clarification()` call before `generate_video_manifest()` | Block manifest generation - force clarification |
| `misclassification_compositional` | Phrase interpreted literally despite evaluative modifier shifting its meaning | Output lacks emotional alignment with input | Reclassify phrase - re-run Step 2 |
| `parameter_bleed` | Prior session style properties appear in new brief output | Properties not traceable to current brief appear in directive | Reset session context - reload only current brief |
| `scalar_without_baseline` | Scalar adjective interpreted as absolute rather than relative | No prior generation or baseline in session context | Ask user for comparison anchor before decomposing |
| `unresolved_contradiction` | Output satisfies neither side of a contradictory pair | Two descriptors pulling in opposite directions on same dimension | Reframe as dual constraint - confirm with user |
| `unresolved_reference` | Agent misresolves or ignores an indexical expression | Output does not match what "he," "it," "that style," or "like before" referred to | Surface assumed antecedent - confirm before proceeding |

---

## Design Note

These failure patterns were identified through trace analysis: reading execution logs and tracing causality backward from a wrong output to the specific reasoning step that produced it. This is the core diagnostic workflow for this role. The goal is not only to fix the immediate output but to identify which rule was missing or incorrectly applied, and to update the system prompt so the same class of failure cannot recur.

