#!/usr/bin/env bash
set -euo pipefail

empty_bootstrap() {
  [[ $1 == https://github.com/zaidbinnaveed/Resurge.git &&
     $2 == 0 && -z $3 && -z $4 && -z $5 ]]
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
  cd "$(git rev-parse --show-toplevel)"
  push_url=$(git remote get-url --push --all origin)
  [[ $push_url == https://github.com/zaidbinnaveed/Resurge.git ]]
  [[ $(git remote get-url --all origin) == "$push_url" ]]
  [[ $(git branch --show-current) == main ]]
  local_refs=$(git for-each-ref --format='%(refname)')
  unknown=$(git ls-files --others --exclude-standard)
  rc=0
  remote_refs=$(GIT_TERMINAL_PROMPT=0 git ls-remote origin) || rc=$?
  empty_bootstrap "$push_url" "$rc" "$remote_refs" "$local_refs" "$unknown" || {
    echo 'Stop bootstrap and review authentication, refs and untracked files.' >&2
    exit 1
  }
  echo 'Empty bootstrap preflight passed. Write permissions remain untested.'
fi
