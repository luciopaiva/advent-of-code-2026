For Part 1, assume the square has an odd side length and sequential IDs from 1 through N. Infer the side length L as the square root of the number of IDs in the completed neighbors map. Parse each connection in both directions, mapping each ID to a collection of neighboring IDs, then find the four corners as the IDs with exactly two neighbors.

Initially consider walking from a corner along nodes with three connections to the next corner, using that walk to determine the side length, then returning to the middle of the side and following the inward path toward the middle of the square. Discard the edge-walking idea in favor of a traversal starting from all four corners.

Use a distances map and an open FIFO, initialized with the four corners at distance zero. Remove the next ID from the FIFO and examine its neighbors. For each neighbor absent from the distances map, record its parent's distance plus one and append it to the FIFO. Describe visiting nodes within L-1 steps of the corners, then specify stopping and returning the latest expanded ID when its distance is L.

Tests after the initial implementation: FAIL on both the example and real input. Both exhaust the FIFO without finding a node at distance L (3 for the example and 41 for the real input).

After these failures, revise the stopping condition to return the first node at distance L-1.

Tests after the stopping-condition revision: PASS on the example, returning the expected ID 6. The real-input run also completes successfully, returning ID 1360; correctness is unverified because no expected answer was supplied.

This approach is O(n) in time, where n is the number of lights.
