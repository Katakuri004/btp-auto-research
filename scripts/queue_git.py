"""Publish one queue transaction from an isolated local clone."""

from pathlib import Path
from tempfile import TemporaryDirectory

from research import git, require


def checked(root, *args):
    result = git(root, *args)
    require(result.returncode == 0, result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def sync(root, branch):
    """Only fast-forward a clean queue checkout. Never rewrite a research branch."""
    require(checked(root, "branch", "--show-current") == branch,
            f"use a separate clean checkout on {branch} for online queue writes")
    require(not checked(root, "status", "--porcelain"), "local changes present, use a clean queue checkout")
    checked(root, "fetch", "--no-tags", "origin", f"refs/heads/{branch}")
    target = checked(root, "rev-parse", "FETCH_HEAD")
    require(git(root, "merge-base", "--is-ancestor", "HEAD", target).returncode == 0,
            "unpublished or divergent commits, preserve them and use a clean queue checkout")
    checked(root, "merge", "--ff-only", target)
    return target


class PushRejected(ValueError):
    """Only a competing fast-forward is retryable."""


def publish(root, branch, message, *, offline=False, registrations=()):
    # Only the winning queue transaction publishes a dashboard, including after a retry.
    from research_progress import refresh
    paths = ["queue", *registrations, *refresh(root)]
    checked(root, "add", "--", *paths)
    if git(root, "diff", "--cached", "--quiet").returncode == 0:
        return
    checked(root, "commit", "-m", message, "--", *paths)
    if not offline:
        result = git(root, "push", "--porcelain", "origin", f"HEAD:refs/heads/{branch}")
        if result.returncode:
            # An ambiguous transport failure might already have published the lock.
            # Never take a second lock unless Git explicitly rejected this one.
            if any(line.startswith("!\t") and "[rejected]" in line for line in result.stdout.splitlines()):
                raise PushRejected("concurrent queue update, retry from the new tip")
            raise ValueError("push unconfirmed, check origin and queue list before retrying")


def online(root, args, operation):
    """Race in a disposable local clone. A rejected push never touches the caller's branch."""
    branch = args.branch
    require(checked(root, "remote", "get-url", "origin") ==
            checked(root, "remote", "get-url", "--push", "origin"),
            "queue fetch and push must use the same remote")
    remote = checked(root, "remote", "get-url", "origin")
    if ':' not in remote and (root / remote).is_dir():
        remote = str((root / remote).resolve())
    retries = getattr(args, "retries", 1)
    for _ in range(retries):
        base = sync(root, branch)
        with TemporaryDirectory(prefix="btp-queue-") as tmp:
            worker = Path(tmp).resolve()
            checked(root, "clone", "--quiet", "--shared", "--", str(root), str(worker))
            require(checked(worker, "rev-parse", "HEAD") == base, "checkout changed during queue update")
            checked(worker, "remote", "set-url", "origin", remote)
            for key in ("user.name", "user.email"):
                value = git(root, "config", "--get", key)
                if value.returncode == 0:
                    checked(worker, "config", key, value.stdout.strip())
            try:
                messages = operation(worker, args)
            except PushRejected:
                continue
        try:
            sync(root, branch)
        except ValueError:
            messages.append("Local refresh failed. Inspect the remote queue before taking another action.")
        return messages
    raise ValueError("queue push rejected, refresh and retry")
