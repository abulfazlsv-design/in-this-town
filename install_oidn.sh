#!/usr/bin/env bash
# Fristående CPU-brusreducering, endast för fast60.
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == 'Linux x86_64' ]] || { echo 'Kräver Linux x86_64' >&2; exit 1; }
name=oidn-2.5.1.x86_64.linux
target="local/$name"
mkdir -p local
if [[ ! -x "$target/bin/oidnDenoise" ]]; then
    tmp=$(mktemp -d local/oidn-install.XXXXXXXX)
    archive=${1:-$tmp/oidn.tar.gz}
    if [[ $# == 0 ]]; then
        curl --fail --location --proto '=https' --retry 2 -o "$archive" "https://github.com/RenderKit/oidn/releases/download/v2.5.1/$name.tar.gz"
    fi
    echo "743c3e2aff8c220d5d70fe6cb970fb3d36f2702d2693c61d1d148e404cf37cd6  $archive" | sha256sum -c -
    tar -xzf "$archive" -C "$tmp"
    mv -T "$tmp/$name" "$target"
fi
"$target/bin/oidnDenoise" --list_devices
python3 -c 'import numpy, PIL' || { echo 'Installera NumPy och Pillow för Python 3.' >&2; exit 1; }
