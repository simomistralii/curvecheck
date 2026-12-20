# curvecheck

Curve forensics for elliptic curves. For each curve it answers three questions with the
working shown:

1. **Do the parameters follow from the documented seed?** Re-derive them with the published
   SHA-1 procedure and compare against the constants the standard prints.
2. **Does the curve meet the criteria that make a discrete-log curve safe to implement?**
   Prime field, prime-order subgroup, Pollard's rho cost, embedding degree, twist security,
   CM discriminant, rigidity, ladder-friendliness, complete formulas, indistinguishability.
3. **What should a reader conclude?** A verdict in plain words, per curve, with what the lab
   did not check listed beside it.

Six curves: NIST P-256, P-384 and P-521, secp256k1, Curve25519 and Ed25519.

## Why this exists

In December 2026 a post went around claiming that an NSA backdoor in the NIST P-521 curve was
"confirmed", that it went back to 1997, and that P-curve cryptography was therefore unsafe. It
arrived as screenshots of terminal output, with no paper and no attack.

A claim like that is not settled by opinion, and it is not settled by dismissing the person who
made it. It is settled by arithmetic, which anyone can repeat: either the published coefficients
come out of the published seed, or they do not; either the embedding degree is small, or it is
not; either the twist has a large prime factor, or it does not.

So this lab does what SafeCurves did, on the curves the post names, and publishes the working.
It also checks the post's *other* claims, the ones about defects in FIPS 186-5 and SP 800-186,
because several of those are true — and separating the true errata from the unsupported backdoor
claim is the whole point. See [`docs/p521-claim.md`](docs/p521-claim.md) and
[`docs/standards-errata.md`](docs/standards-errata.md).

**This is a defensive evaluation in the tradition of SafeCurves.** It computes what can be
computed, cites what cannot, and says which is which. Nothing here breaks a curve, and nothing
here proves one safe.

## What it finds

| curve | field | eqn | base | rho | mov | disc | rigid | ladder | twist | compl | ind | anom | super |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P-256 | pass | pass | pass | pass | pass | pass | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass |
| P-384 | pass | pass | pass | pass | pass | pass | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass |
| P-521 | pass | pass | pass | pass | pass | part | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass |
| secp256k1 | pass | pass | pass | pass | pass | **FAIL** | pass | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass |
| Curve25519 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| Ed25519 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass |

Read the failures as what they are. The NIST curves fail *rigidity* — their coefficients come
from an unexplained 160-bit seed, which this lab reproduces but cannot show was chosen honestly —
and they fail *ladder* and *completeness*, which are properties of the short-Weierstrass shape.
secp256k1 fails the discriminant check because its CM discriminant is -3, which is what gives it
the GLV speedup. Not one of those is a backdoor, and every one of them is a reason to prefer
Curve25519 for a new protocol rather than a reason to call P-521 broken.

## Install and run

```
pip install curvecheck
curvecheck report                 # the whole evaluation
curvecheck curve P-521            # one curve, in full
curvecheck seed P-521             # the seed derivation, step by step
curvecheck cost P-521             # what the best known attack costs
curvecheck claim                  # the P-521 claim, statement by statement
curvecheck errata                 # the cited standard defects, checked
curvecheck bound P-521            # what an m-outcome observation can reveal
curvecheck selftest               # published answers, checked offline
curvecheck sources                # every cited source, with its URL
```

Or from a checkout, with no install:

```
python -m curvecheck report
```

Everything is offline, has no dependencies outside the standard library, and takes about a
second.

## Reproducible by construction

- `curvecheck selftest` checks 34 published answers from inside the package: the SHA-1
  derivation against the `c` values FIPS 186-4 prints for all five NIST prime curves, `b^2 c = -27`
  for the three in scope, `n * G = O` for all six, the rho costs SafeCurves publishes, the cited
  embedding degrees, the P-521 twist factorization, and a small-curve ladder cross-check.
- `curvecheck report` is deterministic: CI generates it twice and compares the bytes.
- `docs/sources.md` and `docs/results.md` are generated from the code
  (`python tools/generate_docs.py`), and CI fails if they are stale.
- The test suite runs the package's own numbers against published values, and the errata
  reproductions against the standards' own procedures.

## What this lab does not do

- **It does not break anything.** No key is recovered at any real size, and the cost model says
  why: 2^128 to 2^260 group operations.
- **It does not audit implementations.** Timing, fault and side-channel behaviour of a library
  is outside it — and that is where real ECC breaks. The one documented P-521 vulnerability in
  circulation, PuTTY's nonce bias (CVE-2024-31497), is included as an implementation flaw, not a
  curve property.
- **It does not recompute group orders by point counting** at these sizes. It checks the
  published order against Hasse's bound, the base point's order, and primality.
- **It does not prove the seed's author honest.** It proves the coefficients follow from the
  seed. Nothing can prove the seed was not chosen from many.
- **It says nothing about post-quantum security.** Shor's algorithm breaks all six, and that is
  a property of the problem, not of any parameter set.

## Layout

```
src/curvecheck/
  field.py       arithmetic in a prime field, primality, square roots, factoring
  points.py      short Weierstrass, Montgomery and Edwards point arithmetic
  curves.py      the six curves, every constant traced to a standard
  seed.py        the X9.62 seed procedure, and whether the coefficients follow from it
  ecdlp.py       the cost of the best known attack (the model from ecdlp-lab)
  criteria.py    the SafeCurves criteria, computed or cited, per curve
  verdict.py     one curve's verdict, in plain words
  report.py      the whole report, text and JSON
  claims.py      the P-521 claim, statement by statement
  standards.py   the cited defects in FIPS 186-5 and SP 800-186, checked
  bounds.py      what an m-outcome observation can reveal, and what it buys
  sources.py     every cited source, with its URL and its use
  selftest.py    published answers, checked offline
  cli.py         the command line
docs/            methodology, criteria, the seed procedure, the claim, the errata, sources
tools/           the docs generator
```

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). The short version: every number in the report must
either be computed in the package or cited with a URL, and the selftest must pass.

## Licence

MIT. The cost model in `ecdlp.py` is adapted from
[ecdlp-lab](https://github.com/simomistralii/ecdlp-lab) by the same author, so the two labs
agree about what an attack costs.
