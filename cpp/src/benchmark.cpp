/**
 * Benchmark Functions for ABC Algorithm
 */

#include <cmath>
#include <vector>
#include <string>
#include <functional>
#include <unordered_map>
#include <stdexcept>
#include <random>

namespace abc {
namespace benchmark {

constexpr double PI = 3.14159265358979323846;
constexpr double E = 2.71828182845904523536;

double rastrigin(const std::vector<double>& x) {
    const int n = static_cast<int>(x.size());
    double sum = 10.0 * n;
    for (int i = 0; i < n; ++i) sum += x[i] * x[i] - 10.0 * std::cos(2.0 * PI * x[i]);
    return sum;
}

double ackley(const std::vector<double>& x, double a = 20.0, double b = 0.2, double c = 2.0 * PI) {
    const int n = static_cast<int>(x.size());
    double sum1 = 0.0, sum2 = 0.0;
    for (int i = 0; i < n; ++i) { sum1 += x[i] * x[i]; sum2 += std::cos(c * x[i]); }
    return -a * std::exp(-b * std::sqrt(sum1 / n)) - std::exp(sum2 / n) + a + E;
}

double schwefel(const std::vector<double>& x) {
    const int n = static_cast<int>(x.size());
    double sum = 0.0;
    for (int i = 0; i < n; ++i) sum += x[i] * std::sin(std::sqrt(std::abs(x[i])));
    return 418.9829 * n - sum;
}

double rosenbrock(const std::vector<double>& x) {
    const int n = static_cast<int>(x.size());
    double sum = 0.0;
    for (int i = 0; i < n - 1; ++i) {
        double t1 = x[i + 1] - x[i] * x[i], t2 = 1.0 - x[i];
        sum += 100.0 * t1 * t1 + t2 * t2;
    }
    return sum;
}

double sphere(const std::vector<double>& x) {
    double sum = 0.0; for (const auto& xi : x) sum += xi * xi; return sum;
}

double griewank(const std::vector<double>& x) {
    const int n = static_cast<int>(x.size());
    double sum = 0.0, prod = 1.0;
    for (int i = 0; i < n; ++i) { sum += x[i] * x[i]; prod *= std::cos(x[i] / std::sqrt(i + 1.0)); }
    return sum / 4000.0 - prod + 1.0;
}

using BenchmarkFn = std::function<double(const std::vector<double>&)>;

BenchmarkFn getFunction(const std::string& name) {
    static std::unordered_map<std::string, BenchmarkFn> functions = {
        {"rastrigin", rastrigin}, {"ackley", [](const std::vector<double>& x) { return ackley(x); }},
        {"schwefel", schwefel}, {"rosenbrock", rosenbrock}, {"sphere", sphere}, {"griewank", griewank}
    };
    auto it = functions.find(name);
    if (it == functions.end()) throw std::invalid_argument("Unknown function: " + name);
    return it->second;
}

std::pair<double, double> getFunctionBounds(const std::string& name) {
    static std::unordered_map<std::string, std::pair<double, double>> bounds = {
        {"rastrigin", {-5.12, 5.12}}, {"ackley", {-32.768, 32.768}}, {"schwefel", {-500.0, 500.0}},
        {"rosenbrock", {-5.0, 10.0}}, {"sphere", {-5.12, 5.12}}, {"griewank", {-600.0, 600.0}}
    };
    auto it = bounds.find(name);
    if (it == bounds.end()) throw std::invalid_argument("Unknown function: " + name);
    return it->second;
}

std::vector<std::string> getAvailableFunctions() {
    return {"rastrigin", "ackley", "schwefel", "rosenbrock", "sphere", "griewank"};
}

}
}
