# Polyagent routing

- Before performing substantive work, explicit delegation, parallel agent work, or invoking
  subagents—including inside active skills or workflows (such as `/harden`)—load `polyagent`
  (polyagent plugin) and follow its active profile for routing and delegation rather than falling
  back directly to `invoke_subagent`.
- If the selected profile is `off` (via `--profile off` or `config.tsv`), end Polyagent routing
  and revert to environment-default delegation behavior.
