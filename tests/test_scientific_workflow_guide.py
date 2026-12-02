from harbor_master import skills


def test_derived_scientific_workflow_guide_is_available_without_changing_index_protocol():
    guide = skills.load("guides/adapt/derive-scientific-workflow")

    assert "$benchmark" in guide.prompt
    assert "$layout" in guide.prompt
    assert "native agent task count is zero" in guide.system
    assert "guides/adapt/derive-scientific-workflow.md" not in skills.names()
