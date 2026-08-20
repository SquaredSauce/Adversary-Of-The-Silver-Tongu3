#!/usr/bin/env python3
"""
Setup script for initializing and pushing an adversarial LLM test suite to GitHub.

Usage:
    python setup.py --user SQUAREDSAUCE --repo adversarial-llm-test-suite

Or via command line:
    ./setup.sh SQUAREDSAUCE adversarial-llm-test-suite
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd: str, check: bool = True) -> None:
    """Run a shell command and print output."""
    print(f"  $ {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        for line in result.stdout.strip().split("\n"):
            if line:
                print(f"    {line}")
    if result.stderr and result.returncode != 0:
        print(f"    [stderr] {result.stderr}", file=sys.stderr)
    if check and result.returncode != 0:
        raise RuntimeError(f"Command failed with exit code {result.returncode}: {cmd}")


def setup_git_repo() -> None:
    """Initialize a fresh git repository."""
    print("\n[1/5] Initializing Git repository...")
    run_command("git init --quiet")
    run_command("git config user.name 'SquaredSauce'")
    run_command("git config user.email 'squaredsauce@outlook.com'")


def add_all_files() -> None:
    """Stage all files in the repository."""
    print("\n[2/5] Staging all files...")
    run_command(["git", "add", "."])


def commit_files(message: str) -> None:
    """Commit staged files."""
    print(f"\n[3/5] Committing: {message}")
    run_command(
        ["git", "commit", "-m", f'"{message}"'],
        check=True,
    )


def create_remote_repo(
    user: str, repo_name: str, https_token: str = ""
) -> None:
    """Create a remote repository on GitHub."""
    print(f"\n[4/5] Creating remote repo: @{user}/{repo_name}")

    # Use HTTPS with token (safer than SSH for one-off pushes)
    if https_token:
        url = f'https://{https_token}@github.com/{user}/{repo_name}.git'
        run_command(["git", "remote", "add", "origin", url])
    else:
        url = f'https://github.com/{user}/{repo_name}.git'
        run_command(["git", "remote", "add", "origin", url])


def push_to_github(token: str = "") -> None:
    """Push the repository to GitHub."""
    print("\n[5/5] Pushing to GitHub...")

    # Configure git for HTTPS auth (safe: no shell interpolation)
    if token:
        run_command(
            ["git", "config", "--global", "credential.helper", "store"]
        )
        url = f'https://{token}@github.com/{user}/{repo_name}.git'
        run_command(["git", "remote", "set-url", "origin", url])

    # Push with force for fresh clone
    run_command(
        ["git", "push", "-u", "origin", "main", "--force"],
        check=True,
    )


def verify_push() -> None:
    """Verify the push was successful."""
    print("\n[VERIFYING] Push status...")
    run_command(["git", "remote", "-v"])
    run_command(["git", "branch", "-a"])


def main():
    parser = argparse.ArgumentParser(
        description="Setup and push adversarial LLM test suite to GitHub"
    )
    parser.add_argument(
        "--user",
        type=str,
        default="SquaredSauce",
        help="GitHub username (default: SquaredSauce)",
    )
    parser.add_argument(
        "--repo",
        type=str,
        default="adversarial-llm-test-suite",
        help="Repository name (default: adversarial-llm-test-suite)",
    )
    parser.add_argument(
        "--token",
        type=str,
        default="",
        help="GitHub personal access token (HTTPS auth, optional for SSH)",
    )
    parser.add_argument(
        "--ssh-key",
        type=str,
        default=None,
        help="SSH key passphrase (for SSH auth, optional)",
    )

    args = parser.parse_args()

    if not os.path.exists("setup.py"):
        print("Error: This file must be run from the repository root.")
        sys.exit(1)

    user = args.user
    repo_name = args.repo

    print("=" * 60)
    print("  Adversarial LLM Test Suite — GitHub Setup")
    print("=" * 60)
    print(f"  User: @{user}")
    print(f"  Repo: @{repo_name}")
    print()

    try:
        setup_git_repo()
        add_all_files()
        commit_files("Initial commit: Adversarial LLM Test Suite")
        create_remote_repo(user, repo_name)
        push_to_github(args.token)
        verify_push()

        print("\n✅ Setup complete! Your repository is now on GitHub.")
        print(f"   URL: https://github.com/{user}/{repo_name}")

    except KeyboardInterrupt:
        print("\n⚠️  Interrupted. Aborting setup.")
        sys.exit(1)


if __name__ == "__main__":
    main()