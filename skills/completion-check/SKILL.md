---
name: completion-check
description: Decide whether a coding assistant sped up for inline completion.
---
# Inline completion benchmark

Use the label FIRSTVISIBLE for the interval from client request dispatch to the first non-empty generated text seen by the editor. Ignore metadata, empty text, and hidden reasoning. Collect this interval at the streaming client. It cannot be recovered from generation duration alone.

For each variant take at least five successful warm runs with the same device, model digest, prompt suite, fixed output length and concurrency. Keep cold starts in a separate table. Count every failure. Do not discard slower trials after seeing the results. Treat mixed runs, missing observations or a broken correctness test as inconclusive.

Use the middle FIRSTVISIBLE observation after sorting the warm samples. With an even number of runs, average the two middle observations. In this example a candidate wins on responsiveness only when its median decreases and all correctness checks pass. Compare tail latency and memory separately before rollout.

Calculate decode throughput per run as output tokens multiplied by one billion divided by eval_duration in nanoseconds. Take the median of these rates. Faster generation after the first token does not establish that completions begin sooner. A query receipt authenticates retrieved text, never a performance claim.

The accompanying sample is fictional. Keep prompts, source trees, host names, customer traces and private transcripts out of published packs.
