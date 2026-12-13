# Contributing

Contributions are welcome — especially new checks, as long as each check
answers a question a triager actually asks.

Ground rules:

1. **Standard library only.** The tool must keep running anywhere Python 3.10+
   runs, with zero installation friction.
2. **Every check ships with both fixtures**: a draft that passes it and a
   draft that fails it, under `examples/` or in the test suite.
3. **No severity opinions.** The gate judges whether a draft *answers the
   questions*, never whether the underlying bug is "really" Critical. That
   judgment belongs to reproduction and measured impact.
4. Run `python3 -m unittest discover -s tests -v` before opening a pull
   request; CI runs the same suite on Python 3.10 and 3.12.

Maintainer: M Ibnu Gholawan (@RabbitnWorld) — lead maintainer; reviews and merges
all pull requests and cuts releases.
