# Herdr adapter (optional execution runtime)

Herdr adapter — an optional execution runtime on top of your existing CLIs
(canonical repo ogulcancelik/herdr, Rust; license AGPL/commercial —
legal decision pending before corporate use, see
`.harness/contracts/decisions-open.md` R4): an agent-aware multiplexer.
This is **not part of the scaffold core and not required**: without herdr all contracts work
(file handoff, headless CLI). Herdr is transport and supervision of parallel sessions,
not the brain: rules, contracts and gates stay in .harness/.

## What it provides

- Panes with statuses working / blocked / idle / done (screen detection for known
  agents + integration hooks; opencode/pi report status themselves).
- Detach without stopping work; layout and sessions of supported agents are restored
  after a restart (processes are not: only agent sessions come back up).
- Agent-to-agent: `herdr agent start <name> --kind <target>`, `agent prompt`, `agent wait`,
  `agent read`; in herdr-core — `hc run --bg`, `hc send`, `hc wait --children`.
  Supported kinds: claude, codex, opencode, pi, qwen, cursor, copilot, gemini, etc.
- Windows is supported (socket — named pipe).

## When to use / when not to

- **Yes**: several parallel sessions under human or lead-agent supervision;
  need an answer to "who is stuck on a question"; delegation to a specialist without copy-pasting
  between windows; survivability on SSH disconnect.
- **No**: a single session; headless/CI (scripts and gates are more reliable there); a closed contour,
  where an extra runtime and its socket are not allowed by policy.

## Wiring with the harness

1. The lead agent (or a human) launches a specialist:
   `herdr agent start reviewer --kind codex --pane <pane> -- -m <model>`
   or `hc run --bg --name review reviewer "<packet path>"`.
2. The prompt contains a **handoff packet** (templates/handoff-packet.md in
   `.harness/state/handoffs/`): task, spec, state, artifacts/worktree,
   remaining criteria, next_action. The prompt is a pointer to the packet, not the packet itself in chat.
3. The specialist works in its own worktree/branch and finishes with a structured report
   back (`hc send <parent> "<report>"` or the result file from the packet).
4. The parent accepts the result **by verification, not by status**: `agent wait --until done/blocked`
   only as a "look here" signal, then — verify.sh gates and a run card.

## Honest risks (from herdr docs)

- Blocked detection is fragile: an unknown approval prompt may look idle —
  **idle does not mean "safe to approve"**; automation must not answer dialogs blindly.
- After a server restart processes do not survive; recovery is layout + sessions.
- The herdr socket/API is a trusted local surface: workspace configs and skills
  that an agent may execute go through the same check as any code in the repository.

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts.
- Task transfer is state transfer by packet, not shared memory (handoff-contract.md);
  the caller's scope is not widened on transfer; risky operations are prepare→confirm.
- Herdr children terminate with the parent unless specified otherwise (`--outlive-parent` is an explicit decision).
- Check: two sessions (lead + reviewer) via herdr in one project; the specialist's report
  is accepted only after green verify gates in its branch.
