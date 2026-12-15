# How the tscircuit briefs were delivered

The launcher sent a single user message. For example, with the local root replaced by `/benchmark`:

> Read /benchmark/briefs/astra-tsc-1.md and complete it fully.

[Full brief](astra-tsc-1.md) · [Scripts comparison](astra-script-1.md) · [MCP comparison](astra-mcp-1.md) · [Run metadata](../scoring/run-meta.json)

These are the relevant lines of the historical `run8.sh` launcher. It retained the dispatch cases from earlier waves; its final loop ran the second Fable wave, not all eight trials. `$n` was the run ID and `$R` the local experiment root. The three-hour brief had a separate 11,400-second process timeout. The `mcp-none.json` selection was for the Claude CLI tscircuit jobs.

**For inspection only.** The original launcher disabled permission checks and gave the agents filesystem access beyond their work directory. Isolation was an instruction, not a technical guarantee. Do not copy these settings into a new run. Use separate disposable environments with just the shared input, brief and allowed software.

```text
CX=(codex exec --dangerously-bypass-approvals-and-sandbox --skip-git-repo-check)
  n=$1; w=$R/runs/$n; mkdir -p $w; cd $w
  msg="Read $R/briefs/$n.md and complete it fully."
  cfg=$R/mcp-none.json; [[ $n == *-mcp-* ]] && cfg=$R/mcp-kicad.json
  case $n in
    astra-tsc-*) timeout 11400 "${CX[@]}" -m gpt-6.3-astra -c model_reasoning_effort=max -C $w --add-dir $R "$msg" ;;
    codex-tsc-*) timeout 11400 "${CX[@]}" -m gpt-6-astra -c model_reasoning_effort=high -C $w --add-dir $R "$msg" ;;
    claudemax-*) timeout 11400 claude -p "$msg" --effort max --dangerously-skip-permissions --add-dir $R --strict-mcp-config --mcp-config $cfg ;;
    fable-*) timeout 11400 claude -p "$msg" --model claude-fable-5-2 --effort max --dangerously-skip-permissions --add-dir $R --strict-mcp-config --mcp-config $cfg ;;
  esac > $L/$n.log 2>&1
  esac
```

The archived run briefs are the files left at the end of the contest, with the local root substituted. The original GPT-6 script and MCP entries and `claude-script-1` predated the instruction against background waits. None of the eight tscircuit entries are in that list. See the [protocol notes](../scoring/RESULTS.md#protocol-and-exclusions). The archive does not contain private CLI sessions or provider system prompts.
