https://github.com/user-attachments/assets/500bfb8a-6849-44e4-8b5a-48f45b174e9d

Polyagent decides which model does each piece of work in a coding agent session. Instead of
explaining it in a prompt, you write a profile: a few small tables that say which model and effort
handles each kind of task at each difficulty. The main agent hands matching work to the subagent
you chose, instead of doing everything on one model in one growing context.

What you get:

- Routing by task type and difficulty. A quick test run and a risky refactor do not have to go to
  the same model.
- Profiles instead of prompts. Plain TSV files, per user, repository or workflow, that you can
  review and share. The same tables work across supported hosts, and another host is a few more
  rows.
- An optional directive. Tell the main agent what to keep for itself instead of delegating, such as
  "keep quick tasks, and tasks that depend on this conversation, at root".
- Subagent reuse. A follow-up task goes back to the idle subagent that already has the context
  instead of starting a new one. You can turn this off.
- Fallbacks. A band can list several models in order of preference, skipping models that are
  unavailable or out of quota when the host reports it, and the main agent is always the last
  resort.
- Cross-vendor callouts. If you turn them on, a session can hand work to another host's models
  through a CLI or runner you already have installed.
- No silent decisions. For each delegation the agent prints what it picked and why:

  ```text
  software.default → Implement native routing
  → risk: 7 complexity: 9 ambiguity: 4
  → implement: change • route: construction
  → band: 9 • gpt-6.2-astra: low • skills: none
  ```

Polyagent is a plain skill. It runs wherever your host runs, from the terminal or the desktop app.

<p align="center">
  <img src="images/delegation_flow.png" alt="Polyagent Multi-Model Orchestration" />
</p>

## Usage

Routing applies on its own as you work. You can also invoke the skill directly using
[your host's skill syntax](#installation), for example in Codex:

```text
$polyagent:polyagent --profile software.default review the configuration parsing
```

`--profile` picks a profile for this chat without changing your saved default. Leave it out to use
the default, or pass `--profile off` to turn routing off and get the host's normal behaviour back.
The request after it is optional.

The profile is loaded once and reused for the rest of the chat. It is reloaded when you invoke the
skill again or the work moves to another repository, so that is how you pick up an edited profile.

Asking for a subagent outright bypasses only the profile's `directive`. Task matching and route
bands (including `-` routes and bands that keep work with the main agent) still apply.

## Installation

Supported hosts: **Codex** (`codex`), **Claude Code** (`claude`), and **Antigravity**
(`antigravity`).

The easy way is to point your agent at this repository and ask it to install Polyagent. To do it
by hand:

**Codex** (invoke with `$polyagent:polyagent`):

```sh
codex plugin marketplace add ohmgh/polyagent --ref marketplace
codex plugin add polyagent@polyagent
```

**Claude Code** (invoke with `/polyagent:polyagent`):

```sh
claude plugin marketplace add ohmgh/polyagent#marketplace
claude plugin install polyagent@polyagent
```

**Antigravity** (invoke with `/polyagent`; requires `agy`, or copy `plugins/polyagent` into
`~/.gemini/config/plugins/polyagent`):

```sh
git clone --branch marketplace --depth 1 https://github.com/ohmgh/polyagent.git /tmp/polyagent
agy plugin install /tmp/polyagent/plugins/polyagent
```

Start a new session afterwards so the skill is picked up.

## Configuration

The easy way is to ask your agent to create or customize a profile based on your past sessions or
desired workflow, rather than writing the tables by hand. Everything is configured in `.tsv` files,
with one tab between columns.

Two profiles are bundled. `software.default` is the default and routes coding work: reviews,
design, debugging, implementation and test runs. `general.default` is for other knowledge work,
such as research, assessing a document or plan, and long-form writing. Both include model and
effort choices for every supported host.

Out of the box they are cautious. Easy work stays with the main agent, and so does anything that
depends on the conversation so far. Investigation and test runs are handed off earliest, because
they gain most from a separate context. Each band names one model per host, and the main agent is
always the last resort, so a model missing from your plan never stops the work: the main agent does
it instead.

To edit one by hand, copy a bundled profile from the plugin's `skills/polyagent/profiles` directory
to `~/.polyagent/profiles/CUSTOM_NAME` and edit the copy. A profile for one repository goes in
`<repo>/.polyagent/profiles`. When names collide the repository's profile wins, then yours, then
the bundled one.

Bundled profiles are replaced when Polyagent updates, so changes go in a profile of your own.

The default profile is set in `~/.polyagent/config.tsv`, or in `<repo>/.polyagent/config.tsv` for
one repository. The repository file wins when it exists, and a malformed one is reported as an
error.

| key | value |
|---|---|
| default_profile | The profile loaded when `--profile` is omitted, or `off` to disable routing. |

```tsv
key	value
default_profile	team.custom
```

A profile is a directory of three tables. The examples below show a few rows each, not complete
files.

### Profile options

`profile.tsv` holds the settings for the profile as a whole, listing all three keys in order.

| key | value |
|---|---|
| directive | A sentence telling the main agent which work to keep for itself, or `-` for none. Ignored when you ask for delegation explicitly. |
| callouts | Other host names whose models this session may hand work to (through a CLI or runner you already have installed), comma-separated without spaces, or `-` for none. |
| reuse_agents | `on` (the bundled setting) lets a follow-up task go back to an idle subagent that already has the context. `off` starts a new subagent each time. |

```tsv
key	value
directive	keep quick tasks, and tasks that depend on this conversation, at root
callouts	-
reuse_agents	on
```

With `reuse_agents` on, a subagent is reused only when the new task continues what it was just
doing and would be routed to the same model and effort anyway. Work that needs a fresh pair of
eyes, such as an independent review, still gets a new subagent.

### Task map

`tasks.tsv` lists the kinds of task you want routed.

| Column | Accepts |
|---|---|
| action | A verb for the activity. |
| deliverable | The kind of output expected. |
| route | The routing group in `routes.tsv` to use, or `-` to keep this kind of task with the main agent. |
| description | A short statement of scope. |
| skills | Skills the task must load, in order, comma-separated without spaces, or `-` for none. |

`action`, `deliverable`, `route` and `skills` names use lowercase letters and digits, with single
hyphens between words, as in `root-cause`.

```tsv
action	deliverable	route	description	skills
review	assessment	judgment	Assess code, design or plan for defects and risks.	-
design	plan	judgment	Propose an implementation or test plan.	-
diagnose	root-cause	investigation	Find the root cause of software behavior.	-
implement	tests	construction	Change automated test definitions.	-
execute	test-results	procedure	Run an existing test suite.	-
```

The main agent matches each piece of work against these rows. If exactly one row fits, its route
applies. If none fits, or more than one does, the main agent does the work itself, so keep the
rows distinct.

### Model routes

`routes.tsv` says which model and effort handles each routing group at each difficulty, host by
host.

| Column | Accepts |
|---|---|
| host | A supported host name (see [Installation](#installation)). |
| route | A routing group named in `tasks.tsv`. |
| difficulty | The upper bound of a difficulty band, from `1` to `10`. Each host's group must end at `10`. |
| model | A model of that host, as its subagent interface names it (without the effort suffix where a host combines them), `other-host/model` for an inline callout (single `/`; requires `other-host` in `callouts`), or `-` for the main agent. |
| effort | The model's reasoning effort, or `-` with a `-` model. |

The main agent grades each task from 1 to 10 for risk, complexity and ambiguity, and the highest
of the three is the difficulty. It takes the first band at or above that difficulty for its own
host.

```tsv
host	route	difficulty	model	effort
codex	construction	4	-	-
codex	construction	6	gpt-6.2-sol	low
codex	construction	8	gpt-6.2-sol	medium
codex	construction	9	gpt-6.2-astra	low
codex	construction	10	gpt-6.2-astra	medium
claude	construction	4	-	-
claude	construction	6	sonnet	medium
claude	construction	8	sonnet	high
claude	construction	9	opus	high
claude	construction	10	opus	xhigh
```

Several rows with the same host, group and difficulty are one band, tried from top to bottom, and
the first model the session can use wins. A `-` row means the main agent and ends the band. Group
the rows by host so each host's table reads on its own. Out of the box each host uses only its own
rows, so one file serves every host:

| Difficulty | In Codex | In Claude Code |
|---|---|---|
| 1 to 4 | The main agent | The main agent |
| 5 to 6 | `gpt-6.2-sol:low` | `sonnet:medium` |
| 7 to 8 | `gpt-6.2-sol:medium` | `sonnet:high` |
| 9 | `gpt-6.2-astra:low` | `opus:high` |
| 10 | `gpt-6.2-astra:medium` | `opus:xhigh` |

Every delegated band ends with the main agent as the last candidate.

Name another host in `callouts`, as in `callouts	claude` in a Codex profile, and that host's
native rows for that difficulty (not already listed) follow your own. The work then leaves your
host and runs on the other vendor's model:

| Difficulty | In Codex with `callouts	claude` | In Claude Code with `callouts	codex` |
|---|---|---|
| 1 to 4 | The main agent | The main agent |
| 5 to 6 | `gpt-6.2-sol:low`, then Claude's `sonnet:medium` | `sonnet:medium`, then Codex's `gpt-6.2-sol:low` |
| 7 to 8 | `gpt-6.2-sol:medium`, then Claude's `sonnet:high` | `sonnet:high`, then Codex's `gpt-6.2-sol:medium` |
| 9 | `gpt-6.2-astra:low`, then Claude's `opus:high` | `opus:high`, then Codex's `gpt-6.2-astra:low` |
| 10 | `gpt-6.2-astra:medium`, then Claude's `opus:xhigh` | `opus:xhigh`, then Codex's `gpt-6.2-astra:medium` |

A `-` row ends the band, so bands that end with `-`—including bands the main agent keeps for
itself—are not extended by callouts. The bundled profiles name no callouts, so they stay within
one host until you opt in. Naming a host only permits the callout. Polyagent does not install or
sign in to the other tool, so you need a working CLI or runner for it from your session.

To try another host before your own, write `other-host/model` inside your host's band:

```tsv
host	route	difficulty	model	effort
antigravity	construction	9	codex/gpt-6.2-astra	low
antigravity	construction	9	claude-opus-5-5	high
antigravity	construction	9	gemini-4-neon	high
```

With `callouts	codex`, an Antigravity root session tries Codex's `gpt-6.2-astra:low` first (not
filtered by Antigravity's advertised models), then native `claude-opus-5-5:high`, then
`gemini-4-neon:high`. Without `codex` in `callouts`—or in a delegate session—the prefixed row is
skipped and native rows still apply. The target host does not need its own rows in `routes.tsv`;
if it does, its native rows not already listed follow unless your band ends with `-`.

Once a subagent has been started, Polyagent never reroutes or launches a fresh replacement on its
own if it fails. On a transient mid-run error, it resumes the same idle child in place with short
escalating backoff (up to 3 consecutive attempts, resetting after progress) and notes each retry;
for any other failure, or after 3 consecutive failures, the main agent reports the diagnostic and
you decide what to do next.

## Building

To build Polyagent yourself or contribute, see [BUILD](BUILD.md).
