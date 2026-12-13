# First Three

**[Play 11 rounds ↗](https://tryu-ai.github.io/first-three/#en)** · [中文体验](https://tryu-ai.github.io/first-three/#zh) · [Check your own scores](https://tryu-ai.github.io/first-three/#lab-en)

**Two real robot attempts. Watch the first three seconds. Pick the one that succeeds.** Then check how well your own scores rank like-for-like trials.

[中文](README.zh.md) · [Open locally](index.html) · [How the study works](STUDY.md) · [Scores](results/forecasts.json) · [Reuse and credits](NOTICE)

![Two robot attempts](preview.png)

## Play

Download the repository, unzip and open **index.html**. Keep the media directory beside it. No install, robot, microphone, sign-up or model download. Press Play, choose A or B, and watch both endings. Try all 11 preselected pairs and save a local scorecard. Each opening is 3 seconds at normal speed. Each remaining sequence is resampled into 5 seconds. Do not compare playback speeds. The same task and checkpoint appear on both sides, with one original success and one failure. Side and order are randomized except for the opening task.

You see video. A small classifier only sees recorded joint readings and commands. Neither your answers nor a scorecard go to a server. The quiz is a demonstration. It does not measure whether people outperform models.

## Check your own predictions

Choose **Test scores → My CSV**. Paste or open UTF-8 text with this exact header. Use only anonymous, non-confidential labels. The minimum class count defaults to five per group. Change it to one for this toy example.

```csv
task,policy,success,score
Drawer,P,1,0.85
Drawer,P,0,0.85
Cabinet,P,1,0.25
Cabinet,P,0,0.25
```

One attempted run per row. Set success to 1 or 0. A larger finite score must mean greater predicted success. Group by task and policy or substitute two meaningful context labels. No quoted CSV fields, embedded commas or thousands separators. The interface reads at most 50,000 rows and files up to 4 MB. It processes data locally, with no cloud ingestion. Summary exports omit labels and row-level scores. The page does not establish that your data is complete, independent or free of leakage.

## A benchmark can answer two different questions

In the interleaved split, on the **same 1,844 eligible attempts**, the same scores yield pooled AUC **0.734** and average within-task-and-policy-family AUC **0.554**. Just 12,777 of 775,008 positive-negative pairs share both labels. Weighting those groups by their pair counts gives **0.586**. Changing the aggregation also changes the question.

The primary experiment excludes each entire task from training. Matched AUC is **0.555**, compared with **0.526** from one frame. Excluding both the task and the policy family brings it to **0.524**. This falls short of the [local plan](protocol.md). These scores do not support using this classifier for intervention. There are no failure onset labels, no claim that an error was caught before it happened, and no robot control.

- Use `#zh` or `#en` to choose a language, `#lab-zh` or `#lab-en` for the score checker.
- [Rebuild, repeat, and inspect the limitations](STUDY.md). The [independent Python check](src/rescore.py) only needs the standard library. The browser implements a separate checker.
- To report a discrepancy, share a minimal synthetic example, expected aggregation and observed value. Please do not post private logs, identities, customer environments or proprietary video.

Footage and outcomes come from the [ArmnetBench v0.1 public release](https://arxiv.org/abs/2611.03168). Clips were trimmed, resized and re-encoded. Independent work. [License](LICENSE) · [Source snapshots and modifications](NOTICE).

## Feedback

Which comparison would your own evaluation need? Report a public example in an issue. Keep raw trials, names and private metrics out of the issue. [Project issues](https://github.com/tryu-ai/first-three/issues)
