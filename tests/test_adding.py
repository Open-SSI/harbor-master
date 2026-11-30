"""Adding a benchmark from any link: the agent finds its repository, the code downloads it, a duplicate is refused."""


from harbor_master.tasks import adding



def test_one_repository_is_one_benchmark_however_its_link_is_written():
    links = ["https://github.com/Example/Bench", "git@github.com:example/bench.git", "example/bench", "github.com/example/bench/tree/main"]
    assert {adding.repo_key(x) for x in links} == {"github.com/example/bench"}
