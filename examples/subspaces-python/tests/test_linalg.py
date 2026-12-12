from pedagog_pytest import (
    AFTER_PUBLISH, ExtraCredit, Rubric, Score, item, number, part, rubric, rubric_item,
)

import linalg
from reference import close, rank, rref, same, times


@rubric_item("det()", points=2, id="det")
@number(1)
def test_det(score: Score):
    with score.check(points=1, reason="a 2×2 matrix"):
        assert close(linalg.det([[2, 1], [5, 3]]), 1), "det([[2, 1], [5, 3]]) should be 1"
    with score.check(points=1, reason="a 3×3 matrix"):
        assert close(linalg.det([[2, 0, 1], [1, 3, 2], [1, 1, 1]]), 0), "this 3×3 matrix is singular"


# ---- 2: one rubric, used for two sizes of system ----------------------------

class Solves(Rubric):                                   # 3 points
    shape: Score = item("one number per unknown", points=1)
    solution: Score = item("x solves A·x = b", points=2)


class Cramer(Rubric):
    two: Solves = part("2×2 systems")
    three: Solves = part("3×3 systems", worth=6)        # the same rubric, worth twice as much
    singular: Score = item("returns None when det(A) = 0", points=1)


def grade_solves(scores: Solves, systems):
    for a, b in systems:
        x = None
        with scores.shape.check(points=1 / len(systems), reason=f"A = {a}"):
            x = list(linalg.cramer(a, b))
            assert len(x) == len(a), f"A has {len(a)} unknowns; cramer() returned {len(x)} numbers"
        with scores.solution.check(points=2 / len(systems), reason=f"A = {a}, b = {b}"):
            assert x is not None, "cramer() returned no solution to check"
            assert same(times(a, x), b), "A·x isn't b"


@rubric(Cramer, id="cramer", name="cramer()")
@number(2)
def test_cramer(scores: Cramer):
    grade_solves(scores.two, [([[2, 1], [5, 3]], [1, 2]), ([[1, 2], [3, 4]], [5, 6])])
    grade_solves(scores.three, [
        ([[2, 0, 1], [1, 3, 2], [1, 1, 2]], [3, 6, 4]),
        ([[1, 2, 3], [0, 1, 4], [5, 6, 0]], [1, 0, 2]),
    ])
    with scores.singular.check(reason="a singular 2×2 system"):
        assert linalg.cramer([[1, 2], [2, 4]], [1, 2]) is None, "det(A) = 0 here, so there's no unique solution"


# ---- 3: bases of the subspaces, one rubric graded on four matrices -----------

class Spans(Rubric):                                    # 3 points
    count: Score = item("has rank(A) vectors", points=1)
    each: Score = item("each vector is a pivot column of A", points=2)


class ColumnSpace(Rubric):                              # 4 points
    pivots: Score = item("rref() reports the pivot columns", points=1)
    spans: Spans = part("The basis spans col(A)")


class NullSpace(Rubric):                                # 4 points
    count: Score = item("has n − rank(A) vectors", points=1)
    each: Score = item("A·v = 0 for each vector", points=2)
    independent: Score = item("the vectors are independent", points=1)


class Bases(Rubric):                                    # 8 points
    col: ColumnSpace = part("Column space")
    null: NullSpace = part("Null space")


class Echelon(Rubric):                                  # 3 points
    reduced: Score = item("rref(A) is the reduced echelon form", points=2)
    pivots: Score = item("and names its pivot columns", points=1)


class AllBases(Rubric):                                 # 1 + 8 + 4 + 4 = 17 points (2 more are extra credit)
    a: Bases = part("A (the matrix in the handout)")
    b: Bases = part("B (more columns than rows)", worth=4)
    # Graded on a matrix students don't get: its score and feedback wait for
    # the release, and until then it isn't part of the totals they see.
    c: Bases = part("C (shown when results are released)", worth=4, score=AFTER_PUBLISH, feedback=AFTER_PUBLISH)
    d: Bases = part("D (rank 1)", worth=2, extra_credit=ExtraCredit.BONUS)


class Subspaces(Rubric):                                # 20 points
    echelon: Echelon = part("Part A: row reduction")
    bases: AllBases = part("Part B: bases of the subspaces", points=1)


A = [[1, 2, 0, 1], [2, 4, 1, 4], [3, 6, 1, 5]]
B = [[1, 0, 2, 1], [0, 1, 1, 0]]
C = [[2, 1, 3], [4, 2, 6], [1, 0, 1], [0, 1, 1]]
D = [[1, 2, 3], [2, 4, 6], [3, 6, 9]]


def vectors(n):
    return "1 vector" if n == 1 else f"{n} vectors"


def grade_bases(scores: Bases, m):
    reduced, pivots = rref(m)
    r, n = len(pivots), len(m[0])
    columns = [[row[j] for row in m] for j in pivots]

    with scores.col.pivots.check(reason=f"pivot columns {pivots}"):
        assert list(linalg.rref(m)[1]) == pivots, "rref() names other pivot columns"
    basis = []
    with scores.col.spans.count.check(reason=vectors(r)):
        basis = [list(v) for v in linalg.column_space(m)]
        assert len(basis) == r, f"rank(A) = {r}, but column_space() returned {vectors(len(basis))}"
    for j, v in enumerate(basis, start=1):
        with scores.col.spans.each.check(points=2 / len(basis), reason=f"vector {j}"):
            assert any(same(v, c) for c in columns), f"vector {j} isn't a pivot column of the matrix"

    kernel = []
    with scores.null.count.check(reason=vectors(n - r)):
        kernel = [list(v) for v in linalg.null_space(m)]
        assert len(kernel) == n - r, f"n − rank(A) = {n - r}, but null_space() returned {vectors(len(kernel))}"
    for j, v in enumerate(kernel, start=1):
        with scores.null.each.check(points=2 / len(kernel), reason=f"vector {j}"):
            assert any(not close(x, 0) for x in v), f"vector {j} is the zero vector"
            assert same(times(m, v), [0] * len(m)), f"A·v isn't zero for vector {j}"
    with scores.null.independent.check(reason="rank of the vectors"):
        assert kernel and rank(kernel) == len(kernel), "the vectors aren't independent"


@rubric(Subspaces, id="subspaces", name="Subspaces")
@number(3)
def test_subspaces(scores: Subspaces):
    reduced, pivots = rref(A)
    with scores.echelon.reduced.check(reason="rref(A)"):
        got = [list(row) for row in linalg.rref(A)[0]]
        assert len(got) == len(reduced) and all(same(g, e) for g, e in zip(got, reduced)), "rref(A) isn't the reduced echelon form"
    with scores.echelon.pivots.check(reason=f"pivot columns {pivots}"):
        assert list(linalg.rref(A)[1]) == pivots, "rref(A) names other pivot columns"

    with scores.bases.check(points=1, reason="column_space() and null_space() return lists of vectors"):   # the part's own point
        for basis in (linalg.column_space(A), linalg.null_space(A)):
            assert all(len(list(v)) > 0 for v in basis), "a basis is a list of vectors"
    grade_bases(scores.bases.a, A)
    grade_bases(scores.bases.b, B)
    grade_bases(scores.bases.c, C)
    grade_bases(scores.bases.d, D)
