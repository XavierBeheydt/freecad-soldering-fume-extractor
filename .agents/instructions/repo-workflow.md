# Repository workflow

Read this before any git operation.

## Branches

Work happens directly on `main` by default. No pull requests, no branch
protections, no CI. Never force push `main`.

## Worktrees

Only for parallel work (two versions or experiments at the same time):
create a branch `<type>/<short-description>` from `main` (`<type>` is a
Conventional Commits type, e.g. `feat/arm-v2`), checked out in a worktree
under `.worktrees/`, ignored by git, named after its branch. Once the user
validates it, merge it into `main`; then, with the user's agreement, remove
the worktree and its branch:

```sh
git worktree add -b feat/arm-v2 .worktrees/feat/arm-v2 main
git merge feat/arm-v2            # from the main checkout
git worktree remove .worktrees/feat/arm-v2
git branch -d feat/arm-v2
```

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
