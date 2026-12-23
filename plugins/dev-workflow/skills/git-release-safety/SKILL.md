---
name: git-release-safety
description: Use before any git branch, commit, push, pull request, merge, deploy or worktree cleanup - especially in a checkout shared by several Claude sessions or agents - to keep AI attribution out of commits, work in worktrees with feature/ branches that never track main, push with explicit refspecs, open one PR per change against main, push only the verified commit, clean up merged worktrees without losing untracked secrets, and follow a release flow where only a human promotes to production.
---

# Safe commits, pushes and releases

## Commits

- Never add `Co-Authored-By:` or any other AI attribution trailer, and no session URLs, to commit messages.
  This also applies to every subagent: tell each subagent that commits to leave the trailer out.
- Commit only the files you changed. Other sessions may have uncommitted work in the same folder.
- Never stash, reset or switch branches in a shared checkout.
- Branch from the development branch (for example `develop` or `main`), not from the production branch.

## Branches and worktrees

- Name branches `feature/<topic>` (not `feat/`; commit types like `feat:` are a separate convention).
- Never `git switch` in a checkout that other sessions use. Run `git worktree list` and `git status --short` first;
  uncommitted changes that are not yours mean another session is active. Work in a worktree:

  ```bash
  git fetch origin
  git worktree add --no-track -b feature/<topic> ../<repo>-wt-<topic> origin/main
  ```

- `--no-track` matters. With `push.default = upstream`, a branch created from `origin/main` tracks it, and
  `git push origin feature/x` then moves `main`. Always push with an explicit destination:

  ```bash
  git branch -vv                                   # stop if the branch shows [origin/main]
  git push origin feature/<topic>:refs/heads/feature/<topic>
  ```

  After a push, read the `local -> remote` line of the output before doing anything else.

## Pull requests

- One change, one branch from `origin/main`, one PR into `main`. Never stack PRs on another feature branch;
  if a change depends on another PR, still target `main` and write "merge #N first" in the body.
- Before pushing to a PR branch, check `gh pr view <n> --json state`. Never add commits to a PR that is merged or
  that the human has already seen: cut a new branch from `origin/main`, cherry-pick, open a new PR.
- Open, close or merge PRs only when the human asks.

## Clean up after the work is merged

Remove worktrees and branches once their work is merged (and the plan they belong to is finished), but never lose
files git does not track: worktrees often hold `.env` files, keys, local configs or test data that exist nowhere else.

1. Check the work is merged: `git branch --merged origin/main` lists the branch, or its PR state is `MERGED`.
2. In the worktree, list what git does not track:

   ```bash
   git -C <worktree> status --porcelain --ignored --untracked-files=all
   ```

   Anything listed (`??` untracked, `!!` ignored) besides build output and caches (`node_modules`, `.venv`,
   `__pycache__`, `dist`) must be checked. Secrets and local settings (`.env*`, `*.pem`, `*.key`, credentials,
   local config) are moved to the main checkout or a safe place, or the human is asked. Never print their content.
3. Remove without force: `git worktree remove <worktree>`. If git refuses because of untracked or modified files,
   stop and look; do not add `--force`.
4. Delete the local branch with `git branch -d feature/<topic>` (not `-D`; `-d` refuses unmerged work).
5. Delete the remote branch only if it is yours and merged: `git push origin --delete feature/<topic>`.
6. `git worktree prune` and report what was removed and what was kept.

## Push the verified commit, not the branch head

Several sessions can commit to the same branch in one checkout. Between your check and your push,
another session's commits can land, and `git push origin develop` would publish them without their say.

1. Run the checks on your commit and record its sha: `sha=$(git rev-parse HEAD)`.
2. Push exactly that sha: `git push origin "$sha":develop`.
3. Deploy exactly that sha (for example `scripts/deploy-dev.sh "$sha"`), not "whatever develop is now".
4. Report the pushed range (`old..new`).

Never force-push a shared branch.

## Release flow

```mermaid
flowchart LR
  A[local work] -->|checks pass, push verified sha| B[develop]
  B -->|CI deploys| C[dev server]
  C -->|a human checks dev| D{human approves}
  D -->|human merges| E[production branch]
  E -->|CI deploys| F[production]
```

- Ask before every push. This is the default of the kit setting `autopush` (off; see `kit-settings`). Only when it is on:
  after an implementation is finished, reviewed and verified, push the verified sha to `develop` without asking. Ask before any other outward action: opening or closing PRs,
  creating repositories, posting.
- After each finished stage, make sure dev is deployed and tell the human what to check there.
  If CI deploys `develop` automatically, watch that run instead of deploying by hand.
- Never merge into or push to the production branch yourself. That waits for the human's own go-ahead
  after their check on dev.
- Never put passwords or secrets in the repository, in commit messages or in logs.
