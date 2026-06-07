# Aesthetic Language Taxonomy
### A Classification of Vague Creative Language and Its Implications for Agent Behavior

---

## Overview

Creative briefs submitted to AI video generation agents routinely contain language that is semantically underspecified, not because users are careless, but because aesthetic intent is often felt before it is verbalized. This taxonomy classifies the principal categories of vague creative language, identifies the failure modes each category produces in generative agents, and proposes handling strategies grounded in linguistic theory.

This framework draws on Gricean pragmatics (what is *implicated* vs. what is *said*), scalar semantics (the behavior of gradable adjectives), and reference theory (how agents should resolve indirect or culturally-anchored expressions).

### Scope

This taxonomy applies to any language that describes **intended meaning requiring visual translation**, regardless of its source. This includes formal creative briefs, script directions, verbal instructions, mood board captions, or character descriptions. What matters is not the format but the nature of the language: if it conveys emotional, aesthetic, or referential intent that must be decomposed into cinematographic parameters, this taxonomy applies.

**Concrete vs. interpretive language:** Some inputs are relatively concrete ("the sun is low on the horizon," "she walks slowly"), they specify observable conditions and require straightforward cinematographic mapping rather than interpretation. This taxonomy is designed for the interpretive layer: language that is emotionally or aesthetically meaningful but visually underspecified. In practice, a single input often contains both types, and the agent should apply this framework selectively to the interpretive components.

**Example:** "He is insistent but afraid" is a character description that belongs to Category 5 (Contradictory Descriptors), it describes two opposing emotional states that must be simultaneously visualized. A director reading this from a script faces the same decomposition challenge as one reading it from a brief. The source is irrelevant; the interpretive problem is the same.

---

## Category 1: Filmic and Artistic References

**Definition:** The user invokes the name of a director, film, movement, or artist as shorthand for a complex bundle of aesthetic properties.

**Examples:**
- "Very Tarkovsky"
- "Like a Kubrick film"
- "Nouvelle Vague feel"
- "Reminds me of early Wong Kar-wai"

**Why agents fail:** References are not definitions. "Tarkovsky" implies slow pacing, long takes, water motifs, existential weight, muted color palettes, but none of this is explicit. An agent that lacks grounding for the reference either ignores it (producing generic output) or over-indexes on one property (slowing the video down without addressing tone or palette).

**Handling strategy:**
- Maintain a structured reference library mapping filmmaker/movement names to decomposed aesthetic properties (pacing, color temperature, camera movement, narrative tone, sound design)
- When a reference is recognized, decompose it and surface the decomposition to the user for confirmation: *"By 'Tarkovsky,' I'm interpreting: slow pacing, contemplative mood, cool/desaturated palette, minimal dialogue. Does that match your intent?"*
- When a reference is unrecognized, ask rather than hallucinate

---

## Category 2: Scalar Aesthetic Adjectives

**Definition:** Gradable adjectives that describe aesthetic qualities on an implicit scale, with no absolute reference point.

**Examples:**
- "More cinematic"
- "Less flat"
- "Warmer"
- "Grittier"
- "More intimate"

**Why agents fail:** Scalar adjectives are relational, they require a baseline. "More cinematic than what?" An agent that receives "make it more cinematic" without context has no anchor point for the comparison. It may apply arbitrary changes or default to stereotypical "cinematic" markers (letterbox crop, color grade) that miss the user's actual intent.

**Handling strategy:**
- Treat scalar adjectives as revision signals, not absolute instructions
- Always interpret relative to the prior generation or the established brief
- When no baseline exists, ask: *"More cinematic compared to the current version, or as a general quality target?"*
- Decompose the adjective into concrete parameters where possible: *"By 'warmer,' do you mean color temperature, emotional tone, or both?"*

---

## Category 3: Emotional Abstractions

**Definition:** Language that describes the intended emotional experience of the viewer rather than any visual or auditory property.

**Examples:**
- "Feels lonely but hopeful"
- "Should feel like a memory"
- "Unsettling but beautiful"
- "The kind of sadness that isn't heavy"

**Why agents fail:** Emotional abstractions have no direct visual equivalent. Mapping "lonely but hopeful" to generation parameters requires inferential steps the agent must make explicit, and those inferences are culturally and contextually variable. An agent that proceeds without surfacing its interpretation will frequently misalign with user intent, with no clear diagnostic signal until the output is seen.

**Handling strategy:**
- Treat emotional abstractions as high-uncertainty inputs requiring decomposition
- Propose a visual/auditory interpretation and confirm before generating: *"For 'lonely but hopeful,' I'm thinking wide open spaces, warm late-afternoon light, sparse sound design with a single melodic motif. Does this match the feeling you're after?"*
- Flag internal contradictions (e.g., "unsettling but beautiful") as productive tensions to resolve with the user, not errors to suppress

---

## Category 4: Temporal and Cultural References

**Definition:** References to a time period, subculture, or geography used to invoke a bundle of aesthetic associations.

**Examples:**
- "Very 90s"
- "Feels European"
- "Like an 80s music video"
- "Very Tokyo"
- "Old Hollywood"

**Why agents fail:** Temporal and cultural references are highly ambiguous in scope. "Very 90s" could mean grunge aesthetics, VHS grain, early CGI, rave culture, or suburban American sitcom lighting - depending on context. Agents that apply the most statistically common interpretation will frequently miss niche or personal associations the user intends.

**Handling strategy:**
- Decompose temporal/cultural references into candidate sub-registers and surface them: *"'Very 90s' could mean several things: VHS texture and handheld cameras, grunge/alternative aesthetics, early digital graphics, or something else. Which direction fits?"*
- When context is available (e.g., the brand, the brief's other language), use it to narrow the interpretation before asking
- Never silently apply a default interpretation for culturally loaded references

---

## Category 5: Contradictory or Paradoxical Descriptors

**Definition:** Two or more descriptors that appear to be in tension or mutual contradiction.

**Examples:**
- "Minimalist but rich"
- "Fast-paced but calm"
- "Dark but optimistic"
- "Simple but layered"

**Why agents fail:** Naive agents treat contradictions as errors or silently resolve them by prioritizing one term over the other. Both responses are wrong. Paradoxical descriptors are often the most precise thing a user can say, they signal a specific aesthetic balance that neither term alone captures. Ignoring the tension produces output that feels generic.

**Handling strategy:**
- Recognize contradictory pairs as intentional creative constraints, not input errors
- Interpret them as describing two dimensions simultaneously (e.g., "minimalist but rich" = minimal visual elements, but high textural/material quality)
- Surface the interpretation: *"'Minimalist but rich' suggests restraint in composition but depth in texture and color. Is that the right balance?"*
- If genuinely unresolvable, ask which dimension is primary

**Important: "but" does not always signal a contradiction.** Before classifying as Category 5, verify that the two terms genuinely oppose each other on the same aesthetic dimension. "But" in natural language often functions as an additive qualifier ("I like it, but make it more intimate") rather than a true contrast. In "early Malick, but more intimate," intimacy and Malick's aesthetic are not opposing on the same dimension, they can coexist. The "but" here means "with one adjustment," not "despite the first part." Only classify as Category 5 when the two sides of "but" are semantically incompatible on the same dimension.

---

## Category 6: Degree Modifiers Without Anchor

**Definition:** Intensifiers or hedges applied to an aesthetic descriptor where no baseline or scale has been established.

**Examples:**
- "Slightly surreal"
- "Very dramatic"
- "A bit nostalgic"
- "Extremely clean"

**Why agents fail:** Degree modifiers are meaningless without a scale. "Slightly surreal" relative to a hyper-realist baseline is very different from "slightly surreal" relative to a Dalí painting. Agents that treat degree modifiers as absolute instructions apply inconsistent and unpredictable amounts of the underlying quality.

**Handling strategy:**
- When no baseline is established, treat degree modifiers as style-direction signals rather than magnitude instructions
- Anchor the scale to the current brief or generation: *"Slightly surreal compared to the naturalistic style you've described, so just a hint of the uncanny?"*
- For high-stakes modifiers (e.g., "extremely"), confirm interpretation before generating

---

## Summary Table

| Category | Example | Core Failure | Handling Principle |
|---|---|---|---|
| Filmic/Artistic References | "Very Tarkovsky" | Ungrounded reference | Decompose → confirm |
| Scalar Adjectives | "More cinematic" | No baseline | Anchor to prior state |
| Emotional Abstractions | "Feels lonely but hopeful" | No visual mapping | Propose interpretation → confirm |
| Temporal/Cultural References | "Very 90s" | Ambiguous sub-register | Surface candidates → narrow |
| Contradictory Descriptors | "Minimalist but rich" | False conflict resolution | Reframe as dual constraint |
| Degree Modifiers | "Slightly surreal" | No scale anchor | Anchor to established baseline |

---

## Linguistic Foundations

The failure modes described above are not accidental, they are predictable from the properties of natural language:

- **Gricean implicature:** Users communicate more than they literally say. "Make it feel like a memory" implicates a specific aesthetic register the agent must infer.
- **Scalar semantics:** Gradable adjectives (warm, cinematic, gritty) have no absolute reference point, they require contextual anchoring.
- **Underdetermination:** Natural language systematically underdetermines semantic content. The agent's role is not to resolve ambiguity silently but to surface it productively.

An agent designed with these properties in mind will ask better questions, produce fewer misaligned outputs, and build user trust through transparency about its own interpretive process.

