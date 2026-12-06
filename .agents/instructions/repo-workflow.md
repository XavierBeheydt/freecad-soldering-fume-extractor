# Repository workflow

Read this before any git operation.

## Branches

Work happens directly on `main`. No pull requests, no branch protections,
no CI. Never force push `main`.

## Commits

- Follow Conventional Commits:
  <https://www.conventionalcommits.org/en/v1.0.0/>. Format:
  `type(scope): description`. The scope is the area touched (`cad`,
  `exports`, `images`, `readme`, `agents`…).
- Keep commits small and atomic: one coherent change, no unrelated work
  mixed in.
- Commit a step only after the user has reviewed it.
- An agent may co-sign its commits with its own name and the model used,
  e.g. `Co-Authored-By: <agent> <model> <<email>>` as a commit trailer. If
  the user opposes it, don't.
