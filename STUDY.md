# What should an early score be compared against?

We test a deliberately modest motion-only baseline. A high score ranks an attempt as more likely to finish cleanly. AUC measures the fraction of success–other pairs in the right order, with ties counting half. It is independent of a particular decision threshold. It does not indicate how many failures could be prevented.

The [plan](protocol.md) was hashed locally after exploring the episode metadata in an earlier project and before inspecting action and state arrays or fitting these predictors. It was not externally registered. Labels, task mix and minimum episode lengths were known. The same-row comparison and cross-group decomposition below are additional diagnostics.

## Pairs, not just one number

Use 3,118 real policy attempts and exclude 600 human demonstrations from [ArmnetBench v0.1](https://arxiv.org/abs/2611.03168). The task set spans single-arm and dual-arm SO-101 setups. Strict completion is positive (724). Failures (2,288) and suboptimal completions (106) are negative. There are 12 tasks, 7 policy families and multiple training checkpoints. The primary comparison needs five or more examples of each class per task and family. This leaves 51 of 84 cells, 1,844 trials and 11 tasks with at least one eligible cell. The screen drops some easy and hard tasks. Every table entry below uses the same labels.

| Scoring procedure | Pooled across all 3,118 | Pooled on 1,844 eligible | Pair-weighted within | Equal vote per eligible cell |
|---|---:|---:|---:|---:|
| Interleaved, 3 s | .8170 | .7337 | .5856 | .5544 |
| Held-out task, first frame | .5420 | .6019 | .5523 | .5259 |
| Held-out task, 1 s | .5133 | .5747 | .5260 | .5172 |
| **Held-out task, 3 s** | **.5068** | **.5705** | **.5627** | **.5546** |
| Family prior, held-out task | .5932 | .5862 | .5000 | .5000 |
| Held-out family, 3 s | .6270 | .5934 | .5664 | .5412 |
| Both held out, 3 s | .4216 | .4792 | .5258 | .5245 |

The interleaved split puts every fifth archived episode in the same fold within each task and policy family. Out of the 775,008 positive–negative pairs among eligible rows, just 12,777 share both labels. Across-group AUC is .7362. Pair-weighted within-group AUC is .5856. Giving each cell equal weight yields .5544. The first two scores combine in proportion to the two pair counts to yield .7337. Different rows, different scoring questions and different splits are separate changes.

Pool scores from different fitted models with caution. Different baselines or score scales may affect cross-fold ordering. Conversely, a system that only needs to allocate a limited review budget across work types might actually want a mixed score. Match the measure to the decision. The calculator cannot fix train–test leakage.

The primary motion result fell short of the plan. Relative to the initial frame, gains average .0288 AUC and occur in 7 of 11 eligible tasks. Dropping suboptimal outcomes at evaluation and reapplying eligibility gives .5491 on 1,745 trials. Including every cell with both classes gives .5583 across 71 cells. Five within-cell label permutations in training give .5049–.5195, each evaluated against the original labels. A bootstrap over the 11 contributing tasks with fixed fitted scores yields a 2.5–97.5 percentile range .5240–.5917. Omitting one task from the score aggregation gives .5421–.5612. These are descriptive sensitivity checks. Repeated pairs, correlated checkpoints, related hardware, shared training episodes and convenience sampling do not permit a population guarantee.

## What the model can see

At 20 Hz, the first 60 frames are below the shortest eligible episode length of 85. Only joint positions, commands, their differences and summaries through frame 59 enter the three-second trees. The family prior is a separate identity-only control. Never feed in duration, rewards, terminal markers, slice offsets, task, family or images. We checked continuous frame indices and finite inputs. Each arm contributes six joints. Compute features per arm and average corresponding features in bimanual trials. [Features](src/features.py) · [Folds and controls](src/study.py).

No error-onset annotation is available. A mistake could be visible before frame 60. Successful releases may be trimmed at the end. A task-family cell may mix checkpoints or sessions. The separate quiz requires the very same checkpoint and video container for each pair. A player can see scene or object details that the numerical model cannot. The model choice shown uses the held-out task forecast, never the interleaved one. The quiz is non-representative. Its 11 pairs were randomly selected within tasks before inspecting any predictions using seed 20261214. The cable-insertion task has no strict positives. Each ending includes both the first remaining frame and the last recorded frame in 100 displayed frames.

This study tests neither state-of-the-art predictors nor autonomous intervention. Related approaches include [SAFE](https://arxiv.org/abs/2506.09937), [ActProbe](https://arxiv.org/abs/2606.08508), [TRACE](https://arxiv.org/abs/2612.06941) and [streaming monitors](https://arxiv.org/abs/2611.11688). Their inputs, settings and targets differ. Do not compare raw numbers.

## Reproduce

In a fresh checkout with Python 3.11 or later, use the following offline checks. The browser test needs Playwright and Chrome. The simple numerical tests require Node. We tested Python 3.14.6, Node 26, Playwright 1.66.0 and FFmpeg 8.1.

```sh
python3 src/rescore.py
python3 src/build.py
node tests/test.cjs
python3 tests/site.py --real
```

To refit on CPU, use an isolated environment. Install the locked numerical dependencies, with Python 3.14 recommended for the listed versions. The public numeric data download is approximately 100 MB. No pretrained checkpoint, camera or token is required. The default fit writes results under results. Use a different path to compare. Last-digit variations from floating-point or library differences are expected.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python src/fetch.py .data/numbers --download
python src/study.py .data/numbers --out .data/repeat
```

Optional reconstruction of the licensed quiz. Fetch only the 11 overhead videos used here, about 2.08 GB, and verify their SHA-256 hashes. FFmpeg and FFprobe must be available, with AV1 decoding and H.264 encoding. src/credit.png is a typeset provenance label and can be rebuilt via src/credit.py if Playwright and Chrome are installed. Encoded bytes may vary. Preserve attribution when sharing edited excerpts. For selections and contents check [media/manifest.json](media/manifest.json), [camera source versions](src/cameras.json) and [NOTICE](NOTICE).

```sh
python src/pick.py .data/numbers .data/selection.json
python src/videos.py .data/cameras --download
python src/clips.py .data/selection.json .data/cameras .data/clips
```
