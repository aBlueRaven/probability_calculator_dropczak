# Nasus scenario: assumptions and math

## Defaults and timing

- 39 cards: 3 crab, 6 other two-drops, 3 fyc, 3 lfs, 3 ret,
  3 Empyrean, and 18 other cards. Crab is part of the 9 two-drops.
- Four opening cards plus two extra available cards for the existing mulligan
  approximation. This treats mulligan cards as retained, usable cards; it does
  not model an actual keep/replace policy.
- One normal draw at the start of each of turns 1, 2, and 3.
- On turn 1, play crab if available, otherwise another two-drop. Crab draws
  immediately. A two-drop first drawn by crab cannot rescue a missing turn-1
  unit: a unit must already be available to reach this draw.
- On turn 2, play exactly two ramps. Valid pairs are ret + ret, fyc + ret,
  lfs + ret, and fyc + lfs. Two fyc or two lfs do not qualify.
- Each fyc/lfs draws one card. The first ret draws one card if crab was played;
  a second ret does not draw. A single ret paired with fyc/lfs still draws on
  crab. A ret draw may enable another ret, but may not
  enable a previously unavailable fyc/lfs.
- Empyrean is held if drawn. The full sequence requires at least one in hand
  after the normal turn-3 draw. All successful ramp spells' draws count.
- These are availability probabilities under the stated legal pairs; no
  additional resource, opponent, or board-state conditions are modeled.

All copy counts, deck size, opening hand size, and extra mulligan cards are
parameters. For small artificial decks, drawing from an empty deck adds nothing.

## 1. Enumerate the turn-1 hand

Use seven **disjoint** categories in this order:

```text
crab, other two-drop, fyc, lfs, ret, Empyrean, other
K = (3, 6, 3, 3, 3, 3, 18)
```

Let `N = sum(K)` and `n = opening_hand_size + cards_mulliganed + 1`.
The last `+1` is the normal turn-1 draw, so the default `n` is 7.
For each hand-count vector `h` with `sum(h) = n`:

```text
P(h) = product_i C(K_i, h_i) / C(N, n).
```

Here `C(a, b)` is a binomial coefficient; impossible combinations have weight
zero. This is the multivariate hypergeometric distribution.

If `h_crab + h_other_two_drop = 0`, that hand fails. Therefore the first
checkpoint alone is:

```text
P(turn-1 two-drop) = 1 - C(N - two_drops, n) / C(N, n).
```

For surviving hands, choose crab if `h_crab > 0`. Process its bonus draw,
if any, and then the normal turn-2 draw. A played unit leaves the hand but
does not return to the deck.

## 2. Resolve draws without replacement

Let `s` record the remaining deck counts `d`, hand counts, whether crab was
played, and the current play/draw stage. At every draw:

```text
P(next card is category i | s) = d_i / sum(d).
V(s) = sum_i [d_i / sum(d)] V(s after drawing i).
```

Drawing `i` subtracts one from `d_i` and adds one to that hand category.
Playing a card subtracts it from the hand only.
Use a two-component value:

```text
V(s) = (probability of ramp success,
        probability of ramp success AND Empyrean by turn 3).
```

The implementation memoizes identical states. It sums all draw branches rather
than sampling them, using floating-point arithmetic for the probabilities.

## 3. Choose ramps without knowing future draws

Use this single policy for both reported probabilities:

1. If fyc is available, play it. After its draw, play lfs if available,
   otherwise ret.
2. Otherwise, if lfs is available, play it. After its draw, play fyc if
   available, otherwise ret.
3. Otherwise, play ret if available. After its draw (only on crab), the
   second spell must be another ret, which does not draw.
4. If the required first or second spell is unavailable, the branch fails.

This maximizes ramp success and, among successful choices, Empyrean
availability. If both fyc and lfs are in hand, success is guaranteed and
both spells draw. If just one drawing ramp type is available, playing it
first can find a legal partner. Preferring a drawing second spell gives
at least as many Empyrean opportunities as ret. Crab likewise only adds
draw opportunities. No decision uses an unrevealed card.

For an easy independent check, the **ramp-only** probability from the start
of turn 2, after its normal draw, is:

| Ramp cards currently in hand | Success probability |
| --- | --- |
| Any already complete valid pair | 1 |
| fyc present, lfs and ret absent | `(d_lfs + d_ret) / D` |
| lfs present, fyc and ret absent | `(d_fyc + d_ret) / D` |
| Exactly one ret, no fyc/lfs, crab played | `d_ret / D` |
| Everything else | 0 |

`D = sum(d)`; a draw with `D = 0` cannot find a partner. Multiple copies of
only fyc or only lfs still use the corresponding single-type row.
The first spell's draw can complete a pair; the second spell's draw cannot
retroactively supply a missing second spell.

## 4. Finish with Empyrean

For ret + ret on crab, there is only one ramp-triggered draw, from the first
ret. After the second ret, the next draw is the normal turn-3 draw.

After both ramps and all applicable ramp draws resolve:

```text
V(s) = (1, 1)                         if Empyrean is already held
V(s) = (1, d_Empyrean / sum(d))       otherwise.
```

The fraction accounts for the normal turn-3 draw. If the deck is empty and no
Empyrean is held, use zero for the second component. Failed branches have
`V(s) = (0, 0)`.

Finally:

```text
(P_ramp, P_full) = sum_h P(h) V(s_h)
P(Empyrean by turn 3 | ramp success) = P_full / P_ramp.
```

The conditional probability is undefined if `P_ramp = 0`.
Both `P_ramp` and `P_full` include the turn-1 two-drop requirement.
Do not add the four pair probabilities: hands can satisfy multiple pairs.
Do not multiply `P_ramp` by an independent generic Empyrean probability:
the hand composition and the number of bonus draws are correlated with ramp
success.

## Default results

| Event | Probability |
| --- | ---: |
| Turn-1 two-drop | 86.7641% |
| Turn-1 two-drop and two legal turn-2 ramps | 53.6272% |
| Same sequence and Empyrean by turn 3 | 32.5125% |
| Empyrean by turn 3, conditional on ramp success | 60.6269% |

Run `python -m src.nasus` to reproduce these results. The exhaustive tests
independently enumerate small deck orders and legal play sequences, including
the forbidden ret-into-fyc/lfs case.
