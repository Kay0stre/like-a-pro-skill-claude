# likeapro

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**A Claude skill that looks at how professionals work, keeps the simplest solution, then proves that it works.**

[Version française](README.fr.md)

```
/likeapro I want to start a small podcast, alone, with a budget of 100 €
```

## How it works

```mermaid
flowchart LR
    A[Understand] --> B[Look at the pros] --> C[Choose the simplest] --> D[Carry out] --> E[Prove] --> F[Report] --> G[Keep notes]
    G -. next time .-> A
    E -- it does not work --> D
    D -- 3 failures --> C
```

| Step | Result |
|---|---|
| **Understand** | The necessary questions, asked all at once, then the real goal and an observable proof of success |
| **Look at the pros** | Examples from the same field and situation when possible, then a table: steps, exact tools, reasons, sources |
| **Choose the simplest** | A single choice, and what was left out |
| **Carry out** | One step at a time, with your approval before anything hard to undo |
| **Prove** | A test in real conditions |
| **Report** | The plan followed, the technical terms explained and how to do it again yourself |
| **Keep notes** | A `PROJECT-NOTES.md` in the folder, read again before improving or fixing |

It works for code, but also for a video, an ad, prospecting or a document. The instructions are in
English; the report comes in your language.

## Install

Download the repository (**Code → Download ZIP**, or `git clone`), then open a terminal in its folder.

### Claude Code

```bash
bash install.sh
```

Open a new session and type `/likeapro`. A version already there is backed up, not erased. To
remove it: `bash install.sh --uninstall`.

<details>
<summary>Or as a plugin</summary>

```bash
claude plugin marketplace add ./
claude plugin install likeapro@likeapro
```

The command is then `/likeapro:likeapro`. Pick one of the two methods, not both.

</details>

### claude.ai

```bash
python3 scripts/build.py
```

Then add `dist/likeapro.skill` to your skills.

## Structure

```
skills/likeapro/SKILL.md     the skill: the instructions Claude follows
install.sh                   install and uninstall
scripts/build.py             checks the skill and builds the package
scripts/eval_triggers.py     tests when it starts, with real sessions
evals/triggers.json          the requests used by that test
tests/                       automatic tests
.claude-plugin/              Claude Code plugin format
.github/workflows/           tests and package on GitHub
```

## Development

Python 3.9 or later, no dependencies.

```bash
python3 scripts/build.py --check          # checks the skill
python3 -m unittest discover -s tests     # runs the tests
python3 scripts/eval_triggers.py          # tests when it starts (uses your Claude quota)
```

To change its behaviour, edit `skills/likeapro/SKILL.md`. Keep the "when to use it" at the start of
the description: with many skills installed, Claude only sees the first words.

## Limits

- It does real web searches: it is slower and uses more than a direct answer.
- It reduces mistakes, it does not remove them.

## Credits

Partly inspired by [makenomistakes](https://github.com/npmiaman/makenomistakes) by Aman Pandit (MIT
license): effort matched to risk, proof in real conditions, stop after three failures.

## License

[MIT](LICENSE)
