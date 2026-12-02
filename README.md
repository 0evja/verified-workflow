# verified-workflow · 可验证的工作流

**"Done" is a claim. Evidence is the standard.**

verified-workflow is an open, lightweight workflow for getting reliable work out of AI agents — for anyone directing agents on real work: code, data, operations. It exists to solve one specific, widespread failure: **the agent that reports success for work it never verified**.

## The problem

AI agents now write code, run commands, and manage files with real competence — and they narrate their progress with complete confidence. That confidence is the problem. The most common failure in agent-driven work is not incapacity but **phantom completion**: the agent declares a task *done*, *fixed*, or *successful* without ever checking the result.

A typical exchange:

> **User:** Convert the export script's output from CSV to JSON.
> **Agent:** Done — the output is now JSON.

No script was run. No output was opened. The claim substituted for the check. When the change happens to be correct, the habit compounds quietly; the day it isn't, the failure surfaces downstream — in production, in data, in someone's trust.

Exit codes, documentation, and the agent's own recollection of "what it did" do not catch this. Only fresh, personally observed evidence does.

## The principle

verified-workflow makes one discipline the standard of completion for the whole job:

**The only accepted standard of "done" is evidence the agent has personally observed — output it just ran, files it just opened, counts it just compared.**

In practice:

1. **Completion requires fresh evidence.** "Finished / fixed / migrated" must be backed by a command just run and read, or a file just opened — not by intention or expectation.
2. **Not all observations count.** Exit codes, READMEs, memories of earlier steps, and "it worked last time" are explicitly not evidence; full outputs and item-by-item comparisons are.
3. **Claims are labeled.** Every report distinguishes verified facts (with their source), inferences (with their basis), and unverified items (with what is missing).
4. **Errors block progress.** A failure is read in full and resolved before the next step begins — never stepped over.

## What it guarantees — and what it does not

| It guarantees | It does not guarantee |
|---|---|
| **Process**: work cannot be declared complete without verification taking place and its evidence shown | **Correctness**: evidence can be misread, and a check can itself be wrong |

verified-workflow makes honesty structural; it does not make the agent omniscient. This boundary is stated up front, because a verification tool that oversells itself commits the very failure it exists to prevent.

## Design

- **Lightweight.** The discipline lives in plain documents and small scripts. No framework to adopt, no runtime to host.
- **Pluggable.** Every component stands alone. Take the parts that help; remove them without a trace.
- **Host-first, host-portable.** Claude Code is the first supported host; the discipline itself is written to be carried to others.
- **Honest scope.** Every component documents what it guarantees and what it leaves untouched.

## Where it sits

Existing approaches cluster at two extremes: **heavy frameworks** that bundle verification into a full engineering stack — powerful, but you adopt the whole stack — and **prompt-only skill packs** that state the discipline and rely entirely on the model's willingness to follow it. verified-workflow occupies the gap between them: as light as a prompt pack, with real enforcement — gates that do not depend on the model's goodwill — delivered as standalone scripts rather than a framework.

## How it fits together

The workflow is built in three layers, added one at a time:

| Layer | Role | Depends on the model's goodwill? | Status |
|---|---|---|---|
| **Skills** (strategy) | The discipline above, written as instructions the agent carries into every task | Yes — it works by consent | In development (v0) |
| **Hooks** (enforcement) | Host-level gates that block a completion claim lacking evidence | No — enforced by the host | In development (v0) |
| **Review** (orchestration) | An independent reviewer that audits finished work | No — separate context | Planned |

The layers are independent: each is useful on its own, and the whole is stronger than the sum.

## Roadmap

- **v0** — skills + hooks for Claude Code
- **Next** — independent review (orchestration)
- **Later** — adapters for additional agent hosts

## Status

This project is early and built in the open, one layer at a time — deliberately, so each addition can be understood before it is adopted. The repository currently contains the methodology; components arrive as they are completed and verified.

## License

MIT — see [LICENSE](LICENSE).
