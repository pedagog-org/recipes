"""Determinants, Cramer's rule, and bases of a matrix's column and null spaces.

Matrices are lists of rows, e.g. [[1, 2], [3, 4]]; vectors are lists of numbers.
"""


def det(a):
    """The determinant of a square matrix."""
    raise NotImplementedError


def cramer(a, b):
    """The solution of A·x = b by Cramer's rule (a list), or None when det(A) = 0."""
    raise NotImplementedError


def rref(a):
    """(R, pivots): the reduced row echelon form of A and its pivot columns (from 0)."""
    raise NotImplementedError


def column_space(a):
    """A basis of col(A), as a list of vectors: the pivot columns of A itself."""
    raise NotImplementedError


def null_space(a):
    """A basis of null(A), as a list of vectors."""
    raise NotImplementedError
