"""Two contributors, two clones of one index: a benchmark is curated by one person at a time, and nobody runs a task twice."""
import subprocess

import pytest

from harbor_master import ledger, tasks
from harbor_master.core import config as config_mod
from harbor_master.core import identity
from harbor_master.engine import Session

from conftest import make_benchmark, write_index

BENCH = "demo-bench"


@pytest.fixture
def world(tmp_path, monkeypatch):
    """An index that Alice owns and shares through a bare repository, which Bob joins. A way to act as either."""
    remote = tmp_path / "shared-index.git"
    subprocess.run(["git", "init", "--quiet", "--bare", "-b", "main", str(remote)], check=True)
    bench = make_benchmark(tmp_path / "fake", "demo-bench", 24)
    people: dict[str, dict] = {}

    def act_as(name: str) -> dict:
        monkeypatch.setenv("HM_CONFIG_DIR", str(tmp_path / f"config-{name}"))
        if name not in people:
            who = identity.create(name.title(), "Some University", f"{name}@example.org", name)
            people[name] = {"ident": who, "ws": tmp_path / f"ws-{name}"}
        return people[name]

    alice, bob = act_as("alice"), act_as("bob")
    listed = [{"name": p["ident"].name, "github": p["ident"].github, "key": p["ident"].public_key,
               **({"role": "owner"} if name == "alice" else {})} for name, p in people.items()]
    cfg = config_mod.Config()
    cfg.select.require_brief = cfg.select.require_signoff = False
    cfg.select.top_k, cfg.select.max_fraction = 20, 1.0
    act_as("alice")
    write_index(alice["ws"], cfg, listed)
    start = ledger.Sync(alice["ws"], alice["ident"].name, "alice")
    start.define("start the index")
    start.connect(str(remote))
    act_as("bob")
    ledger.Sync.clone(str(remote), bob["ws"], bob["ident"].name, "bob")
    for p in people.values():
        tasks.register(p["ws"], BENCH, bench)

    def session(name: str, run_id: str) -> Session:
        p = act_as(name)
        return Session(p["ws"], config_mod.load(p["ws"]), p["ident"], tasks.read_registry(p["ws"]), simulate=True, as_real=True,
                       speed=0, no_input=True, run_id=run_id)

    return session, act_as


async def test_the_accepted_list_is_shared_and_a_pull_never_deletes_it(world):
    session, act_as = world
    alice = session("alice", "a1")
    await alice.run()
    ws = act_as("alice")["ws"]
    tracked = subprocess.run(["git", "ls-files", "index.toml"], cwd=ws, capture_output=True, text=True).stdout.strip()
    assert tracked == "index.toml"                                  # committed with the records, not left on one machine
    ledger.Sync(ws, "Alice", "alice").pull()
    assert (ws / "index.toml").exists()                             # a pull keeps it
    bob_ws = act_as("bob")["ws"]
    ledger.Sync(bob_ws, "Bob", "bob").pull()
    assert (bob_ws / "index.toml").read_text() == (ws / "index.toml").read_text()      # and everyone has the same list
