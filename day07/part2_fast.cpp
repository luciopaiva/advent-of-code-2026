// clang++ -O3 -std=c++17 day07/part2_fast.cpp -o day07/__pycache__/part2_fast
// Usage: part2_fast INPUT [TARGET=X] [BENCHMARK_REPETITIONS=1]
// Numerical solver for the puzzle input; unlike part2.py, uses doubles.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

struct Term { int variable; double coefficient; };
struct Row {
    std::vector<Term> terms;
    double x = 0, y = 0;
};
struct System {
    std::unordered_map<std::string, int> names;
    std::vector<Row> rows;
    std::vector<std::vector<int>> references;

    int id(const std::string& name) {
        auto [it, inserted] = names.emplace(name, static_cast<int>(names.size()));
        return it->second;
    }

    explicit System(const std::string& text) {
        names.reserve(1024);
        rows.reserve(1024);
        for (size_t start = 0; start < text.size();) {
            auto end = text.find('\n', start);
            if (end == std::string::npos) end = text.size();
            auto line = text.substr(start, end - start);
            start = end + 1;
            if (line.empty()) continue;
            auto separator = line.find(" is ");
            if (separator == std::string::npos) throw std::runtime_error("Invalid instruction");
            int name = id(line.substr(0, separator));
            auto instruction = line.substr(separator + 4);
            Row row;
            if (instruction.compare(0, 3, "at ") == 0) {
                auto comma = instruction.find(',');
                row.x = std::stod(instruction.substr(3, comma - 3));
                row.y = std::stod(instruction.substr(comma + 1));
                row.terms = {{name, 1}};
            } else if (instruction.compare(0, 8, "between ") == 0) {
                auto and_position = instruction.find(" and ");
                row.terms = {{name, 2},
                    {id(instruction.substr(8, and_position - 8)), -1},
                    {id(instruction.substr(and_position + 5)), -1}};
            } else {
                auto comma = instruction.find(',');
                auto from = instruction.find(" from ");
                row.x = std::stod(instruction.substr(0, comma));
                row.y = std::stod(instruction.substr(comma + 1, from - comma - 1));
                row.terms = {{name, 1}, {id(instruction.substr(from + 6)), -1}};
            }
            std::sort(row.terms.begin(), row.terms.end(),
                [](Term a, Term b) { return a.variable < b.variable; });
            std::vector<Term> combined;
            for (auto term : row.terms) {
                if (!combined.empty() && combined.back().variable == term.variable)
                    combined.back().coefficient += term.coefficient;
                else combined.push_back(term);
            }
            combined.erase(std::remove_if(combined.begin(), combined.end(),
                [](Term term) { return term.coefficient == 0; }), combined.end());
            row.terms = std::move(combined);
            rows.push_back(std::move(row));
        }
        references.resize(names.size());
        for (int i = 0; i < static_cast<int>(rows.size()); ++i)
            for (auto term : rows[i].terms) references[term.variable].push_back(i);
    }

    std::pair<double, double> solve(int target) const {
        const int count = static_cast<int>(names.size());
        std::vector<char> seen_variables(count), seen_rows(rows.size());
        std::vector<int> pending{target}, selected;
        seen_variables[target] = true;
        while (!pending.empty()) {
            int variable = pending.back();
            pending.pop_back();
            for (int index : references[variable]) {
                if (seen_rows[index]) continue;
                seen_rows[index] = true;
                selected.push_back(index);
                for (auto term : rows[index].terms) {
                    if (seen_variables[term.variable]) continue;
                    seen_variables[term.variable] = true;
                    pending.push_back(term.variable);
                }
            }
        }
        std::sort(selected.begin(), selected.end(), [&](int a, int b) {
            auto sa = rows[a].terms.size(), sb = rows[b].terms.size();
            return sa != sb ? sa < sb : a < b;
        });
        std::vector<Row> basis(count + 1);
        std::vector<Term> scratch;
        for (int index : selected) {
            Row row = rows[index];
            // Move the target column last so its pivot has no other variables.
            for (auto& term : row.terms)
                if (term.variable == target) term.variable = count;
            std::sort(row.terms.begin(), row.terms.end(),
                [](Term a, Term b) { return a.variable < b.variable; });
            while (!row.terms.empty()) {
                int pivot = row.terms.front().variable;
                auto& previous = basis[pivot];
                if (previous.terms.empty()) {
                    double scale = row.terms.front().coefficient;
                    for (auto& term : row.terms) term.coefficient /= scale;
                    row.x /= scale;
                    row.y /= scale;
                    previous = std::move(row);
                    break;
                }
                double factor = row.terms.front().coefficient;
                scratch.clear();
                scratch.reserve(row.terms.size() + previous.terms.size());
                // Both pivot coefficients cancel exactly; merge the remaining columns.
                size_t a = 1, b = 1;
                while (a < row.terms.size() || b < previous.terms.size()) {
                    Term term;
                    if (b == previous.terms.size() || (a < row.terms.size() &&
                        row.terms[a].variable < previous.terms[b].variable)) {
                        term = row.terms[a++];
                    } else if (a == row.terms.size() ||
                        previous.terms[b].variable < row.terms[a].variable) {
                        term = previous.terms[b++];
                        term.coefficient *= -factor;
                    } else {
                        term = row.terms[a++];
                        term.coefficient -= factor * previous.terms[b++].coefficient;
                    }
                    if (std::abs(term.coefficient) > 1e-12) scratch.push_back(term);
                }
                row.terms.swap(scratch);
                row.x -= factor * previous.x;
                row.y -= factor * previous.y;
                if (row.terms.empty() && (std::abs(row.x) > 1e-7 || std::abs(row.y) > 1e-7))
                    throw std::runtime_error("Inconsistent equations");
            }
        }
        if (basis[count].terms.empty()) throw std::runtime_error("Target is not uniquely determined");
        return {basis[count].x, basis[count].y};
    }
};

int main(int argc, char** argv) {
    try {
        if (argc < 2) throw std::runtime_error("Usage: part2_fast INPUT [TARGET=X] [REPETITIONS=1]");
        std::ifstream input(argv[1]);
        if (!input) throw std::runtime_error("Cannot open input");
        std::string text((std::istreambuf_iterator<char>(input)), {});
        const System system(text);
        int target = system.names.at(argc > 2 ? argv[2] : "X");
        int repetitions = argc > 3 ? std::stoi(argv[3]) : 1;
        if (repetitions < 1) throw std::runtime_error("Repetitions must be positive");
        auto start = std::chrono::steady_clock::now();
        std::pair<double, double> result;
        for (int i = 0; i < repetitions; ++i) result = system.solve(target);
        std::cout << std::llround(result.first) << ',' << std::llround(result.second) << '\n';
        if (repetitions > 1) {
            auto elapsed = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - start).count();
            std::cerr << elapsed / repetitions << " microseconds per solve (" << repetitions << " repetitions)\n";
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
