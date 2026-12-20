# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-20

First release.

### Added

- Six curves: NIST P-256, P-384, P-521, secp256k1, Curve25519, Ed25519, with every constant
  traced to the standard that publishes it.
- Seed rigidity: the ANSI X9.62 SHA-1 derivation, implemented from the procedure and checked
  against the `c` values FIPS 186-4 prints for all five NIST prime curves, including P-192 and
  P-224 as extra vectors. Reports whether the published coefficients follow from the published
  seed, both roots of `b^2 = -27/c`, and which root the standard published.
- Thirteen criteria per curve: prime field, non-singular equation, base point and subgroup
  order, Pollard's rho cost, embedding degree (with the cited exact value checked), CM
  discriminant (with the cited factorization multiplied out), rigidity, ladder-friendliness,
  twist security, complete formulas, indistinguishability, anomalous curves, supersingular
  curves. Each row says whether it was computed or cited.
- The ECDLP cost model from ecdlp-lab, reused rather than reinvented: Pohlig-Hellman to the
  largest prime factor, rho at `sqrt(pi q / 2)` group operations, plus the `0.886 sqrt(n)`
  addition count SafeCurves publishes so the numbers can be compared with its tables.
- A verdict per curve in plain words, with a per-curve list of what the lab did not check.
- `curvecheck claim`: the December 2026 P-521 backdoor claim broken into seven statements, each
  checked, with what would change the answer.
- `curvecheck errata`: eight cited defects in FIPS 186-5 and SP 800-186, checked against the
  documents. Five confirmed (four of them by running the printed procedure), two confirmed as
  formatting-only, one not found at the cited location.
- `curvecheck bound`: the information-theoretic ceiling on a residue-recovery attack, computed
  for any cofactor, including the 34,905-outcome case in circulation.
- `curvecheck selftest`: 34 published answers checked offline.
- A deterministic report, in text and JSON, and generated documentation that CI checks for
  staleness.

### Notes

- The lab is defensive. It recovers no keys and claims no breaks, and its README says so.
- P-521 is not in SafeCurves' own table; where the lab classifies it, it says the classification
  is its application of SafeCurves' definition rather than a published verdict.
