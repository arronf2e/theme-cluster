# ThemeCluster

ThemeCluster is a GenLayer Intelligent Contract that consolidates many free-text submissions into deduplicated themes. A facilitator opens a consultation round on a topic, participants submit short comments while it is open, and once the round is closed anyone can ask the contract to synthesize the comments into themes.

The output is a partition of the comments: every comment belongs to exactly one theme, and each theme gets a short label and a representative comment. Typical uses are public consultations, retrospective feedback, feature requests, or bug reports that arrive as free text and need to be grouped before anyone reads them one by one.

This is an aggregation primitive over many stored submissions. It does not fetch documents, does not attest a verdict about one document, does not vote, and does not weigh comments. It only records how the comments group.

Every comment in `examples/` and in the tests is a constructed fixture. None of them comes from a real consultation.

## Studio address

Deployed on GenLayer Studio (studionet):
[`0xbDeD50EbFdAF510c24949860CE37fB58f4f586D2`](https://explorer-studio.genlayer.com/address/0xbDeD50EbFdAF510c24949860CE37fB58f4f586D2).
The deploying account is `0xEf047a1fEbD27E18CA8EF7Ab2C1f3f91B0d733a3`, a separate testnet account used for deployment, not the author's wallet. Constructor arguments were `[]`. Transaction hashes are in `deploy/address.json`.

The studionet demo used round `park-feedback-2` with the eight constructed comments in `examples/park-comments.json`. `synthesize` finalized with `MAJORITY_AGREE` and stored four themes: benches near the playground (comments 1-3), east path lighting (4-5), toilets closed on weekends (6-7), and a water fountain near the running track (8).

## Consensus

`synthesize` runs `gl.vm.run_nondet_unsafe` with a custom validator. It does not use `strict_eq`, because two honest clusterings of the same comments rarely match byte for byte: theme ids are arbitrary, and borderline comments can be grouped differently.

1. **Leader synthesis.** The leader asks the model to group the comments stored on chain. The answer is repaired into a valid partition: unknown ids, duplicates and junk are dropped, and any comment the model left out becomes its own theme. A deterministic lexical consolidation then merges themes whose members share most of their content words (overlap coefficient of stemmed content tokens at or above 0.45). This removes near-duplicate themes the model left apart, and gives every node the same deterministic second opinion about obvious merges.
2. **Labels and representatives.** A model label is kept only if at least half of its content words occur in the theme's member comments. Otherwise the contract builds a label from the most frequent content words of the members. The representative of a theme is its medoid: the member with the highest average token similarity to the other members.
3. **Validator.** Each validator re-runs the same synthesis on the stored comments. It accepts the leader only if:
   - the leader's themes form a partition of all comments (every comment exactly once, no empty theme, valid ids);
   - `theme_count`, each `size`, and each `representative` are consistent with the members;
   - every label is grounded in its member comments by the same rule as above;
   - the Rand index between the leader's partition and the validator's own partition is at least the round's `agreement_bps`.

The Rand index is the share of comment pairs that two partitions treat the same way: together in both, or apart in both. It ignores theme ids and label wording, and it penalizes both over-splitting and over-merging. With the default threshold of 7500 bps, a few borderline placements are tolerated, but a degenerate result such as one theme for everything is rejected when the validators see structure.

## State

One deployment holds many rounds.

| Field | Role |
| --- | --- |
| `owner` | Deployer. Can pause the contract. |
| `paused` | Blocks opening rounds, comments and synthesis. |
| `rounds` | Up to 32 rounds keyed by id. |
| round `facilitator` | Account that opened the round. It or the owner closes it. |
| round `max_themes` | Upper bound passed to the model as guidance (1-12). |
| round `agreement_bps` | Rand-index threshold for validator agreement (5000-10000, default 7500). |
| round `one_per_author` | When true, each address may comment once per round. |
| round `comments` | Up to 24 comments of 8-600 characters, with authors. |
| round `synthesis` | Latest accepted synthesis as JSON. Re-running replaces it and increments `synthesis_count`. |

A synthesis needs a closed round with at least 3 comments. Because comments cannot be added after closing, a synthesis is a fixed snapshot.

## Usage

Direct-mode tests, from this directory, with the pins in `requirements.txt`:

```bash
pip install -r requirements.txt
pytest -q
genvm-lint check contracts/theme_cluster.py
```

`tests/runtime_cache.py` seeds `genvm-runners-all.tar.xz` from GenVM tag `v0.3.0-rc7` under the filename genlayer-test 0.29.2 expects.

Dry-run deploy and demo. Neither broadcasts:

```bash
node deploy/deploy.mjs
node deploy/demo.mjs
```

Studio writes:

1. `open_round(round_id, topic, max_themes, agreement_bps, one_per_author)`
2. `submit_comment(round_id, body)` from each participant
3. `close_round(round_id)` by the facilitator or owner
4. `synthesize(round_id)`
5. read `get_synthesis(round_id)` and `get_comments(round_id)`

`compare_partitions(a, b)` is a public view that returns the Rand index in basis points between two assignments, so anyone can audit how close two clusterings are.

## Pinned toolchain

| Piece | Pin |
| --- | --- |
| Runner | `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6` |
| genlayer-test | 0.29.2 |
| genlayer-py | 0.16.3 |
| genvm-linter | 0.11.0 |
| pytest | 8.3.5 |
| genlayer-js | 2.2.0 (deploy helper only) |

`genvm-lint` notes that `1zr6nqk597d97kg0dyxg0shhrykx5v02zjgnyrajapy4wlqvfvwh` is newer inside the same bundle. That note is informational; the contract keeps the runner published in the current GenLayer developer docs.

## Limitations

- Lexical consolidation only merges themes that share words. Paraphrases with different vocabulary ("benches" vs "seating") are grouped only if the model groups them.
- The Rand index treats all pairs equally. With many comments, a few misplaced comments change it only slightly; with few comments, one move matters more. Rounds are capped at 24 comments.
- `max_themes` is guidance for the model, not a hard cap on the stored result.
- Labels are short descriptions, not summaries of every point in a theme.
- Sybil comments can inflate a theme. `one_per_author` limits one address, not one person.
- Re-running `synthesize` replaces the stored synthesis.
- Direct-mode tests mock the model. They are not studionet results.
- The studionet demo comments were all submitted by the deploying account with `one_per_author` set to false.

## Tests

`pytest -q` in this directory: 39 passed. `genvm-lint check contracts/theme_cluster.py`: lint passed, validation passed. See `lint.txt` and `VALIDATION.md`.
