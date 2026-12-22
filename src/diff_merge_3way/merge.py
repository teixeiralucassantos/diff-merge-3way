"""A three-way line-based merge: given a common ancestor ("base") and
two independently edited versions ("ours" and "theirs"), produces a
merged result, flagging a conflict only where both sides actually
changed the same region of the base in different, incompatible ways
- not merely where either side changed anything."""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

__all__ = ["MergeResult", "merge"]

_CONFLICT_START = "<<<<<<< ours"
_CONFLICT_MIDDLE = "======="
_CONFLICT_END = ">>>>>>> theirs"


@dataclass
class MergeResult:
    lines: list[str]
    has_conflicts: bool


def _build_index_map(base: list[str], other: list[str]) -> dict[int, int]:
    """Maps every base index that SequenceMatcher recognizes as
    unchanged to the corresponding index in `other` - the anchor
    points the merge is built around."""
    matcher = SequenceMatcher(None, base, other, autojunk=False)
    mapping: dict[int, int] = {}
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            mapping[block.a + k] = block.b + k
    return mapping


def merge(base: list[str], ours: list[str], theirs: list[str]) -> MergeResult:
    ours_map = _build_index_map(base, ours)
    theirs_map = _build_index_map(base, theirs)

    # A "stable anchor" is a base line that BOTH sides left
    # completely untouched - these are the fixed points the merge
    # can trust, since neither side's edits could have altered them.
    # Everything between two consecutive anchors is one "hunk" that
    # at least one side touched.
    stable_anchors = sorted(k for k in ours_map if k in theirs_map)

    # Virtual sentinels bound the first and last hunks, using -1/len
    # as positions that naturally slice correctly at the sequence
    # edges with Python's slicing semantics.
    anchors = [(-1, -1, -1)] + [(k, ours_map[k], theirs_map[k]) for k in stable_anchors] + [
        (len(base), len(ours), len(theirs))
    ]

    merged_lines: list[str] = []
    has_conflicts = False

    for (prev_base, prev_ours, prev_theirs), (curr_base, curr_ours, curr_theirs) in zip(
        anchors, anchors[1:]
    ):
        hunk_base = base[prev_base + 1 : curr_base]
        hunk_ours = ours[prev_ours + 1 : curr_ours]
        hunk_theirs = theirs[prev_theirs + 1 : curr_theirs]

        if hunk_ours == hunk_base:
            # Only theirs changed this hunk (or neither did).
            merged_lines.extend(hunk_theirs)
        elif hunk_theirs == hunk_base:
            # Only ours changed this hunk.
            merged_lines.extend(hunk_ours)
        elif hunk_ours == hunk_theirs:
            # Both sides made the identical change independently -
            # not a conflict, just agreement.
            merged_lines.extend(hunk_ours)
        else:
            has_conflicts = True
            merged_lines.append(_CONFLICT_START)
            merged_lines.extend(hunk_ours)
            merged_lines.append(_CONFLICT_MIDDLE)
            merged_lines.extend(hunk_theirs)
            merged_lines.append(_CONFLICT_END)

        if curr_base < len(base):
            # The anchor line itself: untouched by both sides, so it
            # passes through unchanged.
            merged_lines.append(base[curr_base])

    return MergeResult(lines=merged_lines, has_conflicts=has_conflicts)
