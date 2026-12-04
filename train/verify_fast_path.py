#!/usr/bin/env python3
"""Quick import check for Qwen3.5 GDN fast path."""
from __future__ import annotations

import sys


def main() -> int:
    import causal_conv1d
    from causal_conv1d import causal_conv1d_fn, causal_conv1d_update  # noqa: F401
    from fla.ops.gated_delta_rule import chunk_gated_delta_rule  # noqa: F401

    print("causal_conv1d", getattr(causal_conv1d, "__version__", "ok"))
    print("GDN chunk_gated_delta_rule OK")
    print("FAST_PATH_OK")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as e:
        print("FAST_PATH_FAIL", e, file=sys.stderr)
        raise SystemExit(1)
