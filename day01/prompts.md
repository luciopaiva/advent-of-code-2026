For Part 1, build a hash map from each ID to its occurrence count in one pass. Create a list of the map's IDs, sort it by their counts in descending order, then multiply the first three IDs.

Explore improving the selection step without fully sorting the IDs. Scan the map with a three-entry array initialized to zero. Compare each candidate with the first slot, replacing it if greater; otherwise try the second and then the third. Discard candidates that do not replace any slot. Clarify that comparisons use occurrence counts, not ID values, and use a second three-entry array to retain the corresponding IDs for multiplication.

Test after the replacement-only revision: FAIL, producing different answers from the earlier version. Specific inputs and results are not recorded.

After this failure, identify that a displaced entry must be considered for the slots to its right. Carry the displaced ID and count through the remaining positions, swapping whenever the candidate's count is larger, to preserve the three largest counts seen so far in a single pass.

For Part 2, preserve the Part 1 solution and create a separate file using the same approach, selecting counts in ascending order instead of descending order.

Final runs: PASS for both parts, as subsequently confirmed by the user.
