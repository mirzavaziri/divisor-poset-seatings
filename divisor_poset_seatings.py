#!/usr/bin/env python3
"""Seating processes on the divisors and multiples of 1..n (cinema and theater halls): independent checks.

People with tickets 1..n take seats 1..n one after another and must sit whenever an allowed
seat is free; otherwise they go home.
  cinema : tickets enter 1, 2, ..., n; ticket i may take a free multiple of i;
  theater: tickets enter n, ..., 1;    ticket i may take a free divisor of i.
A final picture is a partial injection sigma (person -> seat). Every claim below is recomputed
from scratch (exhaustive enumeration, an exact dynamic programme for the largest number of
empty seats) and printed as PASS or FAIL. Python 3.8+, standard library only.

    python3 divisor_poset_seatings.py          # all checks
    python3 divisor_poset_seatings.py --quick  # smaller ranges
"""
import sys
import time
from math import comb, factorial

T0 = time.time()
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append(bool(ok))
    print(('PASS' if ok else 'FAIL') + '  ' + name + (('   [' + detail + ']') if detail else ''), flush=True)


def section(title):
    print('\n== ' + title + '  (%.1f s)' % (time.time() - T0), flush=True)


# ---------------------------------------------------------------- number theory

def is_prime(p):
    if p < 2:
        return False
    d = 2
    while d * d <= p:
        if p % d == 0:
            return False
        d += 1
    return True


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def psi_table(N):
    """psi(n): chains of the divisor lattice of n whose largest element is n."""
    psi = [0, 1] + [0] * (N - 1)
    for n in range(2, N + 1):
        psi[n] = 1 + sum(psi[d] for d in range(1, n) if n % d == 0)
    return psi


def H_table(N):
    """H(n): ordered factorizations of n into factors > 1, H(1) = 1."""
    H = [0, 1] + [0] * (N - 1)
    for n in range(2, N + 1):
        H[n] = sum(H[n // f] for f in range(2, n + 1) if n % f == 0)
    return H


def prime_bound(n):
    P = sum(1 for p in range(n // 2 + 1, n + 1) if is_prime(p))
    return P, (n - P + 1) // 2


# ---------------------------------------------------------------- the two halls

def allowed(hall, n, i):
    if hall == 'C':
        return list(range(i, n + 1, i))
    return [s for s in range(1, i + 1) if i % s == 0]


def order(hall, n):
    return list(range(1, n + 1)) if hall == 'C' else list(range(n, 0, -1))


def enumerate_pictures(hall, n):
    """Every final state of the process: list of tuples sigma[1..n] (0 = went home), index 0 unused."""
    people = order(hall, n)
    A = {i: allowed(hall, n, i) for i in people}
    seat = [0] * (n + 1)
    taken = [False] * (n + 1)
    out = []

    def rec(k):
        if k == n:
            out.append(tuple(seat))
            return
        i = people[k]
        free = [s for s in A[i] if not taken[s]]
        if not free:
            seat[i] = 0
            rec(k + 1)
            return
        for s in free:
            seat[i] = s
            taken[s] = True
            rec(k + 1)
            taken[s] = False
        seat[i] = 0

    rec(0)
    return out


def is_mapping(hall, n, sigma):
    """The definition: sigma is a cinema (theater) mapping of [n]."""
    who = [0] * (n + 1)
    for i in range(1, n + 1):
        s = sigma[i]
        if s:
            if (hall == 'C' and s % i) or (hall == 'T' and i % s) or who[s]:
                return False
            who[s] = i
    for i in range(1, n + 1):
        if sigma[i]:
            continue
        for s in allowed(hall, n, i):
            if not who[s]:
                return False
            if hall == 'C' and not who[s] < i:
                return False
            if hall == 'T' and not who[s] > i:
                return False
    return True


def outside(sigma):
    return [i for i in range(1, len(sigma)) if sigma[i] == 0]


def empty_seats(sigma):
    n = len(sigma) - 1
    occ = set(s for s in sigma[1:] if s)
    return [s for s in range(1, n + 1) if s not in occ]


def inverse(sigma):
    n = len(sigma) - 1
    inv = [0] * (n + 1)
    for i in range(1, n + 1):
        if sigma[i]:
            inv[sigma[i]] = i
    return tuple(inv)


def in_core(n, sigma):
    """A theater mapping is in the core iff its inverse is a cinema mapping."""
    return is_mapping('C', n, inverse(sigma))


def brute_mappings(hall, n):
    """Every seating (partial injection) of [n] that satisfies the definition, by brute force."""
    out = []
    sigma = [0] * (n + 1)
    used = [False] * (n + 1)

    def rec(i):
        if i > n:
            if is_mapping(hall, n, sigma):
                out.append(tuple(sigma))
            return
        sigma[i] = 0
        rec(i + 1)
        for s in allowed(hall, n, i):
            if not used[s]:
                used[s] = True
                sigma[i] = s
                rec(i + 1)
                used[s] = False
        sigma[i] = 0

    rec(1)
    return out


def max_out(hall, n):
    """Largest number of people sent home, exactly: dynamic programme over the person and the
    occupied seats that a later person could still use (bitmasks). Returns (max, run)."""
    people = order(hall, n)
    A = [[1 << s for s in allowed(hall, n, i)] for i in people]
    rel = [0] * (n + 1)
    for k in range(n - 1, -1, -1):
        m = rel[k + 1]
        for b in A[k]:
            m |= b
        rel[k] = m
    memo = [dict() for _ in range(n + 1)]
    sys.setrecursionlimit(10000)

    def rec(k, occ):
        if k == n:
            return 0
        key = occ & rel[k]
        got = memo[k].get(key)
        if got is not None:
            return got
        best = -1
        anyfree = False
        for b in A[k]:
            if not occ & b:
                anyfree = True
                v = rec(k + 1, occ | b)
                if v > best:
                    best = v
        if not anyfree:
            best = 1 + rec(k + 1, occ)
        memo[k][key] = best
        return best

    v = rec(0, 0)
    # one run reaching the maximum
    occ, run, need = 0, [], v
    for k in range(n):
        free = [b for b in A[k] if not occ & b]
        if not free:
            run.append(0)
            need -= 1
            continue
        for b in free:
            if rec(k + 1, occ | b) == need:
                run.append(b.bit_length() - 1)
                occ |= b
                break
    return v, run


def run_is_legal(hall, n, run):
    people = order(hall, n)
    taken = set()
    homes = 0
    for i, s in zip(people, run):
        free = [t for t in allowed(hall, n, i) if t not in taken]
        if s == 0:
            if free:
                return None
            homes += 1
        else:
            if s not in free:
                return None
            taken.add(s)
    return homes


def tidy_moves(n, sigma):
    """Theater: a person m on seat s > t moves to an empty seat t with t | m."""
    who = [0] * (n + 1)
    for i in range(1, n + 1):
        if sigma[i]:
            who[sigma[i]] = i
    out = []
    for t in range(1, n + 1):
        if who[t]:
            continue
        for m in range(2 * t, n + 1, t):
            if sigma[m] and sigma[m] > t:
                out.append((m, t))
    return out


def chains_from(b, n):
    """All chains b = c0 | c1 | ... | cr in [n] with distinct terms, as tuples (bottom first)."""
    out = []

    def rec(ch):
        out.append(tuple(ch))
        top = ch[-1]
        for m in range(2 * top, n + 1, top):
            ch.append(m)
            rec(ch)
            ch.pop()

    rec([b])
    return out


# ================================================================ checks

def main(quick):
    NT = 14 if quick else 20          # Table of counts
    NB = 6                            # brute force over all partial injections
    NMAX_C = 24 if quick else 30      # exact maxima, cinema
    NMAX_T = 30 if quick else 40      # exact maxima, theater
    NTIDY = 9 if quick else 12
    NSTUCK = 12 if quick else 16
    NEXC = 14 if quick else 18

    TABLE = {1: (1, 1, 1), 2: (2, 2, 2), 3: (3, 3, 3), 4: (6, 6, 5), 5: (8, 8, 7), 6: (21, 19, 16),
             7: (26, 24, 21), 8: (56, 52, 37), 9: (102, 91, 67), 10: (246, 198, 144),
             11: (284, 236, 176), 12: (851, 687, 451), 13: (960, 792, 530), 14: (2204, 1646, 1097),
             15: (4587, 3337, 2319), 16: (10550, 7801, 4465), 17: (11580, 8785, 5094),
             18: (32152, 22760, 11622), 19: (34982, 25266, 13067), 20: (94020, 65627, 29534)}
    TWO_OUT = [0, 0, 0, 1, 2, 9, 12, 28, 43, 69, 77, 159, 172, 223, 287, 427, 448, 662, 688, 939]
    M_LIST = [0, 1, 1, 2, 2, 3, 3, 3, 4, 5, 5, 5, 5, 6, 7, 7, 7, 8, 8, 8, 9, 10, 10, 10, 11, 12, 12, 13, 13, 13]
    STUCK = {8: 1, 9: 0, 10: 3, 11: 3, 12: 3, 13: 3, 14: 52, 15: 73, 16: 235}

    psi = psi_table(64)
    H = H_table(64)

    section('Final pictures and the definition (brute force over all partial injections)')
    PIC = {}
    for n in range(1, NT + 1):
        PIC[('C', n)] = enumerate_pictures('C', n)
        PIC[('T', n)] = enumerate_pictures('T', n)
    ok = True
    for n in range(1, NB + 1):
        for h in 'CT':
            if sorted(brute_mappings(h, n)) != sorted(PIC[(h, n)]):
                ok = False
    check('final states of the process = mappings satisfying the definition, both halls, n <= %d' % NB, ok)
    ok = all(is_mapping(h, n, s) for (h, n), L in PIC.items() for s in L)
    check('every final state satisfies the definition, both halls, n <= %d' % NT, ok)
    ok = all(len(L) == len(set(L)) for L in PIC.values())
    check('different runs give different final pictures, n <= %d' % NT, ok)

    section('Structure: fixed points and divisor chains')
    ok_eq, ok_id, ok_path = True, True, True
    for (h, n), L in PIC.items():
        for s in L:
            out, emp = outside(s), empty_seats(s)
            if len(out) != len(emp):
                ok_eq = False
            if not out and any(s[i] != i for i in range(1, n + 1)):
                ok_id = False
            # every non-fixed component is a path along a divisor chain from an empty seat to a person outside
            for e in emp:
                cur = e
                # follow i -> sigma(i) backwards from the empty seat: in the cinema, person cur sits on sigma(cur)
                seen = 0
                while cur and seen <= n:
                    nxt = s[cur]
                    if nxt and not ((h == 'C' and nxt % cur == 0) or (h == 'T' and cur % nxt == 0)):
                        ok_path = False
                    cur = nxt
                    seen += 1
                if seen > n:
                    ok_path = False
    check('people outside = empty seats in every picture, n <= %d' % NT, ok_eq)
    check('the identity is the only picture with nobody outside', ok_id)
    check('from each empty seat the arrows i -> sigma(i) run along a divisor chain to a person outside', ok_path)

    section('Table of counts: theta_C(n), theta_T(n) and the core kappa(n)')
    for n in range(1, NT + 1):
        tc = len(PIC[('C', n)])
        tt = len(PIC[('T', n)])
        kap = sum(1 for s in PIC[('T', n)] if in_core(n, s))
        check('n=%2d: theta_C, theta_T, kappa = %s' % (n, TABLE[n]), (tc, tt, kap) == TABLE[n],
              'computed (%d, %d, %d)' % (tc, tt, kap))

    section('Almost full halls: psi, H, omega')
    check('psi(n) = 2 H(n) for 2 <= n <= 64', all(psi[n] == 2 * H[n] for n in range(2, 65)))
    check('psi is not multiplicative: psi(6) = 6, psi(2) psi(3) = 4', psi[6] == 6 and psi[2] * psi[3] == 4)
    # the closed form for p^a q^b, also through the derivative form 2^a/a! f^(a)(1), f = x^a (x+1)^b
    ok2 = True
    for a in range(0, 8):
        for b in range(0, 8):
            F = 2 ** a * sum(comb(b, i) * comb(a + i, i) for i in range(b + 1))
            # f(x) = sum_i C(b,i) x^(a+i); a-th derivative at 1 = sum_i C(b,i) (a+i)!/i!
            G = sum(comb(b, i) * factorial(a + i) // factorial(i) for i in range(b + 1)) * 2 ** a // factorial(a)
            if F != G:
                ok2 = False
    psi_big = psi_table(2 ** 7 * 3 ** 4)
    ok3 = True
    for p, q in ((2, 3), (3, 2), (2, 5), (5, 7)):
        for a in range(0, 8):
            for b in range(0, 5):
                N = p ** a * q ** b
                if N > len(psi_big) - 1:
                    continue
                if psi_big[N] != 2 ** a * sum(comb(b, i) * comb(a + i, i) for i in range(b + 1)):
                    ok3 = False
    check('psi(p^a q^b) = 2^a sum_i C(b,i) C(a+i,i) = (2^a/a!) f^(a)(1), all p^a q^b <= %d' % (len(psi_big) - 1),
          ok2 and ok3)
    check('psi(p^a) = 2^a and psi(p^a q) = 2^a (a+2)',
          all(psi_big[2 ** a] == 2 ** a and psi_big[2 ** a * 3] == 2 ** a * (a + 2) for a in range(8)))
    ok = True
    for n in range(2, 300):
        for p in (2, 3, 5, 7):
            if n % p:
                continue
            a = 0
            mm = n
            while mm % p == 0:
                mm //= p
                a += 1
            # psi(p^(alpha+1) m) = 2 psi(p^alpha m) + sum_{d | m, d < m} psi(p^(alpha+1) d)
            lhs = psi_big[n]
            rhs = 2 * psi_big[n // p] + sum(psi_big[p ** a * d] for d in divisors(mm) if d < mm)
            if lhs != rhs:
                ok = False
    check('the recursion psi(p^(a+1) m) = 2 psi(p^a m) + sum_{d|m, d<m} psi(p^(a+1) d), n < 300', ok)
    ok = True
    for n in range(2, NT + 1):
        c = sum(1 for s in PIC[('C', n)] if all(s[i] for i in range(1, n)))
        if c != psi[n]:
            ok = False
    check('cinema pictures with 1..n-1 all seated: psi(n), n <= %d' % NT, ok)
    omega = [0] * (NT + 1)
    ok = True
    for n in range(1, NT + 1):
        omega[n] = sum(1 for s in PIC[('C', n)] if len(outside(s)) == 1)
        if omega[n] != sum(psi[b] - 1 for b in range(n // 2 + 1, n + 1)):
            ok = False
        if n >= 2 and omega[n] != omega[n - 1] + psi[n] - 1 - (psi[n // 2] - 1 if n % 2 == 0 else 0):
            ok = False
    check('omega(n) = sum_{n/2 < b <= n} (psi(b) - 1) and its recursion, n <= %d' % NT, ok)
    check('omega(4), omega(5), omega(6) = 4, 5, 9', omega[4:7] == [4, 5, 9], str(omega[4:7]))
    ok = all(outside(s)[0] > n / 2 for n in range(1, NT + 1) for s in PIC[('C', n)] if len(outside(s)) == 1)
    check('the person outside an almost full cinema has a ticket above n/2', ok)
    ok = all(outside(s) == [1] for n in range(1, NT + 1) for s in PIC[('T', n)] if len(outside(s)) == 1)
    check('the person outside an almost full theater is ticket 1', ok)
    ok = all(sum(1 for s in PIC[('T', n)] if len(outside(s)) <= 1) == sum(H[m] for m in range(1, n + 1))
             for n in range(1, NT + 1))
    check('theater pictures with at most one outside: sum_{m<=n} H(m) = 1 + (1/2) sum_{2<=m<=n} psi(m), n <= %d' % NT,
          ok and all(sum(H[m] for m in range(1, n + 1)) * 2 == 2 + sum(psi[m] for m in range(2, n + 1)) for n in range(1, 65)))

    section('Theater pictures with exactly two people outside')
    ok_struct = True
    counts = []
    for n in range(1, NT + 1):
        c = 0
        for s in PIC[('T', n)]:
            o = outside(s)
            if len(o) != 2:
                continue
            c += 1
            if not (o[0] == 1 and is_prime(o[1])):
                ok_struct = False
        counts.append(c)
    check('the two people outside are 1 and a prime, n <= %d' % NT, ok_struct)
    check('counts by enumeration, n <= %d' % NT, counts == TWO_OUT[:NT], str(counts))

    def two_out_by_structure(n):
        """Two disjoint chains: C1 from 1, Cp from a prime p, each with >= 2 elements, the element of C1
        directly above 1 larger than p; every other point fixed. Count them and test each is a theater mapping."""
        c1 = [ch for ch in chains_from(1, n) if len(ch) >= 2]
        tot, bad = 0, 0
        for p in range(2, n + 1):
            if not is_prime(p):
                continue
            cps = [ch for ch in chains_from(p, n) if len(ch) >= 2]
            for a in c1:
                if a[1] <= p:
                    continue
                sa = set(a)
                for b in cps:
                    if sa.intersection(b):
                        continue
                    tot += 1
                    if n <= 14:
                        sig = list(range(n + 1))
                        for ch in (a, b):
                            sig[ch[0]] = 0
                            for j in range(1, len(ch)):
                                sig[ch[j]] = ch[j - 1]
                        if not is_mapping('T', n, tuple(sig)):
                            bad += 1
        return tot, bad

    got, bad = [], 0
    for n in range(1, 21):
        t, b = two_out_by_structure(n)
        got.append(t)
        bad += b
    check('the structure theorem reproduces 0, 0, 0, 1, 2, 9, 12, 28, ..., 939 for n <= 20', got == TWO_OUT, str(got))
    check('every configuration of the structure theorem is a theater mapping (n <= 14)', bad == 0)

    section('The largest number of empty seats M_C(n), M_T(n)')
    MC, MT, runs_ok = {}, {}, True
    t = time.time()
    for n in range(1, NMAX_C + 1):
        v, run = max_out('C', n)
        MC[n] = v
        if run_is_legal('C', n, run) != v:
            runs_ok = False
    tc = time.time() - t
    t = time.time()
    for n in range(1, NMAX_T + 1):
        v, run = max_out('T', n)
        MT[n] = v
        if run_is_legal('T', n, run) != v:
            runs_ok = False
    tt = time.time() - t
    for n in range(1, min(NT, 12) + 1):
        for h, M in (('C', MC), ('T', MT)):
            if max(len(outside(s)) for s in PIC[(h, n)]) != M[n]:
                runs_ok = False
    check('the dynamic programme agrees with enumeration (n <= 12) and returns a legal run reaching the maximum',
          runs_ok, 'cinema %.0f s, theater %.0f s' % (tc, tt))
    nn = min(NMAX_C, 30)
    check('M(n) for n = 1..%d is 0, 1, 1, 2, 2, 3, 3, 3, 4, 5, ... (both halls)' % nn,
          all(MC[n] == MT[n] == M_LIST[n - 1] for n in range(1, nn + 1)))
    check('M_C(n) = M_T(n) for n <= %d' % NMAX_C, all(MC[n] == MT[n] for n in range(1, NMAX_C + 1)))
    check('the prime bound floor((n - P(n) + 1)/2) holds for both halls, 2 <= n <= %d' % NMAX_T,
          all(MT[n] <= prime_bound(n)[1] for n in range(2, NMAX_T + 1)) and
          all(MC[n] <= prime_bound(n)[1] for n in range(2, NMAX_C + 1)))
    upto = min(NMAX_T, 38)
    check('the bound is attained (theater) for every 2 <= n <= %d' % upto,
          all(MT[n] == prime_bound(n)[1] for n in range(2, upto + 1)))
    if NMAX_T >= 39:
        check('n = 39: the bound is 18 and M_T(39) = 17', prime_bound(39)[1] == 18 and MT[39] == 17,
              'bound %d, M_T %d' % (prime_bound(39)[1], MT[39]))

    section('Tidying the theater into the core, and M_T <= M_C')
    ok, nmoves = True, 0
    for n in range(1, NTIDY + 1):
        L = PIC[('T', n)] if n <= NT else enumerate_pictures('T', n)
        for s0 in L:
            s = list(s0)
            out0 = outside(s)
            pot = sum(s[i] for i in range(1, n + 1))
            while True:
                mv = tidy_moves(n, s)
                if not mv:
                    break
                m, t_ = mv[0]
                s[m] = t_
                nmoves += 1
                newpot = sum(s[i] for i in range(1, n + 1))
                if not is_mapping('T', n, tuple(s)) or outside(s) != out0 or newpot >= pot:
                    ok = False
                    break
                pot = newpot
            if not in_core(n, tuple(s)) or len(empty_seats(inverse(s))) != len(out0):
                ok = False
    check('every theater picture, n <= %d, reaches the core by the moves, keeping the people outside' % NTIDY, ok,
          '%d moves in all' % nmoves)
    ok = True
    for n in range(1, NT + 1):
        core = [s for s in PIC[('T', n)] if in_core(n, s)]
        noTidy = [s for s in PIC[('T', n)] if not tidy_moves(n, s)]
        if sorted(core) != sorted(noTidy):
            ok = False
    check('core = theater pictures with no tidy move (the condition for the core), n <= %d' % NT, ok)
    check('M_T(n) <= M_C(n), n <= %d' % NMAX_C, all(MT[n] <= MC[n] for n in range(1, NMAX_C + 1)))

    section('The cinema that cannot be tidied (n = 8) and the stuck counts')
    EX = (0, 3, 6, 0, 8, 5, 0, 7, 0)   # sigma(1)=3, sigma(2)=6, sigma(4)=8, sigma(5)=5, sigma(7)=7
    check('the example is a cinema mapping, people 3, 6, 8 outside, seats 1, 2, 4 empty',
          is_mapping('C', 8, EX) and outside(EX) == [3, 6, 8] and empty_seats(EX) == [1, 2, 4])
    check('its inverse is not a theater mapping', not is_mapping('T', 8, inverse(EX)))

    def single_moves(n, s):
        emp = set(empty_seats(s))
        for i in range(1, n + 1):
            if s[i]:
                for t_ in range(i, n + 1, i):
                    if t_ in emp:
                        u = list(s)
                        u[i] = t_
                        yield tuple(u)

    check('every single move of the example gives a seating that is not a cinema mapping',
          all(not is_mapping('C', 8, u) for u in single_moves(8, EX)))

    def core_inverses(n, cin):
        return set(inverse(s) for s in (PIC[('T', n)] if n <= NT else enumerate_pictures('T', n)) if in_core(n, s))

    got, onestep = {}, {}
    for n in range(8, NSTUCK + 1):
        cin = PIC[('C', n)] if n <= NT else enumerate_pictures('C', n)
        good = core_inverses(n, cin)
        adj = {s: [u for u in single_moves(n, s) if is_mapping('C', n, u)] for s in cin}
        onestep[n] = sum(1 for s in cin if s not in good and not adj[s])
        good = set(s for s in cin if s in good)
        changed = True
        while changed:
            changed = False
            for s in cin:
                if s not in good and any(u in good for u in adj[s]):
                    good.add(s)
                    changed = True
        got[n] = sum(1 for s in cin if s not in good)
    want = {n: STUCK[n] for n in got}
    check('stuck cinema mappings (no sequence of single moves through cinema mappings reaches the inverse of a '
          'core mapping), n = 8..%d: %s' % (NSTUCK, [want[n] for n in sorted(want)]), got == want,
          'computed %s' % [got[n] for n in sorted(got)])
    print('INFO  of these, the ones with no legal single move at all: %s' % [onestep[n] for n in sorted(onestep)])
    c8 = [s for s in PIC[('T', 8)] if in_core(8, s) and len(outside(s)) == 3]
    check('for n = 8 the core contains other mappings with three empty seats', len(c8) > 0, '%d of them' % len(c8))

    section('The total number of cinema mappings: N_d(n) and the exceptional mappings')

    def classify(n, d, s):
        who = [0] * (n + 1)
        for i in range(1, n + 1):
            if s[i]:
                who[s[i]] = i
        mults = list(range(d, n, d))
        if any(who[m] == 0 for m in mults):
            return 'A'
        if all(0 < who[m] < d for m in mults):
            return 'B1'
        for m in mults:
            j = who[m]
            if j > d and all(0 < who[x] < j for x in range(j, n, j) if x != m):
                return 'B2'
        return 'E'

    exc, ok_nd, ok_inj = {}, True, True
    N416 = None
    for n in range(2, NEXC + 1):
        cin = PIC[('C', n)] if n <= NT else enumerate_pictures('C', n)
        prev = len(PIC[('C', n - 1)]) if n - 1 <= NT else len(enumerate_pictures('C', n - 1))
        for d in divisors(n):
            Nd = [s for s in cin if s[d] == n]
            if d == n:
                if len(Nd) > prev:
                    ok_nd = False
                continue
            E = sum(1 for s in Nd if classify(n, d, s) == 'E')
            if E:
                exc[(n, d)] = E
            if len(Nd) - E > prev:
                ok_inj = False
            if n <= 16 and len(Nd) > prev:
                ok_nd = False
            if n == 16:
                N416 = N416 or {}
                N416[d] = len(Nd)
    check('N_d(n) - E_d(n) <= theta_C(n-1) for every proper divisor d, n <= %d' % NEXC, ok_inj)
    if NEXC >= 16:
        check('exceptional mappings only at n = 16: 32, all with d = 4 (n <= %d)' % NEXC, exc == {(16, 4): 32}, str(exc))
        check('the largest N_d(16) over proper divisors is 4575, just below theta_C(15) = 4587',
              max(N416.values()) == 4575 and len(PIC[('C', 15)]) == 4587, 'N_d(16) for d = 1, 2, 4, 8: %s'
              % [N416[d] for d in (1, 2, 4, 8)])
        print('INFO  the value 4575 is N_8(16); N_4(16) = %d (d = 4 is the divisor with the exceptional mappings)'
              % N416[4])
        check('N_d(n) <= theta_C(n-1) for every divisor d, n <= 16', ok_nd)
    else:
        check('no exceptional mappings for n <= %d' % NEXC, exc == {}, str(exc))
    tau = lambda n: len(divisors(n))
    check('theta_C(n) <= tau(n) theta_C(n-1) for the table values, 2 <= n <= 20',
          all(TABLE[n][0] <= tau(n) * TABLE[n - 1][0] for n in range(2, 21)))

    section('Values the game uses (albums, levels)')
    # album sizes and theater maxima 31..40 as stored in the game's data
    GAME_ALBUMS = [('cinema n=4, all pictures', len(PIC[('C', 4)]), 6),
                   ('theater n=4, all pictures', len(PIC[('T', 4)]), 6),
                   ('cinema n=6, all pictures', len(PIC[('C', 6)]), 21),
                   ('theater n=6, all pictures', len(PIC[('T', 6)]), 19),
                   ('cinema n=9, exactly one empty seat', sum(1 for s in PIC[('C', 9)] if len(outside(s)) == 1), 17),
                   ('theater n=9, at most one outside', sum(1 for s in PIC[('T', 9)] if len(outside(s)) <= 1), 16)]
    pairs10 = set(tuple(outside(s)) for s in PIC[('T', 10)] if len(outside(s)) == 2)
    GAME_ALBUMS.append(('theater n=10, distinct pairs outside', len(pairs10), 3))
    for k, g, w in GAME_ALBUMS:
        check('album %s: %d' % (k, w), g == w, 'computed %d' % g)
    check('theater n=10: the pairs outside are %s, and 7 never appears' % sorted(pairs10),
          sorted(pairs10) == [(1, 2), (1, 3), (1, 5)])
    GAME_MT = {31: 13, 32: 14, 33: 14, 34: 15, 35: 16, 36: 16, 37: 16, 38: 17, 39: 17, 40: 18}
    if NMAX_T >= 40:
        check('theater maxima for 31 <= n <= 40 as stored in the game: %s' % [GAME_MT[n] for n in range(31, 41)],
              all(MT[n] == GAME_MT[n] for n in range(31, 41)), 'computed %s' % [MT[n] for n in range(31, 41)])
    levels = [n for n in (4, 6, 8, 10, 12, 15, 18, 21, 24, 30) if n <= NMAX_C]
    check('game levels n = %s: the star targets are M(n) = %s' % (levels, [MC[n] for n in levels]),
          all(MC[n] == M_LIST[n - 1] for n in levels))

    print('\nNot rerun here: the integer linear programming values (M(n) for 41 <= n <= 1600, the failures of the '
          'bound up to 100, and M_C = M_T for n <= 150).')
    el = time.time() - T0
    print('\n%d checks, %d passed, %d failed, %.0f s' % (len(RESULTS), sum(RESULTS), len(RESULTS) - sum(RESULTS), el))
    return all(RESULTS)


if __name__ == '__main__':
    sys.exit(0 if main('--quick' in sys.argv) else 1)
