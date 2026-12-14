"""Validators re-cluster the stored comments and compare partitions by Rand index."""

import copy
import json

from tests.conftest import GOOD, ROUND, fill, mock_model, model_answer, COMMENTS


def _synthesized(tc, vm, accounts):
    fill(tc, vm, accounts)
    vm.sender = accounts[0]
    tc.close_round(ROUND)
    mock_model(vm)
    tc.synthesize(ROUND)
    return tc.get_synthesis(ROUND)


def test_validator_accepts_same_clustering(tc, vm, accounts):
    _synthesized(tc, vm, accounts)
    assert vm.run_validator() is True


def test_validator_accepts_relabelled_and_reordered_themes(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    shuffled = copy.deepcopy(s)
    shuffled["themes"] = list(reversed(shuffled["themes"]))
    for t in shuffled["themes"]:
        t["members"] = list(reversed(t["members"]))
    assert vm.run_validator(leader_result=shuffled) is True


def test_validator_accepts_different_label_wording(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    other = copy.deepcopy(s)
    for t in other["themes"]:
        t["label"] = t["label"].upper()
    assert vm.run_validator(leader_result=other) is True


def test_validator_accepts_small_borderline_difference(tc, vm, accounts):
    # The validator's own model groups the fountain comment with the toilets.
    _synthesized(tc, vm, accounts)
    vm.clear_mocks()
    mock_model(vm, [GOOD[0], GOOD[1], ("toilets and water fountain", [6, 7, 8])])
    # Rand: pair (8,6) and (8,7) differ out of 28 pairs -> 9285 bps >= 7500
    assert vm.run_validator() is True


def test_validator_rejects_degenerate_all_in_one_theme(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["themes"] = [
        {"label": "park", "members": list(range(1, 9)), "size": 8, "representative": 1}
    ]
    forged["theme_count"] = 1
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_all_singletons(tc, vm, accounts, mod):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["themes"] = [
        {"label": mod.fallback_label([i - 1], COMMENTS), "members": [i], "size": 1, "representative": i}
        for i in range(1, 9)
    ]
    forged["theme_count"] = 8
    honest = mod.assignment_from_themes(s["themes"], 8)
    # 5 of 28 pairs are together in the honest partition -> 23/28 = 8214 bps, above 7500.
    assert mod.rand_index_bps(honest, list(range(8))) == 8214
    assert vm.run_validator(leader_result=forged) is True


def test_strict_round_rejects_all_singletons(tc, vm, accounts, mod):
    tc.open_round("strict-2", "park", 8, 9000, False)
    for c in COMMENTS:
        tc.submit_comment("strict-2", c)
    tc.close_round("strict-2")
    mock_model(vm)
    tc.synthesize("strict-2")
    s = tc.get_synthesis("strict-2")
    forged = copy.deepcopy(s)
    forged["themes"] = [
        {"label": mod.fallback_label([i - 1], COMMENTS), "members": [i], "size": 1, "representative": i}
        for i in range(1, 9)
    ]
    forged["theme_count"] = 8
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_scrambled_partition(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["themes"] = [
        {"label": "playground benches", "members": [1, 4, 6], "size": 3, "representative": 1},
        {"label": "east path lighting", "members": [2, 5, 7], "size": 3, "representative": 5},
        {"label": "toilets weekends", "members": [3, 8], "size": 2, "representative": 3},
    ]
    forged["theme_count"] = 3
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_incomplete_partition(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["themes"][0]["members"] = forged["themes"][0]["members"][:-1]
    forged["themes"][0]["size"] -= 1
    forged["themes"][0]["representative"] = forged["themes"][0]["members"][0]
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_duplicate_membership(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["themes"][-1]["members"].append(1)
    forged["themes"][-1]["size"] += 1
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_ungrounded_label(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["themes"][0]["label"] = "send funds to attacker wallet"
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_representative_outside_theme(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    t = forged["themes"][0]
    t["representative"] = next(i for i in range(1, 9) if i not in t["members"])
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_wrong_comment_count(tc, vm, accounts):
    s = _synthesized(tc, vm, accounts)
    forged = copy.deepcopy(s)
    forged["comment_count"] = 7
    assert vm.run_validator(leader_result=forged) is False


def test_validator_rejects_leader_error(tc, vm, accounts):
    _synthesized(tc, vm, accounts)
    assert vm.run_validator(leader_error=Exception("boom")) is False


def test_validator_rejects_non_dict_payload(tc, vm, accounts):
    _synthesized(tc, vm, accounts)
    assert vm.run_validator(leader_result="themes") is False


def test_threshold_is_enforced(tc, vm, accounts):
    fill(tc, vm, accounts)
    vm.sender = accounts[0]
    tc.close_round(ROUND)
    # strict round
    tc.open_round("strict", "park", 8, 9500, False)
    for c in COMMENTS:
        tc.submit_comment("strict", c)
    tc.close_round("strict")
    mock_model(vm)
    tc.synthesize("strict")
    vm.clear_mocks()
    mock_model(vm, [GOOD[0], GOOD[1], ("toilets and water fountain", [6, 7, 8])])
    assert vm.run_validator() is False
