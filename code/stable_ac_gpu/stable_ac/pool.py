"""Find shorter verified ordinary AC paths across the scored SAIR manifest."""

import argparse
from contextlib import closing
import hashlib
import json
from multiprocessing import get_context
from pathlib import Path
import signal
import sys

from . import ordered, pool_store, sair


class Search:
    def __init__(self, args, seeds):
        self.args = args
        self.policy = None
        if args.phase == "policy":
            from .pool_policy import Policy
            self.policy = Policy(args.checkpoint, args.device, args.score_batch)
        self.exact = ordered.reverse_table(args.reverse_depth)
        self.routes = ordered.seed_table(seeds, args.seed_halo)

    def run(self, job):
        cid, state, low, ceiling = job
        a = self.args
        if a.phase == "scan":
            moves, low, method = ordered.probe(state, self.exact, a.reverse_depth,
                                               self.routes, a.forward_depth)
        elif state in self.exact:
            moves = ordered.suffix(self.exact, state)
            low, method = len(moves), "exact"
        else:
            word_cap, total_cap = 48, 64
            if self.policy is not None:
                word_cap = self.policy.limits.max_word_length
                total_cap = self.policy.limits.max_total_length
            moves = ordered.beam(state, self.exact, a.reverse_depth, self.routes,
                                 a.beam_width, a.steps, ceiling, low, self.policy,
                                 a.length_slots, word_cap, total_cap)
            method = a.phase
        return cid, low, moves, method


def init_worker(args, seeds):
    global worker_search
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    worker_search = Search(args, seeds)


def worker_job(job):
    return worker_search.run(job)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("--phase", choices=["scan", "length", "policy", "export"], default="scan")
    p.add_argument("--official", type=Path, default=sair.PROJECT / "data/official",
                   help="official checkout containing competition/tools/verifier")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--snapshot", type=Path, help="use a saved public AC snapshot")
    g.add_argument("--refresh", action="store_true", help="download, validate and cache the current public board")
    p.add_argument("--out", type=Path, default=Path("runs/pool"))
    p.add_argument("--paths", type=Path, action="append", default=[],
                   help="additional official TXT paths to shorten, repeatable")
    p.add_argument("--reverse-depth", type=int, default=7, help="unpruned ordered BFS from (x,y)")
    p.add_argument("--forward-depth", type=int, default=3, help="unpruned forward depth for the scan")
    p.add_argument("--seed-halo", type=int, default=1, help="neighbor layers around verified trajectories")
    p.add_argument("--beam-width", type=int, default=64)
    p.add_argument("--steps", type=int, default=32, help="forward beam layers before joining a known suffix")
    p.add_argument("--length-slots", type=int, default=None, help="PPO beam places reserved for short pairs (default 1/4)")
    p.add_argument("--checkpoint", type=Path, default=Path("runs/pilot.pt"))
    p.add_argument("--device", default="cuda", help="PyTorch device for the policy phase")
    p.add_argument("--score-batch", type=int, default=128)
    p.add_argument("--workers", type=int, default=1, help="CPU processes for scan or length; one process for policy")
    p.add_argument("--limit", type=int, help="maximum pending IDs this invocation")
    p.add_argument("--public-max", type=int, help="only process IDs with a public record at most this long")
    args = p.parse_args(argv)
    if args.length_slots is None:
        args.length_slots = args.beam_width // 4
    if min(args.reverse_depth, args.forward_depth, args.seed_halo, args.steps) < 0:
        p.error("depths, seed halo and steps must be nonnegative")
    if min(args.beam_width, args.workers, args.score_batch) < 1 or not 0 <= args.length_slots <= args.beam_width:
        p.error("positive beam width, workers and score batch required; length slots must fit the beam")
    if args.phase == "policy" and args.workers != 1:
        p.error("use one GPU-owning process for the policy phase")
    if (args.limit is not None and args.limit < 1) or (args.public_max is not None and args.public_max < 0):
        p.error("limit must be positive and public-max must be nonnegative")
    return args


def load_official(root):
    tools = root / "competition/tools"
    path = tools / "verifier/data/manifest.json"
    manifest = json.loads(path.read_bytes())
    sys.path.insert(0, str(tools.resolve()))
    from verifier import specs
    errors = specs.check_move_specs(manifest["move_specs"])
    if errors:
        raise ValueError(str(errors))
    selected = [r for r in manifest["challenges"] if r["move_spec_version"] == "ac-r2-v1" and r["scored"]]
    records = {r["challenge_id"]: r for r in selected}
    if len(records) != len(selected) or not records or any(
            r["target_relators"] != [[1], [2]] or not r["challenge_id"].startswith("ac-") for r in selected):
        raise ValueError("expected unique scored ordinary AC instances targeting exactly (x,y)")

    def verify(cid, moves):
        return specs.verify_challenge(records[cid], moves, "ac-r2-v1", manifest["limits"])

    return records, manifest["manifest_hash"], manifest["limits"]["max_path_length"], verify


def import_seeds(args, db, records, verify):
    default = Path(__file__).resolve().parents[1] / "examples/pool_paths.txt"
    tables = [default, *sorted((sair.PROJECT / "certificates").glob("*.txt")), *args.paths]
    seeds = []
    digest = hashlib.sha256()
    unique = set()
    for path in tables:
        raw = path.read_bytes()
        digest.update(hashlib.sha256(raw).digest())
        for i, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
            line = line.partition("#")[0].strip()
            if not line:
                continue
            cid, _, encoded = line.partition(":")
            cid = cid.strip()
            if cid.startswith("sac-"):
                continue
            if cid not in records:
                raise ValueError(f"{path}:{i} unknown ordinary ID {cid}")
            moves = json.loads(encoded)
            result = verify(cid, moves)
            if not result["ok"]:
                raise ValueError(f"{path}:{i} {cid} failed official replay: {result}")
            key = cid, bytes(moves)
            if key not in unique:
                unique.add(key)
                seeds.append((ordered.pack(records[cid]["initial_relators"]), moves))
                pool_store.remember(db, cid, moves=moves, method="input")
    return seeds, digest.hexdigest()


def pending(args, db, records, board, public_hash, seeds_hash, cap):
    settings = [1, args.phase, args.reverse_depth, args.seed_halo, seeds_hash]
    if args.phase == "scan":
        settings.append(args.forward_depth)
    else:
        settings.extend([public_hash, args.beam_width, args.steps])
    if args.phase == "policy":
        settings.extend([args.length_slots, args.score_batch, args.device,
                         hashlib.sha256(args.checkpoint.read_bytes()).hexdigest()])
    profile = hashlib.sha256(json.dumps(settings).encode()).hexdigest()
    done = {r[0] for r in db.execute("SELECT id FROM attempts WHERE profile=?", (profile,))}
    known = {k: (lo, n) for k, lo, n in db.execute("SELECT id,lo,n FROM best")}
    jobs = []
    for cid, rec in sorted(records.items()):
        public = board[cid]
        if cid in done or (args.public_max is not None and (public is None or public > args.public_max)):
            continue
        low, n = known.get(cid, (0, None))
        ceiling = min(cap, public if public is not None else cap, n - 1 if n is not None else cap)
        if args.phase != "scan" and ceiling < low:
            continue
        jobs.append((cid, ordered.pack(rec["initial_relators"]), low, ceiling))
        if args.limit is not None and len(jobs) == args.limit:
            break
    return profile, jobs


def run(args):
    records, manifest_hash, cap, verify = load_official(args.official)
    args.out.mkdir(parents=True, exist_ok=True)
    board, date, public_hash = pool_store.load_board(records, args.out, args.snapshot, args.refresh)
    print(f"Public AC snapshot {date}. {len(records)} scored IDs.", flush=True)
    with closing(pool_store.open_store(args.out, manifest_hash)) as db:
        if args.phase != "export":
            with db:
                seeds, seeds_hash = import_seeds(args, db, records, verify)
            profile, jobs = pending(args, db, records, board, public_hash, seeds_hash, cap)
            print(f"{args.phase}: {len(jobs)} pending IDs in this run.", flush=True)

            def save(results):
                for i, (cid, low, moves, method) in enumerate(results, 1):
                    if moves is not None:
                        outcome = verify(cid, moves)
                        if not outcome["ok"]:
                            if outcome["code"] not in ("E_PATH_TOO_LONG", "E_LENGTH_LIMIT", "E_WORK_BUDGET"):
                                raise RuntimeError(f"{cid} failed official replay: {outcome}")
                            moves = None
                    with db:
                        pool_store.remember(db, cid, low, moves, method)
                        db.execute("INSERT OR IGNORE INTO attempts VALUES(?,?)", (profile, cid))
                    if i % 250 == 0 or i == len(jobs):
                        print(f"Saved {i}/{len(jobs)}.", flush=True)

            try:
                if jobs and args.workers == 1:
                    engine = Search(args, seeds)
                    save(map(engine.run, jobs))
                elif jobs:
                    with get_context("spawn").Pool(args.workers, init_worker, (args, seeds)) as pool:
                        save(pool.imap_unordered(worker_job, jobs, chunksize=8))
            except KeyboardInterrupt:
                print("Interrupted. Completed IDs are saved.", flush=True)
        report = pool_store.export(db, board, date, public_hash, args.out)
        print(json.dumps(report, indent=2))
        print(args.out / "candidates.zip")


def main(argv=None):
    args = parse_args(argv)
    try:
        run(args)
    except (OSError, KeyError, ValueError, ImportError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
