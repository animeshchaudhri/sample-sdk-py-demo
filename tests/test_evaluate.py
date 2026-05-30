import evalkit


def test_tool_f1_perfect():
    scores = evalkit.evaluate(
        output="ok",
        expected_tools=["a", "b"],
        tool_calls=[{"name": "a"}, {"name": "b"}],
    )
    assert scores["tool_f1"] == 1.0


def test_response_match_partial():
    scores = evalkit.evaluate(
        output="this contains AWS only",
        constraints={"required_terms": ["AWS", "Azure"]},
    )
    assert scores["response_match"] == 0.5


def test_tool_trajectory_subset():
    scores = evalkit.evaluate(
        output="x",
        expected_tools=["a", "b", "c"],
        tool_calls=[{"name": "a"}, {"name": "c"}],
    )
    assert 0.0 < scores["tool_trajectory"] <= 1.0


def test_contextual_recall():
    scores = evalkit.evaluate(
        output="x",
        retrieved_context=["doc1", "doc2"],
        expected_context=["doc1", "doc2", "doc3"],
    )
    assert scores["contextual_recall"] == 2 / 3
