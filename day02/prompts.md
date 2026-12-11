For Part 1, treat the waypoints as the infinitely repeating sequence `roygbv`. Pre-bake a map of all 36 ordered pairs of colors to forward travel distances, with `(r, r)` equal to 6 and `(r, o)` equal to 1. For each instruction, look up the distance from the current waypoint to the destination and add it to an accumulator.

For Part 2, group instructions by color to make the furthest available jump at each step. Count each letter in a single pass and process groups in `r, v, b, g, y, o` order. Initially propose summing `(count - 1) * 6` for every color and adding `5 * 5` for the five transitions. Explicitly assume all six letters are present and acknowledge that missing letters will cause failures.

Test after the initial Part 2 implementation: FAIL on the all-colors example. Identify that red must contribute `r_count * 6`, without subtracting one, since the robot starts at red.

Replace the fixed `5 * 5` transition contribution with individual accumulations that account for missing colors. From red, add 5 if violet is present, otherwise 4 if blue is present, and continue similarly. From violet, add 5 if blue is present, otherwise 4 if green is present, and so on through the group order.

Tests after the missing-color transition revision: FAIL on examples. Identify that `(count - 1) * 6` must not be applied when the count is zero. Skip that contribution for absent colors.

Request a discussion of the solution's complexity, including the single counting pass, fixed-size color loops, and memory use.

Final runs: PASS for both parts after the Part 2 revisions, as subsequently confirmed by the user.
