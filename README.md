# Agent Behavior Portfolio: Creative Brief Interpreter

An agent that turns vague creative briefs into precise, structured directives for a video-generation model, instead of guessing at them.

The problem: language is how you tell a video model what to make, but briefs are underspecified. Terms like "cinematic," "Tarkovsky-like," or "longing you can't name" carry real aesthetic intent a model can't resolve alone. This agent recognizes that language, decomposes it, confirms its reading with the user, then generates. It's a behavioral architecture is a system prompt, taxonomy, runtime data, and an eval. This is not a set of prompt tips.

## Repository structure

```
agent-behavior-portfolio/
├── README.md                          <- this file
└── creative-brief-interpreter/
    ├── .gitignore
    ├── aesthetic-language-taxonomy.md <- the six categories of vague language (start here)
    ├── system-prompt.md               <- the agent's instructions + 5-step reasoning protocol
    ├── agent-context.json             <- style reference library; fetch_style_library()
    ├── failure-playbook.json          <- recovery rules; fetch_failure_playbook(type)
    ├── trace-analysis.md              <- one failure traced to root cause -> playbook rules
    ├── sample-dialogues.md            <- the agent in action: success, failure + recovery, complex brief
    ├── test-cases.json                <- 14 cases: binary tool checks + 0–4 quality rubric
    ├── eval_harness.py                <- scores the cases; writes the report
    ├── eval_results.json              <- generated
    └── eval_report.html               <- generated; open in a browser
```

## How it guides the agent

Four pieces work together to produce the behavior:
- **Reasoning protocol** (file: `system-prompt.md`) - Runs every brief through five steps: parse → classify → decompose → confirm → direct. This is what actually changes how the agent responds.
- **Taxonomy** (file: `aesthetic-language-taxonomy.md`) - Defines what to *recognize*: six categories of vague language, why each breaks  generation, and how to handle it.
- **Runtime data** (files: `agent-context.json`, `failure-playbook.json`) - Loaded on demand: `agent-context.json` maps references to concrete properties (pacing, color, camera, sound); `failure-playbook.json` returns step-by-step recovery when an output is flagged wrong..
- **Eval** (files: `eval_harness.py`,`test-cases.json`) - Checks the behavior across 14 cases.

New playbook entries are authored by a human designer after analyzing a failure trace, not auto-generated.

## Runtime flow

```
User sends a brief
        |
        v
STEP 1 - PARSE       split the input into concrete vs. interpretive elements
        |
        v
STEP 2 - CLASSIFY    tag each interpretive element with a taxonomy category (1–6)
        |
        v
STEP 3 - DECOMPOSE   Category 1 references -> fetch_style_library()  -> agent-context.json
                     all other categories  -> handling strategy from the taxonomy
        |
        v
STEP 4 - CONFIRM     request_clarification() -> user
                     required for Categories 1 / 3 / 5, a first brief, or a null tool return
        |
        v   (user confirms or corrects)
STEP 5 - DIRECT      generate_video_manifest() -> video generation model

--- if an output is flagged wrong ------------------------------
   fetch_failure_playbook(type) -> failure-playbook.json
   known type   -> follow remediation, retry from the right step
   unknown type -> log trace, escalate to a human designer
```

## Running the eval

```bash
cd creative-brief-interpreter
python eval_harness.py
```

Python 3.8+, no dependencies. Writes a plain-text report to stdout, `eval_results.json`, and `eval_report.html`. Pre-run outputs are committed — open `eval_report.html` to see results without running anything.

## Status

One complete agent: the Creative Brief Interpreter. A Revision Agent, handling iterative feedback and vague directional language ("make it darker," "less fast," "more like the second version"), is in progress.
