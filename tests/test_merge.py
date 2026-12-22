from diff_merge_3way import merge


class TestNoChanges:
    def test_identical_versions_produce_no_conflicts(self):
        base = ["a", "b", "c"]
        result = merge(base, list(base), list(base))
        assert not result.has_conflicts
        assert result.lines == base


class TestNonOverlappingChanges:
    def test_changes_to_different_lines_both_apply_cleanly(self):
        base = ["line1", "line2", "line3", "line4", "line5"]
        ours = ["line1", "OURS-CHANGE", "line3", "line4", "line5"]
        theirs = ["line1", "line2", "line3", "THEIRS-CHANGE", "line5"]
        result = merge(base, ours, theirs)
        assert not result.has_conflicts
        assert result.lines == ["line1", "OURS-CHANGE", "line3", "THEIRS-CHANGE", "line5"]

    def test_only_one_side_changed_anything(self):
        base = ["a", "b", "c"]
        ours = ["a", "CHANGED", "c"]
        theirs = list(base)
        result = merge(base, ours, theirs)
        assert not result.has_conflicts
        assert result.lines == ["a", "CHANGED", "c"]

    def test_an_insertion_by_only_one_side(self):
        base = ["a", "b"]
        ours = ["a", "NEW", "b"]
        theirs = list(base)
        result = merge(base, ours, theirs)
        assert not result.has_conflicts
        assert result.lines == ["a", "NEW", "b"]

    def test_a_deletion_by_only_one_side(self):
        base = ["a", "b", "c"]
        ours = ["a", "c"]
        theirs = list(base)
        result = merge(base, ours, theirs)
        assert not result.has_conflicts
        assert result.lines == ["a", "c"]


class TestIdenticalChangesOnBothSides:
    def test_both_sides_making_the_same_edit_is_not_a_conflict(self):
        base = ["line1", "line2", "line3"]
        ours = ["line1", "SAME-EDIT", "line3"]
        theirs = ["line1", "SAME-EDIT", "line3"]
        result = merge(base, ours, theirs)
        assert not result.has_conflicts
        assert result.lines == ours


class TestConflicts:
    def test_both_sides_changing_the_same_line_differently_conflicts(self):
        base = ["line1", "line2", "line3"]
        ours = ["line1", "OURS-VERSION", "line3"]
        theirs = ["line1", "THEIRS-VERSION", "line3"]
        result = merge(base, ours, theirs)
        assert result.has_conflicts
        assert "<<<<<<< ours" in result.lines
        assert "OURS-VERSION" in result.lines
        assert "=======" in result.lines
        assert "THEIRS-VERSION" in result.lines
        assert ">>>>>>> theirs" in result.lines

    def test_conflict_markers_bracket_the_correct_content_in_order(self):
        base = ["a", "b", "c"]
        ours = ["a", "X", "c"]
        theirs = ["a", "Y", "c"]
        result = merge(base, ours, theirs)
        start = result.lines.index("<<<<<<< ours")
        middle = result.lines.index("=======")
        end = result.lines.index(">>>>>>> theirs")
        assert result.lines[start + 1 : middle] == ["X"]
        assert result.lines[middle + 1 : end] == ["Y"]

    def test_both_sides_inserting_different_content_at_the_same_point_conflicts(self):
        base = ["a", "b"]
        ours = ["a", "INSERTED-BY-OURS", "b"]
        theirs = ["a", "INSERTED-BY-THEIRS", "b"]
        result = merge(base, ours, theirs)
        assert result.has_conflicts

    def test_lines_outside_the_conflict_are_still_merged_normally(self):
        base = ["before", "line1", "line2", "after"]
        ours = ["before", "OURS", "line2", "after"]
        theirs = ["before", "THEIRS", "line2", "after"]
        result = merge(base, ours, theirs)
        assert result.lines[0] == "before"
        assert result.lines[-1] == "after"
        assert result.has_conflicts
