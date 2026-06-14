"""Command line entrypoint for ``python -m turinglab``."""

from .tm_engine import main


if __name__ == "__main__":
    raise SystemExit(main())
