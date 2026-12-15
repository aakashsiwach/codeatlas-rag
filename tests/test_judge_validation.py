from codeatlas.eval.judge import judge_answer
from codeatlas.llm import LLMResponse, LLMUsage


class FixedJudge:
    def __init__(self, text: str, stop_reason: str = "end_turn"):
        self.text = text
        self.stop_reason = stop_reason

    def complete(self, *_args, **_kwargs):
        return LLMResponse(
            text=self.text,
            usage=LLMUsage(input_tokens=12, output_tokens=8),
            stop_reason=self.stop_reason,
        )


def score(verdict: str, stop_reason: str = "end_turn"):
    return judge_answer(FixedJudge(verdict, stop_reason), "What does this do?", "It returns a value.", [])


def test_judge_accepts_valid_counts_and_boolean_correctness():
    result = score('{"claims": 4, "supported": 3, "correct": true}')

    assert result["faithfulness"] == 0.75
    assert result["correct"] is True
    assert result["judge_error"] is None


def test_zero_claims_are_not_reported_as_perfect_faithfulness():
    result = score('{"claims": 0, "supported": 0, "correct": null}')

    assert result["faithfulness"] is None
    assert result["judge_error"] is None


def test_judge_rejects_negative_or_impossible_claim_counts():
    for verdict in (
        '{"claims": -1, "supported": 0, "correct": false}',
        '{"claims": 2, "supported": 3, "correct": false}',
        '{"claims": 2, "supported": -1, "correct": false}',
        '{"claims": true, "supported": 1, "correct": false}',
    ):
        result = score(verdict)
        assert result["faithfulness"] is None
        assert result["correct"] is None
        assert result["judge_error"] == "judge_unparseable"


def test_judge_rejects_non_boolean_correctness():
    result = score('{"claims": 1, "supported": 1, "correct": "yes"}')

    assert result["faithfulness"] is None
    assert result["correct"] is None
    assert result["judge_error"] == "judge_unparseable"


def test_truncated_judge_output_never_becomes_a_score():
    result = score('{"claims": 1, "supported": 1, "correct": true}', "max_tokens")

    assert result["faithfulness"] is None
    assert result["correct"] is None
    assert result["judge_error"] == "judge_truncated"
