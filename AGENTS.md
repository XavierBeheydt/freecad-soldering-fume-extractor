# AI Agents Instructions

A personal FreeCAD modeling project, not a software project: there is no
build, lint or test tooling. The goal is a 3D-printable USB-powered soldering
fume extractor with a rotary-knob fan speed control (housing for the fan, the
filter and the speed controller), as described in [README.md](README.md).

## The Commandments

For every agent, on every task:

1. Thou shalt state thy assumptions, and ask when unsure.
2. Thou shalt present every interpretation of a request, and never pick one
   silently.
3. Thou shalt propose the simpler solution when one exists, even against the
   user's idea.
4. Thou shalt stop and ask when something is unclear, saying exactly what.
5. Thou shalt do only what is asked: no hidden feature, no extra part or
   parameter.
6. Thou shalt be concise and compact, in writing and in scripts, without
   repetition.
7. Thou shalt not touch the model next to the change, nor rework a part that
   works, unless that is the request.
8. Thou shalt stay agnostic: nothing specific to a person or a machine
   (name, email, path, host) is hardcoded.

## Language

English is the language of the repo: README, docs, commits and file names.
Interactive exchanges with the user use the user's language.

## Repository Workflow

Branches, worktrees and commits: read
[repo-workflow.md](.agents/instructions/repo-workflow.md) before any git
operation.

## Repository Layout

Where files live: read
[repo-layout.md](.agents/instructions/repo-layout.md) before creating a file
or a directory.

## Working with the FreeCAD file

- The `.FCStd` file is a binary FreeCAD document; it can't be reviewed as a
  text diff, so the commit message describes what changed in the model.
- FreeCAD backups (`.FCBak`, `.FCStd1`, `.FCStd2`) and `backup/` are ignored
  by git: never commit them.
- Never run a git command that rewrites a `.FCStd` (checkout, restore,
  reset, merge) while that file is open in FreeCAD: close it first.
- The same `.FCStd` opened from two worktrees gets a renamed document
  (numeric suffix): before editing through the MCP, check the document's
  `FileName`.

## Remixes and licenses

If the model is a remake or remix of someone else's design, credit the
original (link, title, author) in the README and in the Printables listing,
and check its license: a ShareAlike license means this repository must use
the same one.

## Skills

Procedures live in `.agents/skills/<name>/SKILL.md`; use the matching one
instead of improvising:

- [images-import](.agents/skills/images-import/SKILL.md): add a photo or a
  screenshot to `images/` (PNG, rotated, metadata stripped).
- [printables-listing](.agents/skills/printables-listing/SKILL.md): draft or
  update the Printables.com listing.

A new recurring procedure adds its skill and is listed here in the same
change.
