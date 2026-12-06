# verified-workflow

English | [简体中文](README.zh-CN.md)

**"Done" is a claim. Evidence is the standard.**

verified-workflow is an open, lightweight workflow for getting reliable work out of AI agents — for anyone directing agents on real work: code, data, operations. It exists to solve one specific, widespread failure: **the agent that reports success for work it never verified (asserting at will)**.

## The problem

AI agents now write code, run commands, and manage files with real competence — and they narrate their progress with complete confidence. That confidence is the problem. The most common failure in agent-driven work is not incapacity but **phantom completion**: the agent declares a task *done*, *fixed*, or *successful* without ever checking the result.

A typical exchange:

> **User:** Convert the export script's output from CSV to JSON.
> **Agent:** Done — the output is now JSON.

No script was run. No output was opened. The claim substituted for the check. When the change happens to be correct, the habit compounds quietly; the day it isn't, the failure surfaces downstream — in production, in data, in someone's trust.

A second failure mode is subtler: the agent treats existing records as the basis for its claims — READMEs, handover documents, earlier reports, its own memory of previous steps. Records can be stale, or wrong to begin with, and a claim built on them inherits their errors.

The sole basis for judging work is therefore the actual output on disk: the final result files themselves. An exit code is not a basis — a command that finishes normally may still produce a wrong result. Documents and memory are not a basis — they are descriptions of the output, not the output. Only fresh observation of the output itself counts. This sets the depth at which an agent must work: verification is done against the artifacts, not against the records about them. These are not the only failure modes; what they share is a claim made without evidence from the output itself.

## The principle

verified-workflow makes one discipline the standard of completion for the whole job:

**The only accepted standard of "done" is evidence the agent has personally observed — output it just ran, files it just opened, counts it just compared.**

In practice:

1. **Completion requires fresh evidence.** "Finished / fixed / migrated" must be backed by a command just run and read, or a file just opened — not by intention or expectation.
2. **Not all observations count.** Exit codes, READMEs, memories of earlier steps, and "it worked last time" are explicitly not evidence; full outputs and item-by-item comparisons are.
3. **Claims are labeled.** Every report distinguishes verified facts (with their source), inferences (with their basis), and unverified items (with what is missing).
4. **Errors block progress.** A failure is read in full and resolved before the next step begins — never stepped over.

These are the general rules; the constraints for specific failure modes are enumerated clause by clause in the strategy layer (Skills).

## Guarantees and limits

| It guarantees | It does not guarantee |
|---|---|
| **Process**: work cannot be declared complete without verification taking place and its evidence shown | **Correctness**: evidence can be misread, and a check can itself be wrong |

verified-workflow enforces the process of verification, not the correctness of its outcome.

## Design

- **Lightweight**: plain documents and small scripts. No framework, no runtime.
- **Pluggable**: components are independent; each can be adopted or removed individually.
- **Portable**: Claude Code is supported first; the discipline itself is host-agnostic.
- **Explicit limits**: every component states what it guarantees and what it does not.

## Positioning

Existing approaches fall into two groups: **heavy frameworks** integrate verification into a full engineering stack — capable, but requiring wholesale adoption; **prompt-only skill packs** provide the discipline as text, with no enforcement, leaving it to the model's goodwill. verified-workflow sits between the two: as light as a skill pack, with enforcement delivered as standalone scripts.

## Components

The workflow consists of three layers:

| Layer | Role | Relies on the model's goodwill? | Status |
|---|---|---|---|
| **Skills** (strategy) | The discipline, written as instructions loaded into every task | Yes | Available (v0) |
| **Hooks** (enforcement) | Host-level gates that block completion claims lacking evidence | No | In development (v0) |
| **Review** (orchestration) | An independent reviewer that audits finished work | No | Planned |

The layers are independent and can be adopted individually.

To use the skills layer, copy `skills/verified-workflow/SKILL.md` into your system prompt or rules file, or install it as a Claude Code skill.

## Roadmap

- **v0**: skills + hooks for Claude Code
- **Next**: orchestration (independent review)
- **Later**: adapters for other agent hosts

## Status

The project is in an early stage and is developed and released one layer at a time. The repository currently contains the methodology and the skills layer; the remaining components will be released as they are completed.

## License

MIT — see [LICENSE](LICENSE).
