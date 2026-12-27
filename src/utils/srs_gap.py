"""An error type for known differences between the SRS and the app."""


class SrsGapError(AssertionError):
    """Raise this when the app differs from the SRS in a way we already know (possible defect or SRS gap).

    Mark the test with:

        @pytest.mark.xfail(raises=SrsGapError, strict=True, reason="...")

    - This error is then reported as "xfailed" (expected failure).
    - Any other error, such as "Too many requests", is still a real failure.
    - If the app is fixed, the test fails too, so we know that the mark can be removed.
    """
