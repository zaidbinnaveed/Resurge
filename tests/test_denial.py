import json

import pytest

from scripts.check_reader import require_denial


@pytest.mark.parametrize(
    "code,reason",
    [(401, "Unauthorized"), (201, "Created"), (500, "Forbidden"), (403, "Unknown")],
)
def test_only_actual_forbidden_counts(code, reason):
    with pytest.raises(RuntimeError):
        require_denial(
            code, json.dumps({"kind": "Status", "code": code, "reason": reason})
        )


def test_denial_independent_of_message():
    require_denial(
        403,
        json.dumps(
            {
                "kind": "Status",
                "reason": "Forbidden",
                "code": 403,
                "message": "access denied",
            }
        ),
    )
