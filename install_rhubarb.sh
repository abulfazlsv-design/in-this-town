#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == 'Linux x86_64' ]] || { echo 'Kräver Linux x86_64' >&2; exit 1; }
name=Rhubarb-Lip-Sync-1.14.0-Linux
target="local/tools/$name"
mkdir -p local/tools
if [[ ! -x "$target/rhubarb" ]]; then
    tmp=$(mktemp -d local/tools/install.XXXXXXXX)
    archive=${1:-$tmp/rhubarb.zip}
    if [[ $# == 0 ]]; then
        curl --fail --location --proto '=https' --retry 2 -o "$archive" "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/$name.zip"
    fi
    echo "a9a9074862cff47b2d59b8bf399a678a3b0b74f9452ad6ad94cb292913dd8667  $archive" | sha256sum -c -
    unzip -q "$archive" -d "$tmp"
    mv -T "$tmp/$name" "$target"
fi
"$target/rhubarb" --version
