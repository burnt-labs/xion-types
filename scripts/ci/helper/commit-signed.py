#!/usr/bin/env python3
"""Commit the staged index to a remote branch as GitHub-signed commits.

main requires signed commits, and a `git commit` made by a workflow is
unsigned. Commits made with the GraphQL createCommitOnBranch mutation are
signed by GitHub and show as Verified, so the staged change is replayed
through it instead of `git push`.

Run from a checkout with the change staged (`git add -A`) on top of --base.
Needs GH_TOKEN for `gh` (a PAT: PRs opened with github.token don't trigger
the checks that auto-merge waits on).

The commits are built and verified on a temporary branch off --base, then the
target branch is created or replaced (reruns for the same release replace the
earlier attempt, as the old force push did) with one force-with-lease push of
the final tip. A failed run leaves the target branch untouched, which matters
when it already backs a PR with auto-merge enabled. Large changes are split
into several commits, each under --max-bytes of file content, because the API
caps request size; they squash into one on merge.

createCommitOnBranch cannot set the executable bit or write symlinks, so the
script refuses any such change, and finally compares the pushed tree with the
staged one so a silent mismatch fails the run instead of reaching a PR.

Prints the tip commit oid on success.
"""

import argparse
import base64
import json
import subprocess
import sys
import uuid

MUTATION = (
    "mutation($input: CreateCommitOnBranchInput!) "
    "{ createCommitOnBranch(input: $input) { commit { oid } } }"
)


def run(cmd, stdin=None, check=True):
    proc = subprocess.run(cmd, input=stdin, capture_output=True, check=False)
    if check and proc.returncode != 0:
        sys.exit(
            f"{' '.join(cmd[:4])} failed ({proc.returncode}): "
            f"{proc.stderr.decode(errors='replace').strip()}"
        )
    return proc


def staged_changes(base):
    """Return (additions, deletions): additions are (path, blob sha)."""
    out = run(["git", "diff", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev", base]).stdout
    fields = out.split(b"\0")
    additions, deletions = [], []
    i = 0
    while i + 1 < len(fields) and fields[i]:
        meta = fields[i].decode().lstrip(":").split()
        path = fields[i + 1].decode()
        _old_mode, new_mode, _old_sha, new_sha, status = meta[:5]
        i += 2
        if status == "D":
            deletions.append(path)
        elif new_mode == "100644":
            additions.append((path, new_sha))
        else:
            sys.exit(
                f"{path}: mode {new_mode} cannot be committed through "
                "createCommitOnBranch (only regular non-executable files)"
            )
    return additions, deletions


def chunk(additions, max_bytes):
    """Group additions so each group's content stays under max_bytes."""
    groups, current, size = [], [], 0
    for path, sha in additions:
        data = run(["git", "cat-file", "blob", sha]).stdout
        if current and size + len(data) > max_bytes:
            groups.append(current)
            current, size = [], 0
        current.append({"path": path, "contents": base64.b64encode(data).decode()})
        size += len(data)
    if current or not groups:
        groups.append(current)
    return groups


def create_branch(repo, branch, base):
    run(["gh", "api", "-X", "POST", f"repos/{repo}/git/refs",
         "-f", f"ref=refs/heads/{branch}", "-f", f"sha={base}"])


def create_commit(repo, branch, head, headline, body, adds, dels):
    message = {"headline": headline}
    if body:
        message["body"] = body
    payload = {
        "query": MUTATION,
        "variables": {"input": {
            "branch": {"repositoryNameWithOwner": repo, "branchName": branch},
            "expectedHeadOid": head,
            "message": message,
            "fileChanges": {"additions": adds, "deletions": [{"path": p} for p in dels]},
        }},
    }
    out = run(["gh", "api", "graphql", "--input", "-"], stdin=json.dumps(payload).encode()).stdout
    result = json.loads(out)
    oid = ((result.get("data") or {}).get("createCommitOnBranch") or {}).get("commit", {}).get("oid")
    if not oid:
        sys.exit(f"createCommitOnBranch returned no commit: {out.decode()[:500]}")
    return oid


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--branch", required=True)
    ap.add_argument("--base", required=True, help="commit the staged change is on top of")
    ap.add_argument("--headline", required=True)
    ap.add_argument("--body", default="")
    ap.add_argument("--max-bytes", type=int, default=8 * 1024 * 1024)
    args = ap.parse_args()

    args.base = run(["git", "rev-parse", "--verify", f"{args.base}^{{commit}}"]).stdout.decode().strip()
    additions, deletions = staged_changes(args.base)
    if not additions and not deletions:
        sys.exit("nothing staged against --base")
    groups = chunk(additions, args.max_bytes)

    # The release branch may already back an open PR with auto-merge, so it is
    # not touched until the whole history exists and has been verified: build on
    # a throwaway branch, then move the release branch to the final tip in one
    # push that fails if someone else moved it since we looked.
    ref = f"refs/heads/{args.branch}"
    remote = run(["git", "ls-remote", "--refs", "origin", ref]).stdout.decode().splitlines()
    old_head = next((line.split()[0] for line in remote if line.split()[1] == ref), "")

    temporary = f"signed-commits-{uuid.uuid4().hex}"
    create_branch(args.repo, temporary, args.base)
    try:
        head, oids = args.base, []
        for n, adds in enumerate(groups, 1):
            headline = args.headline if len(groups) == 1 else f"{args.headline} ({n}/{len(groups)})"
            head = create_commit(args.repo, temporary, head, headline, args.body,
                                 adds, deletions if n == 1 else [])
            oids.append(head)
            print(f"commit {n}/{len(groups)}: {head} ({len(adds)} files)", file=sys.stderr)

        for oid in oids:
            verified = run(["gh", "api", f"repos/{args.repo}/commits/{oid}",
                            "--jq", ".commit.verification.verified"]).stdout.decode().strip()
            if verified != "true":
                sys.exit(f"commit {oid} is not verified")

        run(["git", "fetch", "--no-tags", "origin", f"refs/heads/{temporary}"])
        pushed = run(["git", "rev-parse", "FETCH_HEAD^{tree}"]).stdout.decode().strip()
        staged = run(["git", "write-tree"]).stdout.decode().strip()
        if pushed != staged:
            sys.exit(f"pushed tree {pushed} differs from staged tree {staged}")

        # An empty expected value means the branch must not exist yet.
        run(["git", "push", f"--force-with-lease={ref}:{old_head}", "origin", f"{head}:{ref}"])
    finally:
        cleanup = run(["gh", "api", "-X", "DELETE", f"repos/{args.repo}/git/refs/heads/{temporary}"],
                      check=False)
        if cleanup.returncode != 0:
            print(f"warning: could not delete temporary branch {temporary}", file=sys.stderr)
    print(head)


if __name__ == "__main__":
    main()
