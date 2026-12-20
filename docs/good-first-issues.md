# Good first issues

Small, self-contained, and each one makes the lab check one more thing it currently only cites.

1. **Report the full factorization of the P-521 twist order, not just its bit length.** The
   factors are already reconstructed in `criteria.check_twist`; the report prints the largest
   factor's size. Show the prime factorization in the row, and add the same for the other curves.

2. **Add a `curvecheck compare A B` command.** Two curves side by side, criterion by criterion,
   with the rows where they differ highlighted. Useful for the "should I use P-256 or Curve25519"
   question the README raises.

3. **Cite the exact embedding degrees for P-521 from a second source.** The lab currently relies
   on one evaluation for `k = (n-1)/4`. Finding an independent derivation and adding it as a second
   citation would let the check say "confirmed by two sources".

4. **Document what `partial` means in every place it can appear.** Right now the status is
   explained in `criteria.py` and in the methodology page, but a reader who meets `part` in the
   summary table has to go looking. Add a legend under the table.

5. **Add Brainpool P-256 to the curve list.** It is in SafeCurves' table, it fails several
   criteria, and it would exercise the rigidity code on a curve whose seed procedure differs
   (Brainpool's own, not X9.62's).
