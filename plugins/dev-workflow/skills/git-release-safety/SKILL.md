---
name: git-release-safety
description: Use before any git commit, push, merge or deploy - especially in a checkout shared by several Claude sessions or agents - to keep AI attribution out of commits, push only the commit that was verified, and follow a develop-to-dev-to-production release flow where only a human promotes to production.
---

# Safe commits, pushes and releases

## Commits

- Never add `Co-Authored-By:` or any other AI attribution trailer, and no session URLs, to commit messages.
  This also applies to every subagent: tell each subagent that commits to leave the trailer out.
- Commit only the files you changed. Other sessions may have uncommitted work in the same folder.
- Never stash, reset or switch branches in a shared checkout.
- Branch from the development branch (for example `develop`), not from the production branch.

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

- After an implementation is finished and reviewed, push `develop` without asking each time
  (if the project owner has said so). Ask before any other outward action: opening or closing PRs,
  creating repositories, posting.
- After each finished stage, make sure dev is deployed and tell the human what to check there.
  If CI deploys `develop` automatically, watch that run instead of deploying by hand.
- Never merge into or push to the production branch yourself. That waits for the human's own go-ahead
  after their check on dev.
- Never put passwords or secrets in the repository, in commit messages or in logs.
