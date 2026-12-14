import json
import sys

import pytest

from tests.runtime_cache import seed

seed()

CONTRACT = "contracts/theme_cluster.py"
ROUND = "park-feedback"

# Constructed consultation comments. Not a real consultation.
COMMENTS = [
    "The park needs more benches near the playground for parents.",
    "Please add benches by the playground, parents have nowhere to sit.",
    "More seating near the playground would help families.",
    "The street lights on the east path are broken and it is dark at night.",
    "Lighting on the east path is broken, it feels unsafe after dark.",
    "The public toilets are closed most weekends.",
    "Toilets in the park are locked on weekends, very inconvenient.",
    "Could we have a water fountain near the running track?",
]


def account_hex(account) -> str:
    if hasattr(account, "as_hex"):
        return account.as_hex.lower()
    if isinstance(account, (bytes, bytearray)):
        return "0x" + account.hex()
    return str(account).lower()


def load_module():
    for module in sys.modules.values():
        if getattr(module, "ThemeCluster", None) is not None and hasattr(module, "rand_index_bps"):
            return module
    raise RuntimeError("contract module not found")


def model_answer(clusters) -> str:
    return json.dumps({"clusters": [{"label": l, "members": m} for l, m in clusters]})


GOOD = [
    ("benches near the playground", [1, 2, 3]),
    ("east path lighting broken", [4, 5]),
    ("toilets closed on weekends", [6, 7]),
    ("water fountain near the running track", [8]),
]


def mock_model(vm, clusters=GOOD):
    vm.mock_llm(r".*THEME_CLUSTER_GROUP.*", model_answer(clusters))


def fill(contract, vm, accounts, comments=COMMENTS, round_id=ROUND, one_per_author=False):
    contract.open_round(round_id, "How should the park be improved?", 8, 7500, one_per_author)
    for i, body in enumerate(comments):
        vm.sender = accounts[i % len(accounts)]
        contract.submit_comment(round_id, body)


@pytest.fixture
def vm(direct_vm):
    direct_vm.check_pickling = True
    return direct_vm


@pytest.fixture
def accounts(direct_alice, direct_bob, direct_charlie, direct_owner):
    return [direct_alice, direct_bob, direct_charlie, direct_owner]


@pytest.fixture
def tc(vm, direct_deploy, direct_alice):
    vm.sender = direct_alice
    return direct_deploy(CONTRACT)


@pytest.fixture
def mod(tc):
    return load_module()
