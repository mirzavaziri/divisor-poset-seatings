# Seating processes on the divisors and multiples of 1..n

Archived version: [doi:10.5281/zenodo.25810579](https://doi.org/10.5281/zenodo.25810579).

People holding tickets `1, ..., n` enter a hall with seats `1, ..., n`, one at a time, and must take a free
allowed seat whenever there is one; otherwise they go home.

* **Cinema:** tickets enter in the order `1, 2, ..., n`; ticket `i` may sit on a free multiple of `i`.
* **Theater:** tickets enter in the order `n, ..., 1`; ticket `i` may sit on a free divisor of `i`.

A final picture is a partial injection `sigma` (person to seat). The *core* consists of the theater pictures
whose inverse is a cinema picture. `psi(n)` is the number of chains of divisors of `n` ending at `n`, and `H(n)` the
number of ordered factorizations of `n` (OEIS A067824 and A074206).

## What the script checks

`divisor_poset_seatings.py` recomputes everything from scratch, by exhaustive enumeration of the seating
process and by an exact dynamic programme for the largest number of empty seats, and prints `PASS` or `FAIL`
for each claim:

| claim | range checked |
|---|---|
| the final states of the process are exactly the seatings that satisfy the defining conditions | brute force over all partial injections, `n <= 6`; all final states `n <= 20` |
| people outside = empty seats; the identity is the only full picture; paths run along divisor chains | `n <= 20` |
| table of `theta_C(n)`, `theta_T(n)` and the core `kappa(n)` | `1 <= n <= 20` |
| `psi(n) = 2H(n)`, the closed form of `psi(p^a q^b)` and its derivative form, the recursion for `psi(p^(a+1) m)` | `n <= 64`, `p^a q^b <= 10368`, `n < 300` |
| cinema pictures with `1..n-1` seated: `psi(n)`; one empty seat: `omega(n) = sum_{n/2<b<=n} (psi(b)-1)` and its recursion | `n <= 20` |
| theater pictures with at most one outside: `sum_{m<=n} H(m)`; the person outside is ticket 1 | `n <= 20` |
| theater pictures with two outside: they are `1` and a prime; the counts `0, 0, 0, 1, 2, 9, ..., 939` by enumeration and by counting the chain configurations of the structure theorem | `n <= 20` |
| exact maxima `M_C(n)`, `M_T(n)`: the list for `n <= 30`, `M_C = M_T`, the prime bound `floor((n-P(n)+1)/2)`, attained for `n <= 38`, not at `n = 39` (bound 18, maximum 17) | cinema `n <= 30`, theater `n <= 40` |
| every theater picture is tidied into the core by single moves keeping the people outside; core = no tidy move; `M_T <= M_C` | `n <= 12`, `n <= 20`, `n <= 30` |
| the cinema picture of `n = 8` that cannot be tidied, and the numbers of stuck cinema pictures `1, 0, 3, 3, 3, 3, 52, 73, 235` | `8 <= n <= 16` |
| the injection `N_d(n) - E_d(n) <= theta_C(n-1)`; exceptional mappings only at `n = 16` (32, all with `d = 4`); `N_d(n) <= theta_C(n-1)`; `theta_C(n) <= tau(n) theta_C(n-1)` | `n <= 18`, `n <= 16`, `n <= 20` |
| the album sizes and the stored maxima that the game uses | |

Two remarks printed as `INFO` lines: a cinema picture is counted as stuck when no *sequence* of single moves
through cinema pictures reaches the inverse of a core picture (counting only pictures with no legal single move
gives `1, 0, 3, 3, 3, 3, 36, 51, 151` instead); and among the proper divisors of 16 the largest `N_d(16)`, namely
4575, occurs at `d = 8`, while `N_4(16) = 2380`.

Not rerun here: the values obtained by integer linear programming (the maxima for `41 <= n <= 1600`, the list of
`n <= 100` where the prime bound fails, and `M_C = M_T` for `n <= 150`).

## Running

```bash
python3 divisor_poset_seatings.py           # all checks, about one minute
python3 divisor_poset_seatings.py --quick   # smaller ranges, about 10 seconds
python3 -m unittest discover -s tests       # unit tests (include the quick run)
```

Python 3.8 or later, standard library only. The exit status is 0 exactly when every check passes. The output of a
full run is in `RESULTS.txt`.

## The game

The research game at <https://divseat.arith.land> is built on these values: the star targets of its levels
(`n = 4, ..., 30` in both halls) are the exact maxima `M(n)`, its albums have the picture counts checked here, and
its research room shows the prime bound and the maxima up to `n = 40`, the tidy-up into the core and the stuck
cinema of `n = 8`.

## License: MIT

See `LICENSE`.
