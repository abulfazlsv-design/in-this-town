"""Read only verified recordings and timestamps. Never unpack arbitrary paths."""

from pathlib import Path
import hashlib, json, os, zipfile, sys
import script


def ingest(archive):
    os.umask(0o077)
    target = Path(__file__).resolve().parents[3] / "local/feature/voices"
    with zipfile.ZipFile(archive) as source:
        if sum(i.file_size for i in source.infolist()) > 64 * 1024 * 1024:
            raise ValueError("Check audio pack size")
        clips = json.loads(source.read("timing.json"))["clips"]
        rows = script.slots()
        if len(clips) != len(rows):
            raise ValueError("Expected 13 recordings")
        validated = []
        for row in rows:
            (clip,) = [c for c in clips if c["text"] == row["text"]]
            role = "friend" if row["role"] == "Jay" else row["role"].lower()
            if clip["speaker"] != role or (
                role == "narrator" and clip["voice_name"] != "in this town"
            ):
                raise ValueError(row["file"])
            audio = source.read(clip["file"])
            digest = hashlib.sha256(audio).hexdigest()
            if (
                clip["sha256"] != digest
                or [i["text"] for i in clip["words"]] != row["text"].split()
            ):
                raise ValueError("Clip mismatch: " + row["file"])
            data = dict(sha256=digest, seconds=[i["start"] for i in clip["words"]])
            validated.append((row["file"], audio, data))
    target.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, audio, data in validated:
        (target / name).with_suffix(".mp3").write_bytes(audio)
        (target / name).with_suffix(".json").write_text(json.dumps(data))
    print(len(validated), "verified originals")


if __name__ == "__main__":
    ingest(sys.argv[1])
