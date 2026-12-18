"""Private, offline SAM timeline. No downloads, writes, or implicit approvals."""
import hashlib
import json
import re
from bisect import bisect_left

import numpy as np


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                     allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def key(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value):
        raise ValueError("opaque source ID required")
    return value


def build(path, *, source_id, created, beat_ms, tracker_version, dancer_id,
          first_one=None, pts_ms=None):
    """Read one SAM NPZ. Caller supplies a trusted beat grid, never a URL."""
    key(source_id)
    with np.load(path, allow_pickle=False) as z:
        arrays = {k: z[k] for k in ("kp3d", "kp2d", "camt", "ok", "cut")}
        fps = float(z["fps"].item())
    n = len(arrays["ok"])
    if not n or not 0 < fps <= 1000:
        raise ValueError("invalid fps or frame count")
    shapes = dict(kp3d=(n, 70, 3), kp2d=(n, 70, 2), camt=(n, 3), ok=(n,), cut=(n,))
    hashes = {}
    for name, a in arrays.items():
        if a.shape != shapes[name] or a.dtype.kind not in "biuf":
            raise ValueError(name)
        hashes[name] = hashlib.sha256(a.dtype.str.encode() + a.tobytes()).hexdigest()
    for name in ("ok", "cut"):
        if not np.isin(arrays[name], [0, 1]).all():
            raise ValueError(name)
    times = (list(pts_ms) if pts_ms is not None
             else [round(1000 * i / fps) for i in range(n + 1)])
    beats = list(beat_ms)
    for seq in (times, beats):
        if (len(seq) < 2 or any(type(t) is not int or t < 0 for t in seq)
                or any(a >= b for a, b in zip(seq, seq[1:]))):
            raise ValueError("invalid time grid")
    if len(times) != n + 1 or times[0] != 0 or beats[-1] > times[-1]:
        raise ValueError("invalid video bounds")
    if first_one is not None and (type(first_one) is not int or not 0 <= first_one < len(beats)-1):
        raise ValueError("invalid downbeat")
    base = "pts" if pts_ms is not None else "fps_estimate"
    fingerprint = digest(dict(sourceId=source_id, tracker=tracker_version, dancer=dancer_id,
                              inputs=hashes, frames=times, beats=beats, firstOne=first_one,
                              fps=fps.hex(), timebase=base, algorithm=1))
    doc = dict(meta=dict(schema="choreo_timeline_spec", version=1, created=created,
                         generator="tools/choreo/timeline_build.py", sourceHash=fingerprint),
               sourceId=source_id, sourceRevision=fingerprint, rights="pending",
               tracker="sam3d", timebase=base, durationMs=times[-1], beatMs=beats,
               runs=[], candidates=[], selected=[], transitions=[], phrases=[])
    if first_one is not None:
        doc["firstOne"] = first_one
    xyz = arrays["kp3d"]
    valid = arrays["ok"].astype(bool) & np.isfinite(xyz).all(axis=(1, 2))
    valid &= np.isfinite(arrays["camt"]).all(axis=1)
    start = None
    previous = None
    for i in range(n + 1):
        if start is not None and (i == n or not valid[i] or arrays["cut"][i]):
            rid = f"s{start}"
            doc["runs"].append(dict(cutId=rid, startMs=times[start], endMs=times[i]))
            history = []
            next_free = 0
            for b in range(bisect_left(beats, times[start]), len(beats)-8):
                if beats[b+8] > times[i]:
                    break
                lo = bisect_left(times, beats[b])
                hi = bisect_left(times, beats[b+8])
                if hi-lo < 2:
                    continue
                oid = f"{rid}_b{b}"
                pose = xyz[lo:hi].astype(np.float64)
                # Private fingerprint preserves distinct sampled performances.
                # It does not infer a semantic moveId or deduplicate repeats.
                motion = np.diff(pose, axis=0)
                c = dict(occurrenceId=oid, cutId=rid, startMs=beats[b], endMs=beats[b+8],
                         beatStart=b, beatCount=8, reviewState="pending",
                         poseHash=hashlib.sha256(pose.astype("<f8").tobytes()).hexdigest(),
                         deltaRmsMicro=round(float(np.sqrt(np.mean(motion**2))) * 1_000_000))
                doc["candidates"].append(c)
                if b < next_free or (first_one is not None and
                                     (b < first_one or (b-first_one) % 8)):
                    continue
                next_free = b+8
                if previous:
                    joined = previous["cutId"] == rid and previous["endMs"] == beats[b]
                    doc["transitions"].append([previous["occurrenceId"], oid,
                                               "join" if joined else "break"])
                    if not joined:
                        history.clear()
                previous = c
                doc["selected"].append(oid)
                history.append(oid)
                if first_one is not None:
                    for size in (1, 2, 4):
                        if len(history) >= size:
                            doc["phrases"].append([history[-size], oid, 8*size])
            start = None
        if i < n and valid[i] and start is None:
            start = i
    return doc


def playlist(ids, process, completed=None):
    """One private batch snapshot. Resume with its successful timelines only."""
    docs, rows, first = {}, [], {}
    for pos, sid in enumerate(ids):
        row = dict(position=pos)
        rows.append(row)
        try:
            key(sid)
            row["sourceId"] = sid
            if sid in first:
                row.update(status="duplicate", original=first[sid])
                continue
            first[sid] = pos
            cached = (completed or {}).get(sid)
            doc = process(sid) if cached is None else cached
            if doc["sourceId"] != sid or doc["meta"]["version"] != 1:
                raise ValueError("wrong source or schema")
            if not doc["selected"]:
                row["status"] = "no_steps"
                continue
            docs[sid] = doc
            row["status"] = "processed" if cached is None else "resumed"
        except (FileNotFoundError, PermissionError):
            row["status"] = "unavailable"
        except Exception as exc:
            row.update(status="error", errorType=type(exc).__name__)
    return dict(items=rows, timelines=docs)
