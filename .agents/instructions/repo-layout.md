# Repository layout

Where things live. Read this before creating a file or a directory; if
nothing fits, ask instead of adding a top-level directory.

| Path                    | Content                                                                 |
| ----------------------- | ----------------------------------------------------------------------- |
| `cad/`                  | The FreeCAD source file (`.FCStd`)                                      |
| `exports/`              | 3MF exports for slicing and printing: the full assembly, and one file per part when there are several |
| `images/`               | Renders, slicer screenshots and print photos (PNG)                      |
| `.agents/instructions/` | Agent instructions                                                      |
| `.agents/skills/`       | Skills, one directory per skill                                         |
| `.claude/skills`        | Link to `.agents/skills`, so Claude Code finds the same skills          |
| `.worktrees/`           | Git worktrees, ignored by git (see `repo-workflow.md`)                  |

Root files: `.editorconfig`, `.gitattributes`, `.gitignore`, `AGENTS.md`,
`README.md`. `PRINTABLES.md`, the draft of the Printables listing, is a
temporary file ignored by git (see the
[printables-listing](../skills/printables-listing/SKILL.md) skill).

## Rules

- File names are kebab-case and descriptive (`print-desk-filled.png`, not
  `IMG_1234.png`).
- Exports are named after the project, then the part:
  `exports/<project>.3mf`, `exports/<project>-<part>.3mf`.
- A new binary file type (mesh, CAD or image format) is declared `binary`
  in `.gitattributes` in the same change.
- A new directory or a new kind of file updates this page in the same
  change.
