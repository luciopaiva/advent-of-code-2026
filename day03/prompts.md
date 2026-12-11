For Part 2, expand the Part 1 approach to include rotated squares. Treat each tree as a `top_left` pivot and try every `top_right` tree in its bottom-right quadrant: columns from `column + 1` to the grid width, and rows from the pivot's row to the grid height. Derive `bottom_right` and `bottom_left` from the `dx` and `dy` between the first two points. Count the square when both remaining corners are within the grid and contain trees.

Try the straight squares on the pivot's row first, then move down one row at a time to try angled squares. This was already implemented in `part2.py`; check its syntax and run it.

Review the approach and suggest possible changes. Apply the suggested row-first loop order, with `top_right_y` outside `top_right_x`, and extract the repeated bounds-and-tree checks into a `has_tree()` helper.
