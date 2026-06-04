"""Git commit & push helper.

Usage:
    python git_push.py                          # commit + push to existing remote
    python git_push.py --new-repo <repo-name>   # create GitHub repo + push
"""
import subprocess
import sys
import os

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BACKEND_DIR)


def run(cmd, cwd=PROJECT_DIR):
    """Run a git command and print output."""
    print(f"  $ {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr)
    if result.returncode != 0:
        print(f"  FAILED (exit {result.returncode})")
        return False
    return True


def main():
    os.chdir(PROJECT_DIR)

    # Step 1: Check status
    print("=== Step 1: Git status ===")
    run(["git", "status", "--short"])

    # Step 2: Stage all files
    print("\n=== Step 2: Staging files ===")
    run(["git", "add", "."])

    # Step 3: Commit
    print("\n=== Step 3: Committing ===")
    commit_msg = "feat: GitHub Health Check - repo analysis pipeline with scoring and AI review\n\n"
    commit_msg += "Backend: FastAPI + SQLAlchemy 2.0 + PostgreSQL + DeepSeek AI\n"
    commit_msg += "Frontend: React 18 + TypeScript + Tailwind CSS 4 + Vite 6\n"
    commit_msg += "Features: repo fetching, code analysis, security scan, scoring, AI review, HTML report download"

    if not run(["git", "commit", "-m", commit_msg]):
        # Maybe nothing to commit
        print("  (commit may have nothing to stage)")

    # Step 4: Check remotes
    print("\n=== Step 4: Remotes ===")
    run(["git", "remote", "-v"])

    # Step 5: Push
    if len(sys.argv) >= 3 and sys.argv[1] == "--new-repo":
        repo_name = sys.argv[2]
        print(f"\n=== Step 5: Creating GitHub repo '{repo_name}' ===")
        if run(["gh", "repo", "create", repo_name, "--public", "--source=.", "--push"]):
            print(f"\n Done: https://github.com/<user>/{repo_name}")
    else:
        print("\n=== Step 5: Pushing ===")
        run(["git", "push", "-u", "origin", "HEAD"])

    print("\n=== Done ===")


if __name__ == "__main__":
    main()
