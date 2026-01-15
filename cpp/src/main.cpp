/**
 * ABC Algorithm CLI Interface
 */

#include "abc.hpp"
#include <iostream>
#include <fstream>
#include <string>
#include <cstring>

namespace benchmark {
    constexpr double PI = 3.14159265358979323846;
    double rastrigin(const std::vector<double>& x) {
        double sum = 10.0 * x.size();
        for (const auto& xi : x) sum += xi * xi - 10.0 * std::cos(2.0 * PI * xi);
        return sum;
    }
    double ackley(const std::vector<double>& x) {
        double sum1 = 0, sum2 = 0; int n = x.size();
        for (const auto& xi : x) { sum1 += xi * xi; sum2 += std::cos(2.0 * PI * xi); }
        return -20.0 * std::exp(-0.2 * std::sqrt(sum1 / n)) - std::exp(sum2 / n) + 20.0 + std::exp(1.0);
    }
    double schwefel(const std::vector<double>& x) {
        double sum = 0; for (const auto& xi : x) sum += xi * std::sin(std::sqrt(std::abs(xi)));
        return 418.9829 * x.size() - sum;
    }
    double rosenbrock(const std::vector<double>& x) {
        double sum = 0;
        for (size_t i = 0; i < x.size() - 1; ++i) sum += 100.0 * std::pow(x[i+1] - x[i]*x[i], 2) + std::pow(1 - x[i], 2);
        return sum;
    }
    double sphere(const std::vector<double>& x) { double s = 0; for (auto xi : x) s += xi*xi; return s; }
}

void printUsage(const char* prog) {
    std::cout << "Usage: " << prog << " [options]\n"
              << "Options:\n"
              << "  --config <file>     Config file path\n"
              << "  --function <name>   Benchmark function (rastrigin, ackley, schwefel, rosenbrock, sphere)\n"
              << "  --dimension <n>     Problem dimension (default: 10)\n"
              << "  --colony <n>        Colony size (default: 50)\n"
              << "  --iterations <n>    Max iterations (default: 1000)\n"
              << "  --trial <n>         Trial limit (default: 100)\n"
              << "  --seed <n>          Random seed\n"
              << "  --output <file>     Output file path\n"
              << "  --json              Output in JSON format\n";
}

int main(int argc, char* argv[]) {
    abc::ABCConfig config;
    std::string function_name = "rastrigin";
    std::string output_file;
    bool json_output = false;

    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--config") == 0 && i + 1 < argc) {
            config = abc::ABCConfig::fromFile(argv[++i]);
        } else if (std::strcmp(argv[i], "--function") == 0 && i + 1 < argc) {
            function_name = argv[++i];
        } else if (std::strcmp(argv[i], "--dimension") == 0 && i + 1 < argc) {
            config.dimension = std::stoi(argv[++i]);
        } else if (std::strcmp(argv[i], "--colony") == 0 && i + 1 < argc) {
            config.colony_size = std::stoi(argv[++i]);
        } else if (std::strcmp(argv[i], "--iterations") == 0 && i + 1 < argc) {
            config.max_iterations = std::stoi(argv[++i]);
        } else if (std::strcmp(argv[i], "--trial") == 0 && i + 1 < argc) {
            config.trial_limit = std::stoi(argv[++i]);
        } else if (std::strcmp(argv[i], "--seed") == 0 && i + 1 < argc) {
            config.seed = std::stoul(argv[++i]);
        } else if (std::strcmp(argv[i], "--output") == 0 && i + 1 < argc) {
            output_file = argv[++i];
        } else if (std::strcmp(argv[i], "--json") == 0) {
            json_output = true;
        } else if (std::strcmp(argv[i], "--help") == 0) {
            printUsage(argv[0]); return 0;
        }
    }

    // Set bounds based on function
    if (function_name == "rastrigin" || function_name == "sphere") { config.lower_bound = -5.12; config.upper_bound = 5.12; }
    else if (function_name == "ackley") { config.lower_bound = -32.768; config.upper_bound = 32.768; }
    else if (function_name == "schwefel") { config.lower_bound = -500; config.upper_bound = 500; }
    else if (function_name == "rosenbrock") { config.lower_bound = -5; config.upper_bound = 10; }

    abc::FitnessFunction fitness_func;
    if (function_name == "rastrigin") fitness_func = benchmark::rastrigin;
    else if (function_name == "ackley") fitness_func = benchmark::ackley;
    else if (function_name == "schwefel") fitness_func = benchmark::schwefel;
    else if (function_name == "rosenbrock") fitness_func = benchmark::rosenbrock;
    else if (function_name == "sphere") fitness_func = benchmark::sphere;
    else { std::cerr << "Unknown function: " << function_name << "\n"; return 1; }

    abc::ABCAlgorithm abc(config);
    
    auto progress = [json_output](int iter, double best) {
        if (!json_output && iter % 100 == 0) std::cout << "Iteration " << iter << ": " << best << "\n";
    };

    abc::ABCResult result = abc.optimize(fitness_func, progress);

    if (json_output) {
        std::cout << result.toJson() << "\n";
    } else {
        std::cout << "\n=== Results ===\n";
        std::cout << "Best fitness: " << result.best_fitness << "\n";
        std::cout << "Iterations: " << result.iterations_completed << "\n";
        std::cout << "Evaluations: " << result.function_evaluations << "\n";
        std::cout << "Time: " << result.execution_time_ms << " ms\n";
    }

    if (!output_file.empty()) result.saveToFile(output_file);

    return 0;
}
