# diff-merge-3way

A three-way line-based text merge: given a common ancestor ("base")
and two independently edited versions ("ours" and "theirs"), produces
a merged result and flags a conflict only where both sides actually
changed the same region in different, incompatible ways - the same
basic algorithm behind `git merge` and the classic `diff3` tool.

## Decisions worth knowing

- **A conflict is flagged only on the region between "stable
  anchors"** - base lines that *both* sides left completely
  untouched. Everything between two consecutive anchors is one
  "hunk": if only one side changed it, that side's version wins; if
  both sides changed it identically, that's agreement, not a
  conflict; only when both sides changed it to something different
  is it a genuine conflict.
- **An insertion adjacent to a change on the other side, with no
  stable anchor line separating them, is grouped into the same hunk
  and conflicts - even though the edits don't overlap character for
  character.** This is not a bug; it's how line-based 3-way merge
  fundamentally works (and how real `git merge`/`diff3` behave too):
  the merge can only resolve at the granularity of hunks its own
  diff identifies, and without an unchanged line to anchor on
  between two edits, they're indistinguishable from a single
  overlapping change.
- **Both sides making the identical edit independently is explicitly
  not a conflict** - common in practice (e.g. two branches both
  applying the same hotfix), and checked directly rather than left
  to fall through to a false conflict.

## Usage

```python
from diff_merge_3way import merge

result = merge(base_lines, our_lines, their_lines)
if result.has_conflicts:
    print("\n".join(result.lines))  # includes <<<<<<< / ======= / >>>>>>> markers
else:
    write_file(result.lines)
```

## Tests

`pytest` (10 tests) plus an end-to-end demo: a realistic config-file
merge where both branches each edit a disjoint, separately-anchored
section cleanly (version bump vs. a debug-flag flip vs. a timeout
change), a genuine same-line conflict, and a deliberately
constructed adjacent-insertion-vs-change case demonstrating the
documented hunk-granularity limitation above.

- `test_both_sides_making_the_same_edit_is_not_a_conflict` is the
  direct regression coverage for the identical-edit-is-not-a-
  conflict decision.
- `test_both_sides_changing_the_same_line_differently_conflicts` and
  `test_conflict_markers_bracket_the_correct_content_in_order` cover
  genuine conflict detection and marker placement.
- The demo's adjacent-insertion case is the documented coverage for
  the hunk-granularity limitation - deliberately demonstrated rather
  than silently left undiscovered.

## Known limitations

- Resolves conflicts only at the granularity of hunks determined by
  the stable-anchor algorithm above - an insertion with no
  unchanged line separating it from an unrelated nearby change on
  the other side will conflict, even though a smarter (e.g.
  character-level) merge might resolve it cleanly.
- No recursive or character-level merge within a conflicting hunk -
  a conflict's two sides are always presented as whole line ranges,
  never further diffed against each other.
- Line-based only; this does not understand the syntax of any
  particular file format (code, JSON, YAML), so a conflict is purely
  about which lines changed, not about semantic equivalence.
