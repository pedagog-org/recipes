"""What the tests compare against (students never see this directory)."""

TOL = 1e-6


def close(x, y):
    return abs(x - y) < TOL


def same(u, v):
    return len(u) == len(v) and all(close(x, y) for x, y in zip(u, v))


def times(a, v):
    return [sum(x * y for x, y in zip(row, v)) for row in a]


def rref(a):
    """(R, pivots) by Gauss-Jordan elimination with partial pivoting."""
    r = [[float(x) for x in row] for row in a]
    pivots, row = [], 0
    for col in range(len(r[0])):
        if row == len(r):
            break
        best = max(range(row, len(r)), key=lambda i: abs(r[i][col]))
        if abs(r[best][col]) < TOL:
            continue
        r[row], r[best] = r[best], r[row]
        r[row] = [x / r[row][col] for x in r[row]]
        for i in range(len(r)):
            if i != row:
                r[i] = [x - r[i][col] * y for x, y in zip(r[i], r[row])]
        pivots.append(col)
        row += 1
    return r, pivots


def rank(a):
    return len(rref(a)[1]) if a else 0
