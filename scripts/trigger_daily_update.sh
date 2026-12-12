#!/usr/bin/env bash
# Trigger the normal GitHub runner with an SSH push, without writing to main.
set -euo pipefail

remote=${1:?Expected a Git remote URL and a state directory}
state=${2:?Expected a state directory}
branch=codex/daily-trigger
marker=.github/daily-trigger
export TZ=Asia/Shanghai
issue_date=$(date --date='9 hours ago' +%F)

mkdir -p -- "$state"
cd -- "$state"
exec 9>trigger.lock
flock -n 9 || exit 0
if [[ ! -d repository.git ]]; then
    git init --quiet --bare --initial-branch=main repository.git
fi
cd repository.git
git fetch --no-tags --quiet -- "$remote" +refs/heads/main:refs/remotes/origin/main
main=$(git rev-parse FETCH_HEAD)

missing=false
for directory in docs docs/architecture; do
    for extension in html json; do
        size=$(git cat-file -s "$main:$directory/$issue_date.$extension" 2>/dev/null || echo 0)
        if (( size == 0 )); then
            missing=true
        fi
    done
done
if [[ "$missing" == false ]]; then
    echo "Both issues for $issue_date already exist."
    exit 0
fi

# Each signal has the current main tree plus a timestamp. Keep the previous
# signal as a parent so that retries are fast-forwards, even when main is idle.
parents=(-p "$main")
remote_branch=$(git ls-remote --heads -- "$remote" "refs/heads/$branch")
if [[ -n "$remote_branch" ]]; then
    git fetch --no-tags --quiet -- "$remote" "+refs/heads/$branch:refs/remotes/origin/$branch"
    previous=$(git rev-parse FETCH_HEAD)
    if ! git cat-file -e "$previous:$marker"; then
        echo "Unexpected branch contents on $branch. Refusing to update it." >&2
        exit 1
    fi
    parents+=(-p "$previous")
fi
git read-tree "$main"
signal=$(date --iso-8601=seconds | git hash-object -w --stdin)
git update-index --add --cacheinfo "100644,$signal,$marker"
tree=$(git write-tree)
commit=$(git -c user.name='Paper Daily Timer' -c user.email='paper-daily-timer@users.noreply.github.com' \
    commit-tree "$tree" "${parents[@]}" -m "Trigger Paper Daily for $issue_date")
git push -- "$remote" "$commit:refs/heads/$branch"
