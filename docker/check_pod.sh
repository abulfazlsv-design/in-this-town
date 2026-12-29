#!/usr/bin/env bash
# Exercises the real image offline. No external API or paid GPU.
set -euo pipefail
image=${1:?Docker image required}
volume=$(docker volume create)
name="town-ci-$$"
cleanup() {
  docker rm -f "$name" >/dev/null 2>&1 || true
  docker volume rm "$volume" >/dev/null
}
trap cleanup EXIT
export TOWN_DOWNLOAD_TOKEN
TOWN_DOWNLOAD_TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
docker run -d --name "$name" --network none -e TOWN_DOWNLOAD_TOKEN -v "$volume:/workspace" "$image"
for attempt in {1..30}; do
  if docker exec "$name" test -d /workspace/town-results; then break; fi
  sleep 1
done
docker exec -t "$name" bash -lc 'test -t 1 && command -v ps && command -v wget && test -w "$HOME"'
docker exec "$name" town bash -c 'test "$(id -u)" = 10001 && test -w /workspace/town-results'
docker exec "$name" town job check --renderer cpu --workers 2 --frames 8
docker exec -t "$name" bash -lc 'test -t 1 && test -s /workspace/town-results/check/Dialogue.mp4'
docker restart -t 3 "$name"
docker exec -i "$name" python3 - <<'PY'
import os, http.client, hashlib, json, time, urllib.parse
def request(token, file):
    c=http.client.HTTPConnection("127.0.0.1",8080,timeout=10)
    try:
        c.request("POST","/download",urllib.parse.urlencode(dict(job="check",token=token,file=file)),
                  {"Content-Type":"application/x-www-form-urlencoded"})
        res=c.getresponse()
        return res.status,res.read()
    finally:
        c.close()
for i in range(50):
    try:
        assert request("bad","Dialogue.mp4")[0]==403
        break
    except ConnectionRefusedError:
        time.sleep(.1)
else:
    raise RuntimeError("Server failed to start")
def get(file):
    code,data=request(os.environ["TOWN_DOWNLOAD_TOKEN"],file)
    assert code==200
    return data
manifest=json.loads(get("manifest.json"))
assert set(manifest)=={"Dialogue.mp4","results.json"}
for file,expected in manifest.items():
    assert hashlib.sha256(get(file)).hexdigest()==expected
result=json.loads(get("results.json"))
assert result["frames"]==8 and result["overlap"] and result["device"]=="CPU"
print("Persistent download verified",result)
PY
