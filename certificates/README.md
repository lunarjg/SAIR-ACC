# Certificates

Move sequences that pass the official verifier, in the official `submission.txt` format
(`challenge_id: [moves]`, one per line; see the official Discovery Track rules).

- One file per batch, named `YYYY-MM-DD_<topic>_<author>.txt`.
- Put a comment line at the top with the author, the tool used, and how the path was found.
- Check before committing, from the repository root, with `data/official` from `code/fetch_data.sh`:

```bash
PYTHONPATH=data/official/competition/tools python3 -m verifier --manifest data/official/competition/tools/verifier/data/manifest.json --submission certificates/FILE.txt --pretty
```

Only commit files where every line returns `ok: true`, and record the file in the matching
`results/` entry with status "passed verifier".

The [rank-two policy controls](2026-11-29_rank2-policy_codex.txt) contain three locally verified paths for previously solved problems.
