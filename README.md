# Agent Behavior Portfolio: Creative Brief Interpreter

**Naomi Granofsky** | Agent Behavior Design | [granoma@gmail.com](mailto:granoma@gmail.com)

---

## What This Is

This portfolio demonstrates agent behavior design for AI video generation. It addresses a problem central to any platform that generates visual content from natural language: the gap between what a user means and what a generation model interprets.

The central argument is this. Language is the interface to video generation. But natural language is systematically underspecified for this domain. Words like "cinematic," "Tarkovsky-like," or "that feeling of longing you cannot name" carry precise aesthetic intent that no generation model can resolve without help. General-purpose language models handle everyday ambiguity well enough. What they fail at is the domain-specific layer: vague aesthetic language, filmic references, emotional abstractions, and contradictions that are not errors but creative constraints.

Throughout this portfolio, "brief" refers to any text input that carries creative intent: a user prompt, a script excerpt, a verbal description, a mood board caption. The source does not matter, the interpretive challenge does.

This is not a prompt engineering portfolio. It is a behavioral architecture: a system prompt with layered reasoning logic, a structured reference library, a diagnostic trace with extracted failure rules, and a Python evaluation harness with two distinct metric types. The taxonomy of vague creative language at its center draws on formal linguistics (scalar semantics, compositional semantics, Gricean pragmatics) and applied film knowledge. New entries to the failure playbook are authored by a human designer after trace analysis, not auto-generated.

---

## Background

Film school (2006-2009). BA in Linguistics and Philosophy of Language (2010-2012). Four years of professional data analysis, currently freelance. Python, SQL, VS Code, Cursor. My interest in agent behavior comes specifically from language processing, and the question of how a system determines meaning from underspecified input, and how that determination can be designed rather than left to chance. The intersection of humanistic training and technical rigor is not incidental to this work. It is the work.

---

## Repository Structure

```
agent-behavior-portfolio/
├── README.md                         <- this file
└── creative-brief-interpreter/
    ├── aesthetic-language-taxonomy.md <- the problem, classified
    ├── system-prompt.md               <- the agent's operating instructions
    ├── agent-context.json             <- style reference library (runtime data)
    ├── failure-playbook.json          <- remediation rules (runtime data)
    ├── trace-analysis.md              <- one failure, diagnosed and generalized
    ├── sample-dialogues.md            <- the agent in action: success, failure, recovery
    ├── test-cases.json                <- 14 structured test cases
    └── eval_harness.py                <- runnable Python evaluation script
```

Pre-run outputs are included. Open `creative-brief-interpreter/eval_report.html` directly in a browser to see the evaluation results without running anything.

---

## How the Files Relate

**`aesthetic-language-taxonomy.md`** is the foundation. It classifies six categories of vague creative language that cause generation failures, explains why each fails, and defines handling strategies. It draws on formal linguistics and film knowledge. Read this first.

**`system-prompt.md`** is the agent's operating instructions. It defines the agent's role, its reasoning protocol (five steps from parse to generate), its output format, its tool-calling rules, and its context window management policy. It references the taxonomy and the two runtime data files. This is the artifact that makes the agent behave correctly.

**`agent-context.json`** is the style reference library. It maps filmmaker names, movements, and cultural references to decomposed aesthetic properties: pacing, camera movement, color, sound, motifs, tone. The agent calls `fetch_style_library()` to retrieve entries at runtime. It is illustrative, not exhaustive. In production, entries would be maintained by a dedicated knowledge team.

**`failure-playbook.json`** is the machine-readable remediation rulebook. When the agent detects a flagged output, it calls `fetch_failure_playbook(failure_type)` and receives step-by-step recovery instructions. New entries are authored by a human agent behavior designer after trace analysis of a novel failure.

**`trace-analysis.md`** shows the diagnostic process. One real-world class of failure is traced from user input through execution log to root cause. The general patterns extracted from that case are encoded into `failure-playbook.json`. Read this to understand where the playbook entries come from.

**`sample-dialogues.md`** shows the agent in action across three scenarios: a clean successful interpretation, a failure and full recovery using the playbook, and a complex multi-category brief handled without overwhelming the user. The failure-recovery dialogue shows `fetch_failure_playbook()` being called mid-session.

**`test-cases.json`** defines 14 structured test cases covering all six taxonomy categories, all documented failure types, and edge cases. Each case defines expected tool calls (binary checks) and response quality criteria (scalar rubric, 0-4). The final case is a synthesis test combining elements from five earlier cases.

**`eval_harness.py`** reads `test-cases.json`, scores mock agent responses, and produces two outputs: a plain-text report to stdout and `eval_report.html` (open in any browser). It uses two distinct metric types with an explicit rationale for each.

---

## Runtime Flow

This is what happens when a user sends a brief to the deployed agent. The files in this portfolio correspond to the design-time artifacts that make each step work.

```
User sends a brief
        |
        v
system-prompt.md loads
(agent identity, reasoning protocol, tool definitions, context window policy)
        |
        v
STEP 1 - PARSE
Separate concrete elements from interpretive elements
        |
        v
STEP 2 - CLASSIFY
Identify taxonomy category for each interpretive element
(references aesthetic-language-taxonomy.md categories)
        |
        v
STEP 3 - DECOMPOSE
For filmic references:   fetch_style_library()  --> agent-context.json
For all other language:  apply handling strategy from taxonomy
        |
        v
STEP 4 - CONFIRM
request_clarification() sent to user
(always required for Category 1, 3, 5, or any null tool return)
        |
        v
User confirms or corrects
        |
        v
STEP 5 - DIRECT
generate_video_manifest() --> downstream video generation model

--- if output is flagged as wrong ---

fetch_failure_playbook(failure_type) --> failure-playbook.json
Agent follows remediation steps, retries from appropriate step
Unknown failure type: log trace, escalate to human designer
```

---

## How to Run the Evaluation

```bash
cd creative-brief-interpreter
python eval_harness.py
```

Requires Python 3.8+. No external dependencies. Outputs:
- Plain-text report to stdout
- `eval_results.json` (machine-readable)
- `eval_report.html` (open in any browser)

---

## What This Portfolio Currently Covers

This portfolio contains one complete agent: the Creative Brief Interpreter. A Revision Agent addressing iterative user feedback, aesthetic refinement across multiple turns, and the specific challenges of vague directional language ("make it darker," "less fast," "more like the second version") is in progress.

