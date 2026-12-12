// Zig 0.17.1: zig build-exe day07/part2_fast.zig -O ReleaseFast -femit-bin=day07/__pycache__/part2_zig
// Usage: part2_zig INPUT [TARGET=X] [BENCHMARK_REPETITIONS=1]
// Numerical sparse elimination with the target column last; uses f64.
const std = @import("std");
const Allocator = std.mem.Allocator;
const Term = struct { variable: usize, coefficient: f64 };
const Row = struct {
    terms: std.ArrayList(Term) = .empty,
    point: [2]f64 = .{ 0, 0 },
};

fn lessTerm(_: void, a: Term, b: Term) bool {
    return a.variable < b.variable;
}

fn parsePoint(text: []const u8) ![2]f64 {
    const comma = std.mem.indexOfScalar(u8, text, ',') orelse return error.InvalidPoint;
    return .{
        try std.fmt.parseFloat(f64, text[0..comma]),
        try std.fmt.parseFloat(f64, text[comma + 1 ..]),
    };
}

const System = struct {
    names: std.StringHashMapUnmanaged(usize) = .empty,
    rows: std.ArrayList(Row) = .empty,
    references: []std.ArrayList(usize) = &.{},

    fn id(self: *System, allocator: Allocator, name: []const u8) !usize {
        const entry = try self.names.getOrPut(allocator, name);
        if (!entry.found_existing) entry.value_ptr.* = self.names.count() - 1;
        return entry.value_ptr.*;
    }

    fn parse(allocator: Allocator, text: []const u8) !System {
        var self: System = .{};
        var lines = std.mem.tokenizeAny(u8, text, "\r\n");
        while (lines.next()) |line| {
            const separator = std.mem.indexOf(u8, line, " is ") orelse return error.InvalidInstruction;
            const name = try self.id(allocator, line[0..separator]);
            const instruction = line[separator + 4 ..];
            var row: Row = .{};
            if (std.mem.startsWith(u8, instruction, "at ")) {
                row.point = try parsePoint(instruction[3..]);
                try row.terms.append(allocator, .{ .variable = name, .coefficient = 1 });
            } else if (std.mem.startsWith(u8, instruction, "between ")) {
                const separator2 = std.mem.indexOf(u8, instruction, " and ") orelse return error.InvalidInstruction;
                const first = try self.id(allocator, instruction[8..separator2]);
                const second = try self.id(allocator, instruction[separator2 + 5 ..]);
                try row.terms.appendSlice(allocator, &.{
                    .{ .variable = name, .coefficient = 2 },
                    .{ .variable = first, .coefficient = -1 },
                    .{ .variable = second, .coefficient = -1 },
                });
            } else {
                const from = std.mem.indexOf(u8, instruction, " from ") orelse return error.InvalidInstruction;
                row.point = try parsePoint(instruction[0..from]);
                const source = try self.id(allocator, instruction[from + 6 ..]);
                try row.terms.appendSlice(allocator, &.{
                    .{ .variable = name, .coefficient = 1 },
                    .{ .variable = source, .coefficient = -1 },
                });
            }
            std.mem.sort(Term, row.terms.items, {}, lessTerm);
            var count: usize = 0;
            for (row.terms.items) |term| {
                if (count > 0 and row.terms.items[count - 1].variable == term.variable) {
                    row.terms.items[count - 1].coefficient += term.coefficient;
                } else {
                    row.terms.items[count] = term;
                    count += 1;
                }
            }
            var nonzero: usize = 0;
            for (row.terms.items[0..count]) |term| {
                if (term.coefficient == 0) continue;
                row.terms.items[nonzero] = term;
                nonzero += 1;
            }
            row.terms.items.len = nonzero;
            try self.rows.append(allocator, row);
        }
        self.references = try allocator.alloc(std.ArrayList(usize), self.names.count());
        @memset(self.references, .empty);
        for (self.rows.items, 0..) |row, index| {
            for (row.terms.items) |term| try self.references[term.variable].append(allocator, index);
        }
        return self;
    }

    fn lessRow(self: *const System, a: usize, b: usize) bool {
        const sa = self.rows.items[a].terms.items.len;
        const sb = self.rows.items[b].terms.items.len;
        return if (sa == sb) a < b else sa < sb;
    }

    // All temporary allocations belong to a caller-owned arena, reset per solve.
    fn solve(self: *const System, allocator: Allocator, target: usize) ![2]f64 {
        const count = self.names.count();
        const seen_variables = try allocator.alloc(bool, count);
        const seen_rows = try allocator.alloc(bool, self.rows.items.len);
        @memset(seen_variables, false);
        @memset(seen_rows, false);
        var pending: std.ArrayList(usize) = .empty;
        var selected: std.ArrayList(usize) = .empty;
        try pending.append(allocator, target);
        seen_variables[target] = true;
        while (pending.pop()) |variable| {
            for (self.references[variable].items) |index| {
                if (seen_rows[index]) continue;
                seen_rows[index] = true;
                try selected.append(allocator, index);
                for (self.rows.items[index].terms.items) |term| {
                    if (seen_variables[term.variable]) continue;
                    seen_variables[term.variable] = true;
                    try pending.append(allocator, term.variable);
                }
            }
        }
        std.mem.sort(usize, selected.items, self, lessRow);
        const basis = try allocator.alloc(Row, count + 1);
        @memset(basis, .{});
        var scratch: std.ArrayList(Term) = .empty;
        for (selected.items) |index| {
            const original = self.rows.items[index];
            var row: Row = .{ .point = original.point };
            try row.terms.appendSlice(allocator, original.terms.items);
            for (row.terms.items) |*term| {
                if (term.variable == target) term.variable = count;
            }
            std.mem.sort(Term, row.terms.items, {}, lessTerm);
            while (row.terms.items.len > 0) {
                const pivot = row.terms.items[0].variable;
                const previous = &basis[pivot];
                if (previous.terms.items.len == 0) {
                    const scale = row.terms.items[0].coefficient;
                    for (row.terms.items) |*term| term.coefficient /= scale;
                    row.point[0] /= scale;
                    row.point[1] /= scale;
                    previous.* = row;
                    break;
                }
                const factor = row.terms.items[0].coefficient;
                scratch.clearRetainingCapacity();
                try scratch.ensureTotalCapacity(allocator, row.terms.items.len + previous.terms.items.len);
                var a: usize = 1;
                var b: usize = 1;
                while (a < row.terms.items.len or b < previous.terms.items.len) {
                    var term: Term = undefined;
                    if (b == previous.terms.items.len or (a < row.terms.items.len and
                        row.terms.items[a].variable < previous.terms.items[b].variable))
                    {
                        term = row.terms.items[a];
                        a += 1;
                    } else if (a == row.terms.items.len or previous.terms.items[b].variable < row.terms.items[a].variable) {
                        term = previous.terms.items[b];
                        term.coefficient *= -factor;
                        b += 1;
                    } else {
                        term = row.terms.items[a];
                        term.coefficient -= factor * previous.terms.items[b].coefficient;
                        a += 1;
                        b += 1;
                    }
                    if (@abs(term.coefficient) > 1e-12) scratch.appendAssumeCapacity(term);
                }
                std.mem.swap(std.ArrayList(Term), &row.terms, &scratch);
                row.point[0] -= factor * previous.point[0];
                row.point[1] -= factor * previous.point[1];
                if (row.terms.items.len == 0 and (@abs(row.point[0]) > 1e-7 or @abs(row.point[1]) > 1e-7))
                    return error.InconsistentEquations;
            }
        }
        if (basis[count].terms.items.len == 0) return error.TargetNotUniquelyDetermined;
        return basis[count].point;
    }
};

pub fn main(init: std.process.Init) !void {
    const allocator = init.arena.allocator();
    const args = try init.minimal.args.toSlice(allocator);
    const path = if (args.len > 1) args[1] else "day07/input.txt";
    const target_name = if (args.len > 2) args[2] else "X";
    const repetitions = if (args.len > 3) try std.fmt.parseInt(usize, args[3], 10) else 1;
    if (repetitions == 0) return error.InvalidRepetitions;
    const text = try std.Io.Dir.cwd().readFileAlloc(init.io, path, allocator, .unlimited);
    const system = try System.parse(allocator, text);
    const target = system.names.get(target_name) orelse return error.UnknownTarget;
    var scratch_arena = std.heap.ArenaAllocator.init(init.gpa);
    defer scratch_arena.deinit();
    const start = std.Io.Clock.awake.now(init.io);
    var point: [2]f64 = undefined;
    for (0..repetitions) |_| {
        _ = scratch_arena.reset(.retain_capacity);
        point = try system.solve(scratch_arena.allocator(), target);
    }
    const elapsed = start.durationTo(std.Io.Clock.awake.now(init.io)).toNanoseconds();
    const x: i64 = @intFromFloat(@round(point[0]));
    const y: i64 = @intFromFloat(@round(point[1]));
    var buffer: [256]u8 = undefined;
    const output = try std.fmt.bufPrint(&buffer, "{d},{d}\n", .{ x, y });
    try std.Io.File.stdout().writeStreamingAll(init.io, output);
    if (repetitions > 1) {
        const microseconds = @as(f64, @floatFromInt(elapsed)) / 1000 / @as(f64, @floatFromInt(repetitions));
        const report = try std.fmt.bufPrint(&buffer, "{d:.3} microseconds per solve ({d} repetitions)\n", .{ microseconds, repetitions });
        try std.Io.File.stderr().writeStreamingAll(init.io, report);
    }
}
