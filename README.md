# Does faster decoding help inline completion?

A coding agent can finish more tokens per second and still make its user wait longer to see code. This Lane 3 example for [Knolo #294](https://github.com/HiveForensics-AI/knolo-core/issues/294) gives a reviewer a pinned decision rule, a replayable query and a small counterexample.

All ten samples are synthetic. Arm B generates 40 tokens/s versus 32 for A, yet median time to first visible text rises from 400 to 500 ms. Keep A for this example. The receipt attests to retrieval of the rule. It makes no claim about a particular GPU.

## Try the example

With Python 3.10+ in this directory, run the following.

```sh
python -B compare.py
python -B test_compare.py
```

The calculation uses the [Ollama duration fields](https://docs.ollama.com/api/usage) and a separate client timer. The JSON schema is illustrated in trials.json. Do not upload real prompts or private traces. The comparator checks matching profile labels supplied by the caller. It does not independently verify the device or the labels. A missing first timestamp, different output lengths, cold trials or failed checks prevent a recommendation. Five trials illustrate the rule and do not establish significance.

## Verify the evidence

The included V5 image was built with @knolo/box 0.1.2 from the skills folder only. No transcripts, memory, inference server or customer content were used. The box reader can query and read chunks. The local MCP search for FIRSTVISIBLE returned one hit. See [the source rule](skills/completion-check/SKILL.md), [the receipt](query.receipt.json), [verification](verify.json) and [citation](cite.json).

* sha256 `a441ccbf6eac6c0d50a6b510f9f42a2f6fbafe8ae5bd83cf49b75a6df854b0db`
* stateRoot `sha256-b42395b810f333cd7f57aa3294a1157d95b862e2aa8f67efba64ce2ec56d0302`

For a clean checkout, install the dependencies once using Node 24 and npm. Skip installation when the local audit runtime is present. Replay runs offline.

```sh
npm install --ignore-scripts --no-fund --no-audit --no-save @knolo/cli@6.2.11 @knolo/core@6.2.5 @knolo/tools@0.2.3 @knolo/exchange@0.1.1 @knolo/mcp@0.2.4 @modelcontextprotocol/server@2.3.1 @modelcontextprotocol/core@2.3.1 zod@4.2.0
python -B replay.py --search
```

The script verifies the stored receipt, checks that changing one image byte breaks verification, then launches the local stdio server, queries it, exports the result and verifies and cites the fresh bundle. New receipt IDs and timestamps are expected. It does not publish anything. For just the stored bundle with an installed CLI, use the following.

```sh
knolo receipt verify query.receipt.json --pack skills.v5
knolo receipt cite query.receipt.json --pack skills.v5
```

The public query uses a synthetic caller. The same public example can be rebuilt using [the box build guide](https://github.com/HiveForensics-AI/knolo-core/blob/0e19a4cf0b2b599e36696ced5a020da26dddf029/docs/guides/pack-share-mount.md) with only the supplied skills directory and an empty managed-skills directory. A new build can change the pin. Verify the shipped bytes against the shipped receipt.

This pack and original example code are licensed under [Apache-2.0](LICENSE). Codex assisted in writing the rule, example and tests.
