"""Determinants, Cramer's rule, and bases of a matrix's column and null spaces."""

TOL = 1e-9


def det(a):
    """The determinant of a square matrix, by cofactor expansion along its first row."""
    if len(a) == 1:
        return a[0][0]
    total = 0
    for j, entry in enumerate(a[0]):
        minor = [row[:j] + row[j + 1:] for row in a[1:]]
        total += (-1) ** j * entry * det(minor)
    return total


def cramer(a, b):
    """The solution of A·x = b by Cramer's rule, or None when det(A) = 0."""
    d = det(a)
    if abs(d) < TOL:
        return None
    x = []
    for j in range(len(a)):
        replaced = [row[:j] + [b[i]] + row[j + 1:] for i, row in enumerate(a)]
        x.append(det(replaced) / d)
    return x


def rref(a):
    """(R, pivots): the reduced row echelon form of A and its pivot columns (from 0)."""
    r = [[float(x) for x in row] for row in a]
    pivots = []
    row = 0
    for col in range(len(r[0])):
        if row == len(r):
            break
        best = max(range(row, len(r)), key=lambda i: abs(r[i][col]))
        if abs(r[best][col]) < TOL:
            continue
        r[row], r[best] = r[best], r[row]
        lead = r[row][col]
        r[row] = [x / lead for x in r[row]]
        for i in range(len(r)):
            if i != row:
                factor = r[i][col]
                r[i] = [x - factor * y for x, y in zip(r[i], r[row])]
        pivots.append(col)
        row += 1
    return r, pivots


def column_space(a):
    """A basis of col(A): the pivot columns of A itself."""
    _, pivots = rref(a)
    return [[row[j] for row in a] for j in pivots]


def null_space(a):
    """A basis of null(A): one vector per free column."""
    r, pivots = rref(a)
    n = len(a[0])
    basis = []
    for free in (j for j in range(n) if j not in pivots):
        v = [0.0] * n
        v[free] = 1.0
        for i, p in enumerate(pivots):
            v[p] = -r[i][free]
        basis.append(v)
    return basis
