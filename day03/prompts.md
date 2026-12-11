For Part 1, load the map into a boolean matrix, with true indicating a tree. Scan rows from top to bottom and columns from left to right. For each tree, scan farther right in the same row for a second tree. Use their horizontal distance as the square's side length, check for a tree that far south of the first tree, then check the expected bottom-right corner. Increment the square counter when both exist, and continue scanning for further right-hand trees before moving to the next starting tree. Describe this as O(n³) time for a square map of side n.

Ask whether a more efficient algorithm exists, initially requesting only an answer without revealing it. Then ask how much better its Big O bound can be, and how using machine words would help here. The assistant suggests representing rows as bits, ANDing two rows separated by the proposed side length, then ANDing the shared bits with a shifted copy to identify squares.

Request an implementation of the assistant-suggested bitwise solution for review. Keep it in a separate file alongside the original approach.

For Part 2, expand the Part 1 approach to include rotated squares. Treat each tree as a `top_left` pivot and try every `top_right` tree in its bottom-right quadrant: columns from `column + 1` to the grid width, and rows from the pivot's row to the grid height. Derive `bottom_right` and `bottom_left` from the `dx` and `dy` between the first two points. Count the square when both remaining corners are within the grid and contain trees.

Try the straight squares on the pivot's row first, then move down one row at a time to try angled squares. This was already implemented in `part2.py`; check its syntax and run it.

Review the approach and suggest possible changes. Apply the suggested row-first loop order, with `top_right_y` outside `top_right_x`, and extract the repeated bounds-and-tree checks into a `has_tree()` helper.

Final runs: PASS for both parts, as subsequently confirmed by the user.

Note: used https://virtual-graph-paper.com/ to help me visualize the rotations.
