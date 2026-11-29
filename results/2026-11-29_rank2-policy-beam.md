# Policy-guided rank-two AC search

Codex, 2026-11-29. The user supplied the stable AC PyTorch actor–critic and PPO implementation. The ordinary AC adaptation uses fixed rank two, a reverse goal search, and an optional quota for short presentations in each beam layer. Status is **passed the local official verifier** for the three control paths. Problem status and comparison lengths below come from the 2026-11-26 snapshot.

## CPU pilot

The pilot used PyTorch 2.8.0+cpu and seed 7. At reset, the policy sampled reversible scrambles and suffix states of three existing paths for `ac-02761`, `ac-05320`, and `ac-06530`. Each of the three demonstrations also passed the pinned official verifier. The control IDs in the table were excluded from these demonstrations. Some controls and demonstrations belong to related Miller–Schupp families.

From `code/stable_ac_gpu` the training command was

```sh
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python -m stable_ac.train --preset rtx4090 --device cpu --workers 0 --episodes 32 --hidden-dim 48 --epochs 2 --minibatch 64 --horizon 16 --depth 12 --curriculum-interval 2 --updates 28 --save-every 4 --seed 7 --checkpoint runs/pilot.pt
```

Each search used the same checkpoint, free-length bounds of 48 per relator and 64 total, and a radius-five reverse table containing 18,561 canonical states. The width-512 run used a score batch of 128 and four CPU word workers. The other runs used score batches of 64. “Expanded” counts forward parents examined. Short slots are places reserved for total freely reduced length after the policy has selected the other beam entries.

| Input | Beam | Short slots | Step limit | Expanded | Canonical moves | Official moves | Snapshot best |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ac-01586` | 256 | 0 | 48 | 11,680 | — | — | 13 |
| `ac-01586` | 256 | 64 | 48 | 1,377 | 13 | 18 | 13 |
| `ac-08495` | 128 | 32 | 48 | 1,003 | 15 | 15 | 15 |
| `ac-08491` (manifest) | 128 | 0 | 30 | 52 | 8 | 13 | 8 |
| `ac-02190` | 256 | 0 or 64 | 64 | 15,776 each | — | — | unsolved |
| `ac-02190` | 512 | 128 | 96 | 47,776 | — | — | unsolved |
| `XyxxYY XXyyyxYYY` (shortened R(4,1,3)) | 256 | 0 or 64 | 64 | 15,776 each | — | — | |
| `ac-09310` | 256 | 64 | 64 | 15,776 | — | — | unsolved |
| `XyxxYY XXyyyyxYYYY` (solved R(5,1,4) control) | 256 | 64 | 64 | 15,776 | — | — | |

An em dash records a search that ended without a path. For example, change the challenge ID in the following command to repeat the mixed-beam trial on the other frozen target. The `--words` form in the usage guide accepts the two shortened inputs.

```sh
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -m stable_ac.solve --device cpu --checkpoint runs/pilot.pt --challenge ac-02190 --beam-width 256 --length-slots 64 --max-steps 64 --goal-radius 5 --score-batch 64
```

## Ordered replay

All 1,403 target rows and 400 calibration rows matched the original ordered words in the pinned manifest. The adapter agreed with the reference implementation on all 14 moves for 300 generated word pairs. For the three successful controls the reference verifier returned `ok: true`. Two paths use five terminal moves to put the positive singletons into the required order. The published counts include those moves. [Ordered certificates](../certificates/2026-11-29_rank2-policy_codex.txt)

The 4090 settings are starting values for local testing. The pilot machine had no CUDA device. [Run the single-GPU preset](../code/stable_ac_gpu/README.md)
