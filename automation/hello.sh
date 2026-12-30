#!/bin/bash
# Hälsningen. Start only with an approved GPU and a provider-side stopAt.
# Override ENTRYPOINT with /usr/bin/tini -- /bin/bash -c and pass this file as the sole CMD element.
set -euo pipefail
unset RUNPOD_API_KEY TOWN_AUTO_STOP
: "${RUNPOD_POD_ID:?}" "${TOWN_DOWNLOAD_TOKEN:?}" "${TOWN_STORAGE_KEY:?}"
test "${TOWN_STORAGE:-}" = encrypted
cd /opt/town
name=eli-hello-01
town storage-check
nvidia-smi --query-gpu=name --format=csv,noheader | grep -Fx 'NVIDIA GeForce RTX 4090'
town serve &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
ready=0
for i in {1..15}; do
  if curl -qfsS --max-time 2 -H 'X-Forwarded-Proto: https' http://127.0.0.1:8080/ 2>/dev/null | grep -q 'Hämta ditt jobb'; then ready=1; break; fi
  sleep 1
done
test "$ready" = 1 || { echo 'Webbserver saknas'; exit 1; }
rev=48b116f074769e5174800d9f9d0c53f1fdde3d6a
folder=$(mktemp -d /tmp/eli-hello.XXXXXXXX)
chmod 755 "$folder"
umask 022
curl -qfsSL --proto '=https' --max-time 90 --retry 1 "https://codeload.github.com/abulfazlsv-design/in-this-town/zip/$rev" -o "$folder/scene.zip"
unzip -q "$folder/scene.zip" "in-this-town-$rev/assets/*" "in-this-town-$rev/dialogue/*.py" "in-this-town-$rev/dialogue/presets.json" "in-this-town-$rev/docker/*.py" "in-this-town-$rev/shots/hello/*" -d "$folder"
cd "$folder/in-this-town-$rev"
echo '8b5ced215de7a7c3449bc37930593665155059e072ab69891e4449a9370d7121  shots/hello/Hello.blend' | sha256sum -c -
kill -0 "$server"
python3 -I shots/hello/run.py "$name" --renderer optix --frames 150 --encoder x264 --workers 4
echo "Hämta $name på https://$RUNPOD_POD_ID-8080.proxy.runpod.net/"
wait "$server"
