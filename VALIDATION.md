# Validation

Checked 2026-12-14 (Asia/Shanghai). Direct-mode tests mock the model; they are not studionet results.

```text
pytest -q
39 passed in 0.75s
```

```text
genvm-lint check contracts/theme_cluster.py
✓ Lint passed (3 checks)
✓ Validation passed
  Contract: ThemeCluster
  Methods: 11 (6 view, 5 write)
```

`node deploy/deploy.mjs` and `node deploy/demo.mjs` are dry runs and do not broadcast.

## Studionet

Address: `0xbDeD50EbFdAF510c24949860CE37fB58f4f586D2` (https://explorer-studio.genlayer.com/address/0xbDeD50EbFdAF510c24949860CE37fB58f4f586D2)

- deploy: `0x6a65fc1a2166a30de77fe2552230061b582b365d9f1e9f97b608a534213f87ee` FINALIZED MAJORITY_AGREE

- open_round: `0xc132a090ea4b01a9ad34ba0cde0ddbe5a7722500508a8860566bf5e6e21bd032` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0xc0e8488213a7492c455756df8a04547c8e5c35150c588973dfe556c8ec8951c6` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0xda29b02b5d9e685e017e398a074fd11d709b122a837da0340d4a3eedaa6cf64a` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0xfcb8e54a0435d239a40e6c3cd2db5ed6c605084cfa6e60d0712564c0409a46d9` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0x03a5360a2e31a710d04580e8010bcf70acb377cecd2942d4ac015b92c35a7f7a` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0xdb64cfb9cf37a403f7f189bafddf013579dbdbe195e6988f51400f040908258e` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0x4972d3e48f7685b4dea8aa70122fc1b4f0968c4df14e8f38d364edf64b360528` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0x8c506f3802943c9419d64de4ffa11fe044f56b092f244395075c495e7c2490ba` FINALIZED MAJORITY_AGREE, execution SUCCESS
- submit_comment: `0xfaa3b3330a6364f033b5c6387e5689e2669b165f0f20b7f1f7225eab709a822c` FINALIZED MAJORITY_AGREE, execution SUCCESS
- close_round: `0x9505daec5e83edeeaf86646632d83ec4e4e83f8ab441f9cc162a84db301bbb41` FINALIZED MAJORITY_AGREE, execution SUCCESS
- synthesize: `0xfb3fc041c74adfde70f479073dc64663778363dc6f1983dc9cd3bfbea3d6cf0f` FINALIZED MAJORITY_AGREE, execution SUCCESS

Filled after the studionet deployment and demo writes. An earlier round id 'park-feedback' was opened and closed with no comments because of an operator scripting error; it is unused.
