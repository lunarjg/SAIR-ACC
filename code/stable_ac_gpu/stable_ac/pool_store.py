"""Persist verified, ordered paths and compare them with a dated public snapshot."""

import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZipFile

from . import sair


SNAPSHOT_URL = "https://api.sair.foundation/api/acc/discoveries/snapshot?problem=ac"
FROZEN = sair.PROJECT / "results/data/snapshot_ac_2026-11-26T0705Z.json"


def load_board(ids, directory, source, refresh):
    cached = directory / "snapshot.json"
    if refresh:
        request = Request(SNAPSHOT_URL, headers={"User-Agent": "SAIR-ACC pool search"})
        with urlopen(request, timeout=30) as response:
            raw = response.read()
    else:
        if source is None:
            source = next((p for p in (cached, sair.PROJECT / "data/snap_ac.json", FROZEN) if p.is_file()), None)
            if source is None:
                raise ValueError("no saved AC snapshot found; supply --refresh or --snapshot FILE")
        raw = source.read_bytes()
    data = json.loads(raw)["data"]
    if data["problem"] != "ac" or not data["generatedAt"]:
        raise ValueError("expected a dated ordinary AC snapshot")
    board = {}
    for row in data["items"]:
        cid, n = row["challengeId"], row["currentBestLength"]
        if (row["status"], n) != ("unsolved", None) and not (
                row["status"] == "solved" and type(n) is int and n >= 0):
            raise ValueError(f"inconsistent public record for {cid}")
        if cid in board:
            raise ValueError(f"duplicate snapshot ID {cid}")
        board[cid] = n
    if set(board) != set(ids) or data["totalCount"] != len(board):
        raise ValueError("snapshot and scored ordinary manifest IDs differ")
    if refresh:
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
            output.write(raw)
        os.replace(output.name, cached)
    return board, data["generatedAt"], hashlib.sha256(raw).hexdigest()


def open_store(directory, manifest_hash):
    db = sqlite3.connect(directory / "pool.sqlite3", timeout=30)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS manifest (slot INTEGER PRIMARY KEY CHECK(slot=1), hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS best (
            id TEXT PRIMARY KEY, lo INTEGER NOT NULL DEFAULT 0, n INTEGER,
            moves TEXT, method TEXT, seed_n INTEGER);
        CREATE TABLE IF NOT EXISTS attempts (
            profile TEXT, id TEXT, PRIMARY KEY (profile,id));
    """)
    db.execute("INSERT OR IGNORE INTO manifest VALUES (1,?)", (manifest_hash,))
    old = db.execute("SELECT hash FROM manifest WHERE slot=1").fetchone()
    if old[0] != manifest_hash:
        db.close()
        raise ValueError("this output directory belongs to a different manifest")
    db.commit()
    return db


def remember(db, cid, lower=0, moves=None, method=None):
    """The caller verifies moves against the official instance before this transaction."""
    db.execute("""INSERT INTO best(id,lo) VALUES(?,?)
                  ON CONFLICT(id) DO UPDATE SET lo=max(lo,excluded.lo)""", (cid, lower))
    if moves is None:
        return
    n = len(moves)
    if method == "input":
        db.execute("UPDATE best SET seed_n=? WHERE id=? AND (seed_n IS NULL OR seed_n>?)", (n, cid, n))
    db.execute("UPDATE best SET n=?,moves=?,method=? WHERE id=? AND (n IS NULL OR n>?)",
               (n, json.dumps(moves, separators=(",", ":")), method, cid, n))


def pack_batches(archive, name, lines, date, max_count=500, max_bytes=10_000_000):
    header = f"# Ordinary AC, {name}. Public comparison snapshot {date}.\n".encode()
    payload = bytearray(header)
    count = 0
    part = 1
    for line in lines:
        encoded = (line + "\n").encode()
        if len(header) + len(encoded) > max_bytes:
            raise ValueError("a certificate is too large for one official submission")
        if count == max_count or len(payload) + len(encoded) > max_bytes:
            archive.writestr(f"{name}/part-{part:03}.txt", payload)
            payload = bytearray(header)
            count = 0
            part += 1
        payload.extend(encoded)
        count += 1
    if count:
        archive.writestr(f"{name}/part-{part:03}.txt", payload)


def export(db, board, date, digest, directory):
    stats = dict(total=len(board), public_solved=sum(v is not None for v in board.values()),
                 lower_bounds=0, verified_paths=0, proven_minima=0, strict_beats=0,
                 first_paths=0, ties=0, shortened_inputs=0, new_or_shortened_beats=0)
    rows = {r[0]: r[1:] for r in db.execute("SELECT id,lo,n,moves,method,seed_n FROM best")}
    categories = {name: [] for name in ("record-candidates", "proven-minima", "shortened-inputs", "local-best")}
    csv_text = io.StringIO(newline="")
    writer = csv.writer(csv_text)
    writer.writerow(["id", "public_moves", "input_moves", "local_moves", "global_lower_bound",
                     "proven_minimum", "vs_snapshot", "method"])
    for cid, public in sorted(board.items()):
        low, n, encoded, method, seed = rows.get(cid, (0, None, None, None, None))
        if (public is not None and public < low) or (n is not None and n < low):
            raise ValueError(f"a path contradicts the lower bound for {cid}")
        optimal = n is not None and n == low
        stats["lower_bounds"] += int(low > 0)
        comparison = ""
        if n is not None:
            line = f"{cid}: {encoded}"
            categories["local-best"].append(line)
            stats["verified_paths"] += 1
            if optimal:
                categories["proven-minima"].append(line)
                stats["proven_minima"] += 1
            if seed is not None and n < seed:
                categories["shortened-inputs"].append(line)
                stats["shortened_inputs"] += 1
            if public is None or n < public:
                comparison = "first" if public is None else "shorter"
                stats["first_paths" if public is None else "strict_beats"] += 1
                stats["new_or_shortened_beats"] += int(seed is None or n < seed)
                categories["record-candidates"].append(line)
            elif n == public:
                comparison = "tie"
                stats["ties"] += 1
            else:
                comparison = "longer"
        writer.writerow([cid, public, seed, n, low, int(optimal), comparison, method])
    report = dict(snapshot=date, snapshot_sha256=digest, **stats)
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as temp:
        filename = Path(temp.name)
    try:
        with ZipFile(filename, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("report.json", json.dumps(report, indent=2) + "\n")
            archive.writestr("pool.csv", csv_text.getvalue())
            for name, lines in categories.items():
                pack_batches(archive, name, lines, date)
        os.replace(filename, directory / "candidates.zip")
    finally:
        filename.unlink(missing_ok=True)
    return report
