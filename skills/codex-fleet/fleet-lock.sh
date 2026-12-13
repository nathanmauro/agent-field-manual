#!/usr/bin/env bash

# Sourced by the three fleet writers. The caller removes the file on exit.
fleet_acquire_lock() {
  local lock_file="$1" attempt=0

  # Ubuntu 26.04's mkdir can report success to several contenders for one path.
  # Bash noclobber requests exclusive creation. Scope it to just the lock file.
  until (
    set -o noclobber
    [[ ! -e "$lock_file" ]] && : > "$lock_file"
  ) 2> /dev/null; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 200 ]; then
      echo "ERR: timed out waiting for lock: $lock_file" >&2
      return 1
    fi
    sleep 0.05
  done
}
