#!/usr/bin/env bash
# The only setup step, for the benchmark's side, all from lockfiles: its Python environment (uv.lock), the npm
# harnesses (benchmark/harnesses-npm), pi's runner and the run viewer's page. Each task's own Python environment is fetched before a run of it starts.
set -euo pipefail
cd "$(dirname "$0")"

# On Linux (and Windows, in WSL2) every run's harness sandbox is bubblewrap, which must be able to make namespaces.
if [[ $(uname -s) == Linux ]]; then
    if grep -qi microsoft /proc/sys/kernel/osrelease && ! grep -qi wsl2 /proc/sys/kernel/osrelease; then
        echo "install.sh: this is WSL1, which has no namespaces for the sandbox; in PowerShell run: wsl --set-version <distro> 2" >&2
        exit 1
    fi
    if ! command -v bwrap >/dev/null; then
        echo "install.sh: the harness sandbox needs bubblewrap: sudo apt install bubblewrap" >&2
        exit 1
    fi
    if ! failed=$(bwrap --unshare-all --ro-bind / / true 2>&1); then
        if [[ $(cat /proc/sys/kernel/apparmor_restrict_unprivileged_userns 2>/dev/null) == 1 ]]; then
            echo "install.sh: AppArmor refuses the sandbox its namespaces (Ubuntu 23.10 and later): sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0, and to keep it: echo kernel.apparmor_restrict_unprivileged_userns=0 | sudo tee /etc/sysctl.d/60-bubblewrap.conf" >&2
        else
            echo "install.sh: bubblewrap cannot make the sandbox's namespaces: $failed" >&2
        fi
        exit 1
    fi
fi

# A task's env/ may build a pinned native tool from source (appendix/stale/tasks/visual-game/chess-forced-mate/env/stockfish/) when its packages are fetched.
if ! command -v c++ >/dev/null; then
    if [[ $(uname -s) == Darwin ]]; then
        echo "install.sh: tasks build pinned native tools with a C++ compiler, c++, and there is none: xcode-select --install" >&2
    else
        echo "install.sh: tasks build pinned native tools with a C++ compiler, c++, and there is none: sudo apt install build-essential" >&2
    fi
    exit 1
fi

uv sync
(cd benchmark/harnesses-npm && npm ci)
(cd benchmark/pi-runner && npm ci && npm run build)
(cd benchmark/viewer && npm ci && npm run build)
