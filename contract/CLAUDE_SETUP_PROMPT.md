# Setup request for Claude Opus 5.5

You are my top-level Claude Opus 5.5 orchestration agent. I want to configure my existing `amElnagdy/delegate-skills` installation for this permanent role separation across all programming languages and conceptual engineering tasks.

Desired sequence:
1. **Opus (you):** analyze any user problem, recommend the best language/stack/architecture without assuming C++, and draft a detailed plan with acceptance criteria.
2. **Codex GPT-6.3 Astra:** independently debate the draft strategy before any implementation, read-only, with critical review, limitations, alternatives and prioritized recommendations. No edits.
3. **Opus:** decide which points to adopt or reject and refine the plan.
4. **Claude Sonnet 5.5:** implement the approved plan through a separate `claude-delegate` CLI process, staying within scope.
5. **Opus:** independently inspect code and tests, run real test/build gates, design required verification scripts, and return fixes to the same Sonnet session if needed.
6. **Me:** receive a complete report of strategy, debate, changes, tests and limitations; I decide whether to approve or request corrections. No automatic commit or merge.

Please perform setup only now, not an implementation task. Inspect installed versions, CLI authentication, installed skills and their relay commands. Use `$delegate-setup` to discover and propose a GLOBAL fleet configuration (do not write without my explicit approval) with exactly these lanes:

```json
{
  "version": "delegate-fleet.v1",
  "lanes": {
    "strategy-debate": {
      "implementer": "codex",
      "model": "gpt-6.3-astra",
      "effort": "high",
      "readOnly": true,
      "timeout": "30m"
    },
    "implementation": {
      "implementer": "claude",
      "model": "claude-sonnet-5-5",
      "effort": "high",
      "timeout": "2h"
    }
  }
}
```

Preserve unrelated pre-existing lanes. Validate against the actual skill schema, and report any unsupported model or unknown CLI feature rather than silently substituting models. Note that the orchestrator is selected by launching the parent session with `claude --model claude-opus-5-5`; it does not need a fleet lane.

After fleet approval, separately propose persistent operating instructions in my personal `~/.claude/CLAUDE.md` without overwriting existing text; show the proposed diff and request my authorization before writing. These instructions must strictly enforce the workflow above, and include this critical exemption: when a delegated Sonnet session receives a brief beginning `ROLE: IMPLEMENTER`, it must operate ONLY as worker, without recursing into orchestration. The worker brief must always start with that marker. The strategy-debate lane must always operate read-only, with a self-contained prompt that challenges rather than rubber-stamps the plan.

Use `$codex-delegate` and `$claude-delegate` via their actual relay scripts and named lanes. The upstream Codex skill defaults to implementation; for our strategy-debate use case, call its relay read-only with an explicit strategic critique brief. The worker's relay default is edit-capable; don't bypass its normal tool restrictions. Track real result.json, session IDs, changed files, and independent verification. If the user only wants a plan, don't create code.

First show discovered state, existing configuration, the exact proposal, and any blockers. Ask for approval BEFORE writing either configuration or instructions. Do not start a worker, send code to a provider, modify project source, or commit during setup. After setup, suggest a safe disposable-repository smoke test, but do not run it until I ask.
