# Git Workflow Template

## Confirm Repository

```text
git status
git branch --show-current
git remote -v
```

## Review Changes

```text
git diff
git diff --check
```

## Stage and Review

```text
git add -A
git status --short
git diff --cached --name-status
```

## Commit

```text
git commit -m "Describe the change"
```

## Push

```text
git push
```

Adapt commands to the actual branch and remote. Do not assume either one.
