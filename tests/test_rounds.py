"""Round lifecycle, authorization and input checks."""

from tests.conftest import COMMENTS, CONTRACT, ROUND, account_hex, fill


def test_owner_is_deployer(tc, direct_alice):
    assert tc.config()["owner"].lower() == account_hex(direct_alice)
    assert tc.config()["rounds"] == 0


def test_open_round_records_settings(tc):
    tc.open_round(ROUND, "How should the park be improved?", 6, 8000, True)
    r = tc.get_round(ROUND)
    assert r["max_themes"] == 6
    assert r["agreement_bps"] == 8000
    assert r["closed"] is False
    assert tc.list_rounds() == [ROUND]


def test_duplicate_and_bad_round_ids_revert(tc, vm):
    tc.open_round(ROUND, "topic")
    with vm.expect_revert("round already exists"):
        tc.open_round(ROUND, "topic")
    with vm.expect_revert("round_id must be"):
        tc.open_round("Bad Id", "topic")


def test_settings_bounds(tc, vm):
    with vm.expect_revert("max_themes"):
        tc.open_round("a-round", "topic", 0)
    with vm.expect_revert("agreement_bps"):
        tc.open_round("b-round", "topic", 8, 4000)
    with vm.expect_revert("topic must be"):
        tc.open_round("c-round", "   ")


def test_one_comment_per_author(tc, vm, direct_bob):
    tc.open_round(ROUND, "topic", 8, 7500, True)
    vm.sender = direct_bob
    assert tc.submit_comment(ROUND, COMMENTS[0]) == 1
    with vm.expect_revert("one comment per author"):
        tc.submit_comment(ROUND, COMMENTS[1])


def test_multiple_comments_allowed_when_configured(tc, vm, direct_bob):
    tc.open_round(ROUND, "topic", 8, 7500, False)
    vm.sender = direct_bob
    tc.submit_comment(ROUND, COMMENTS[0])
    assert tc.submit_comment(ROUND, COMMENTS[1]) == 2


def test_comment_length_bounds(tc, vm):
    tc.open_round(ROUND, "topic")
    with vm.expect_revert("comment must be"):
        tc.submit_comment(ROUND, "short")
    with vm.expect_revert("comment must be"):
        tc.submit_comment(ROUND, "x" * 601)


def test_comment_cap(tc, vm):
    tc.open_round(ROUND, "topic", 8, 7500, False)
    for i in range(24):
        tc.submit_comment(ROUND, f"comment number {i} about the park benches")
    with vm.expect_revert("comment cap reached"):
        tc.submit_comment(ROUND, "one comment too many for this round")


def test_only_facilitator_or_owner_closes(tc, vm, direct_bob, direct_charlie):
    vm.sender = direct_bob
    tc.open_round(ROUND, "topic")
    vm.sender = direct_charlie
    with vm.expect_revert("not the facilitator"):
        tc.close_round(ROUND)
    vm.sender = direct_bob
    tc.close_round(ROUND)
    assert tc.get_round(ROUND)["closed"] is True
    with vm.expect_revert("already closed"):
        tc.close_round(ROUND)


def test_no_comments_after_close(tc, vm):
    tc.open_round(ROUND, "topic")
    tc.close_round(ROUND)
    with vm.expect_revert("round is closed"):
        tc.submit_comment(ROUND, COMMENTS[0])


def test_synthesize_requires_closed_round_and_three_comments(tc, vm, accounts):
    fill(tc, vm, accounts, COMMENTS[:2])
    vm.sender = accounts[0]
    with vm.expect_revert("close the round"):
        tc.synthesize(ROUND)
    tc.close_round(ROUND)
    with vm.expect_revert("at least 3 comments"):
        tc.synthesize(ROUND)


def test_pause_blocks_rounds_and_comments(tc, vm, direct_bob):
    tc.set_paused(True)
    with vm.expect_revert("paused"):
        tc.open_round(ROUND, "topic")
    tc.set_paused(False)
    tc.open_round(ROUND, "topic")
    tc.set_paused(True)
    with vm.expect_revert("paused"):
        tc.submit_comment(ROUND, COMMENTS[0])
    vm.sender = direct_bob
    with vm.expect_revert("not the owner"):
        tc.set_paused(False)


def test_unknown_round(tc, vm):
    with vm.expect_revert("unknown round"):
        tc.get_round("nope")
