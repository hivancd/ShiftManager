## TEST CASES

### Basic cases

* Create Doctor
* Update Doctor
* Visualize Doctors, make sure you can scroll in case of overflow
* Delete Doctor
* Make sure doctors don't work in their free days
* Make sure doctors have a weekly limit
* Make sure distribution is fair

### Possible add-ons

* Make sure to distribute weekends more fairly, perhaps putting weight on the days

### ChatGpt examples

1. Baseline / Happy-Path Scenarios
1.1 Equal distribution, no constraints

Input

Doctors: 12

Shifts: 24 identical 8h shifts

No unavailable days

No pre-assigned shifts

Expected

Each doctor gets exactly 2 shifts

No doctor differs from the mean by more than 0

Purpose

Validates core fairness logic without constraints.

1.2 Uneven division

Input

Doctors: 12

Shifts: 21

No constraints

Expected

9 doctors get 2 shifts

3 doctors get 1 shift

Difference between max and min ≤ 1

Purpose

Verifies correct handling of remainders.

1.3 Preloaded historical imbalance

Input

Doctors: A–L

Historical shifts:

A–C: 5 shifts each

D–L: 2 shifts each

New shifts to assign: 12

Expected

Doctors D–L are prioritized

Doctors A–C receive 0 or fewer new shifts than others

Final totals are as balanced as possible

Purpose

Confirms that historical load is respected.

2. Availability Constraints
2.1 Single-day unavailability

Input

Doctor X unavailable on Day 3

One shift on Day 3

Expected

Doctor X is never assigned to that shift

System does not fail or reassign incorrectly

2.2 Multiple doctors unavailable on same day

Input

10 doctors

8 unavailable on Day 5

2 shifts on Day 5

Expected

Only the 2 available doctors are assigned

If insufficient doctors, system raises a controlled error or warning

Purpose

Ensures correct detection of infeasible schedules.

2.3 Doctor unavailable for entire period

Input

Doctor Y unavailable for all days

Expected

Doctor Y receives 0 shifts

Other doctors absorb workload fairly

Optional warning: “Doctor Y never available”

3. Structural Edge Cases
3.1 No doctors

Input

Doctors: []

Shifts: >0

Expected

Immediate error with clear message

No partial results

3.2 No shifts

Input

Doctors: >0

Shifts: 0

Expected

Empty assignment

No errors

3.3 One doctor

Input

Doctors: 1

Shifts: 10

Expected

Doctor gets all shifts (unless unavailable)

Useful to confirm trivial correctness

4. Fairness and Tie-Breaking
4.1 Deterministic tie-breaking

Input

Several doctors with equal eligibility and load

Expected

Tie-breaking follows a defined rule:

alphabetical order, or

rotating priority, or

randomized with fixed seed

Purpose

Prevents accidental bias or non-reproducible results.

4.2 Randomized fairness (if applicable)

If randomness is used:

Run the same input 1,000 times

Collect assignment frequencies

Expected

No doctor is systematically favored

Distribution converges statistically

5. Temporal Constraints (if relevant)
5.1 Consecutive shifts rule

Input

Rule: no doctor can work two consecutive days

7 days, 7 shifts, 3 doctors

Expected

Constraint always respected

If impossible, system reports infeasibility

5.2 Maximum shifts per week

Input

Max 3 shifts/week per doctor

One doctor already has 3 historical shifts

Expected

That doctor receives none in the current week

6. Data Mutation Scenarios (App-Level)
6.1 Doctor removed mid-configuration

Input

Doctor Z removed after availability is defined

Expected

All references to Z are cleaned up

No dangling assignments

6.2 Doctor renamed

Input

Doctor ID unchanged, name updated

Expected

Historical shifts and constraints remain attached correctly

Design note

Use immutable IDs internally, not names.

7. Stress and Scale Tests
7.1 Large scale

Input

300 doctors

10,000 shifts

Random unavailability (10–20%)

Expected

Runtime within acceptable bounds

No constraint violations

Memory usage stable

7.2 Worst-case constraint density

Input

Many overlapping unavailability rules

Minimal degrees of freedom

Expected

Either:

a valid solution, or

a clear explanation of why no solution exists

8. Validation & Invariants (Highly Recommended)

You should assert these in every test:

No doctor assigned on unavailable days

Total assigned shifts = total shifts requested

Fairness invariant:

max(total_shifts_per_doctor) 
− min(total_shifts_per_doctor) ≤ 1


(unless constrained otherwise)