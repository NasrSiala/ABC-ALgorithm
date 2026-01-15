/**
 * Artificial Bee Colony (ABC) Algorithm - C++ Implementation
 * High-performance library with OpenMP parallelization
 */

#ifndef ABC_HPP
#define ABC_HPP

#include <vector>
#include <functional>
#include <random>
#include <memory>
#include <string>
#include <chrono>
#include <fstream>
#include <optional>

namespace abc {

struct ABCConfig {
    int colony_size = 50;
    int max_iterations = 1000;
    int trial_limit = 100;
    int dimension = 10;
    double lower_bound = -5.0;
    double upper_bound = 5.0;
    std::optional<unsigned int> seed = std::nullopt;
    bool adaptive_trial_limit = false;
    double adaptive_adjustment = 0.1;
    double stagnation_threshold = 1e-10;
    int checkpoint_interval = 50;
    int num_threads = 0;
    
    static ABCConfig fromFile(const std::string& filepath);
    void validate() const;
    std::string toJson() const;
};

struct ABCResult {
    std::vector<double> best_solution;
    double best_fitness;
    std::vector<double> convergence_history;
    int iterations_completed;
    int function_evaluations;
    double execution_time_ms;
    std::vector<std::vector<double>> final_population;
    std::vector<double> final_fitness;
    
    std::string toJson() const;
    void saveToFile(const std::string& filepath) const;
};

struct Checkpoint {
    int iteration;
    std::vector<std::vector<double>> population;
    std::vector<double> fitness;
    std::vector<int> trials;
    std::vector<double> best_solution;
    double best_fitness;
    int trial_limit;
    
    void save(const std::string& filepath) const;
    static Checkpoint load(const std::string& filepath);
};

using FitnessFunction = std::function<double(const std::vector<double>&)>;
using ProgressCallback = std::function<void(int iteration, double best_fitness)>;

class ABCAlgorithm {
public:
    explicit ABCAlgorithm(const ABCConfig& config);
    ~ABCAlgorithm() = default;
    
    ABCAlgorithm(const ABCAlgorithm&) = delete;
    ABCAlgorithm& operator=(const ABCAlgorithm&) = delete;
    ABCAlgorithm(ABCAlgorithm&&) = default;
    ABCAlgorithm& operator=(ABCAlgorithm&&) = default;
    
    ABCResult optimize(const FitnessFunction& fitness_func,
                       const ProgressCallback& progress_callback = nullptr);
    void restoreFromCheckpoint(const Checkpoint& checkpoint);
    const ABCConfig& getConfig() const { return config_; }
    const std::vector<std::vector<double>>& getPopulation() const { return population_; }
    
private:
    ABCConfig config_;
    std::mt19937 rng_;
    std::vector<std::vector<double>> population_;
    std::vector<double> fitness_;
    std::vector<int> trials_;
    std::vector<double> best_solution_;
    double best_fitness_;
    std::vector<double> convergence_history_;
    int function_evaluations_;
    int current_trial_limit_;
    double previous_best_;
    int stagnation_counter_;
    std::vector<Checkpoint> checkpoints_;
    
    void initializePopulation();
    std::vector<double> generateNeighbor(int index);
    double evaluateFitness(const std::vector<double>& solution, const FitnessFunction& fitness_func);
    void calculateProbabilities(std::vector<double>& probabilities);
    void employedBeePhase(const FitnessFunction& fitness_func);
    void onlookerBeePhase(const FitnessFunction& fitness_func);
    void scoutBeePhase(const FitnessFunction& fitness_func);
    void updateBest();
    void adaptTrialLimit();
    void saveCheckpoint(int iteration);
    int selectByProbability(const std::vector<double>& probabilities);
};

}

#endif
