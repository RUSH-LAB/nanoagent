#!/usr/bin/env bash
# The only setup step, for the benchmark's side, all from lockfiles: its Python environment (uv.lock), the npm
# harnesses (benchmark/harnesses-npm), pi's runner, the run viewer's page and waveform's plugins (a pinned commit). Each task's own Python environment is fetched before a run of it starts.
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

uv sync
(cd benchmark/harnesses-npm && npm ci)
(cd benchmark/pi-runner && npm ci && npm run build)
(cd benchmark/viewer && npm ci && npm run build)

# waveform's plugins (harnesses.WAVEFORM_FORK): the fork of dsh's repository at the commit waveform's runs name, only the plugins'
# bundles, waveform/dist, each a self-contained module that a variant's dsh_patch loads by path.
WAVEFORM_COMMIT=8442e812d8ed644b56676747f06139fd8c9b30dc
if [[ ! -e benchmark/waveform-fork ]]; then
    git init -q benchmark/waveform-fork
    git -C benchmark/waveform-fork remote add origin https://github.com/hosung-k1m/waveform.git
    git -C benchmark/waveform-fork sparse-checkout set waveform/dist
fi
if [[ $(git -C benchmark/waveform-fork rev-parse -q --verify HEAD || true) != "$WAVEFORM_COMMIT" ]]; then
    git -C benchmark/waveform-fork fetch -q --depth 1 --filter=blob:none origin "$WAVEFORM_COMMIT"
    git -C benchmark/waveform-fork checkout -q --detach "$WAVEFORM_COMMIT"
fi
