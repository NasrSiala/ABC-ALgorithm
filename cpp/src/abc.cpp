/**
 * ABC Algorithm Implementation
 */

#include "abc.hpp"
#include <algorithm>
#include <numeric>
#include <cmath>
#include <stdexcept>
#include <sstream>
#include <iomanip>

#ifdef _OPENMP
#include <omp.h>
#endif

namespace abc {

void ABCConfig::validate() const {
    if (colony_size < 2) throw std::invalid_argument("Colony size must be at least 2");
    if (max_iterations < 1) throw std::invalid_argument("Max iterations must be at least 1");
    if (trial_limit < 1) throw std::invalid_argument("Trial limit must be at least 1");
    if (dimension < 1) throw std::invalid_argument("Dimension must be at least 1");
    if (lower_bound >= upper_bound) throw std::invalid_argument("Lower bound must be less than upper bound");
}

std::string ABCConfig::toJson() const {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(6);
    oss << "{\"colony_size\":" << colony_size << ",\"max_iterations\":" << max_iterations;
    oss << ",\"trial_limit\":" << trial_limit << ",\"dimension\":" << dimension;
    oss << ",\"lower_bound\":" << lower_bound << ",\"upper_bound\":" << upper_bound;
    oss << ",\"adaptive_trial_limit\":" << (adaptive_trial_limit ? "true" : "false") << "}";
    return oss.str();
}

ABCConfig ABCConfig::fromFile(const std::string& filepath) {
    ABCConfig config;
    std::ifstream file(filepath);
    if (!file.is_open()) throw std::runtime_error("Cannot open config file: " + filepath);
    std::string line;
    while (std::getline(file, line)) {
        size_t pos = line.find(':');
        if (pos == std::string::npos) continue;
        std::string key = line.substr(0, pos);
        std::string val = line.substr(pos + 1);
        if (key.find("colony_size") != std::string::npos) config.colony_size = std::stoi(val);
        else if (key.find("max_iterations") != std::string::npos) config.max_iterations = std::stoi(val);
        else if (key.find("trial_limit") != std::string::npos) config.trial_limit = std::stoi(val);
        else if (key.find("dimension") != std::string::npos) config.dimension = std::stoi(val);
        else if (key.find("lower_bound") != std::string::npos) config.lower_bound = std::stod(val);
        else if (key.find("upper_bound") != std::string::npos) config.upper_bound = std::stod(val);
    }
    return config;
}

std::string ABCResult::toJson() const {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(10);
    oss << "{\"best_fitness\":" << best_fitness << ",\"iterations_completed\":" << iterations_completed;
    oss << ",\"function_evaluations\":" << function_evaluations << ",\"execution_time_ms\":" << execution_time_ms;
    oss << ",\"best_solution\":[";
    for (size_t i = 0; i < best_solution.size(); ++i) {
        oss << best_solution[i]; if (i < best_solution.size() - 1) oss << ",";
    }
    oss << "],\"convergence_history\":[";
    for (size_t i = 0; i < convergence_history.size(); ++i) {
        oss << convergence_history[i]; if (i < convergence_history.size() - 1) oss << ",";
    }
    oss << "]}";
    return oss.str();
}

void ABCResult::saveToFile(const std::string& filepath) const {
    std::ofstream file(filepath);
    if (!file.is_open()) throw std::runtime_error("Cannot open file: " + filepath);
    file << toJson();
}

void Checkpoint::save(const std::string& filepath) const {
    std::ofstream file(filepath, std::ios::binary);
    if (!file.is_open()) throw std::runtime_error("Cannot open checkpoint file: " + filepath);
    file.write(reinterpret_cast<const char*>(&iteration), sizeof(iteration));
    file.write(reinterpret_cast<const char*>(&best_fitness), sizeof(best_fitness));
    file.write(reinterpret_cast<const char*>(&trial_limit), sizeof(trial_limit));
    size_t pop_size = population.size();
    size_t dim = population.empty() ? 0 : population[0].size();
    file.write(reinterpret_cast<const char*>(&pop_size), sizeof(pop_size));
    file.write(reinterpret_cast<const char*>(&dim), sizeof(dim));
    for (const auto& sol : population) file.write(reinterpret_cast<const char*>(sol.data()), dim * sizeof(double));
    file.write(reinterpret_cast<const char*>(fitness.data()), pop_size * sizeof(double));
    file.write(reinterpret_cast<const char*>(trials.data()), pop_size * sizeof(int));
    file.write(reinterpret_cast<const char*>(best_solution.data()), dim * sizeof(double));
}

Checkpoint Checkpoint::load(const std::string& filepath) {
    std::ifstream file(filepath, std::ios::binary);
    if (!file.is_open()) throw std::runtime_error("Cannot open checkpoint file: " + filepath);
    Checkpoint cp;
    file.read(reinterpret_cast<char*>(&cp.iteration), sizeof(cp.iteration));
    file.read(reinterpret_cast<char*>(&cp.best_fitness), sizeof(cp.best_fitness));
    file.read(reinterpret_cast<char*>(&cp.trial_limit), sizeof(cp.trial_limit));
    size_t pop_size, dim;
    file.read(reinterpret_cast<char*>(&pop_size), sizeof(pop_size));
    file.read(reinterpret_cast<char*>(&dim), sizeof(dim));
    cp.population.resize(pop_size);
    for (auto& sol : cp.population) { sol.resize(dim); file.read(reinterpret_cast<char*>(sol.data()), dim * sizeof(double)); }
    cp.fitness.resize(pop_size); file.read(reinterpret_cast<char*>(cp.fitness.data()), pop_size * sizeof(double));
    cp.trials.resize(pop_size); file.read(reinterpret_cast<char*>(cp.trials.data()), pop_size * sizeof(int));
    cp.best_solution.resize(dim); file.read(reinterpret_cast<char*>(cp.best_solution.data()), dim * sizeof(double));
    return cp;
}

ABCAlgorithm::ABCAlgorithm(const ABCConfig& config) : config_(config), best_fitness_(std::numeric_limits<double>::infinity()),
    function_evaluations_(0), current_trial_limit_(config.trial_limit), previous_best_(std::numeric_limits<double>::infinity()), stagnation_counter_(0) {
    config_.validate();
    if (config_.seed.has_value()) rng_.seed(config_.seed.value()); else { std::random_device rd; rng_.seed(rd()); }
#ifdef _OPENMP
    if (config_.num_threads > 0) omp_set_num_threads(config_.num_threads);
#endif
    population_.resize(config_.colony_size);
    for (auto& sol : population_) sol.resize(config_.dimension);
    fitness_.resize(config_.colony_size, std::numeric_limits<double>::infinity());
    trials_.resize(config_.colony_size, 0);
    best_solution_.resize(config_.dimension);
    convergence_history_.reserve(config_.max_iterations + 1);
}

void ABCAlgorithm::initializePopulation() {
    std::uniform_real_distribution<double> dist(config_.lower_bound, config_.upper_bound);
    for (int i = 0; i < config_.colony_size; ++i) {
        for (int j = 0; j < config_.dimension; ++j) population_[i][j] = dist(rng_);
        trials_[i] = 0;
    }
}

std::vector<double> ABCAlgorithm::generateNeighbor(int index) {
    std::vector<double> neighbor = population_[index];
    std::uniform_int_distribution<int> dim_dist(0, config_.dimension - 1);
    int dim = dim_dist(rng_);
    std::uniform_int_distribution<int> partner_dist(0, config_.colony_size - 2);
    int partner = partner_dist(rng_); if (partner >= index) ++partner;
    std::uniform_real_distribution<double> phi_dist(-1.0, 1.0);
    neighbor[dim] += phi_dist(rng_) * (population_[index][dim] - population_[partner][dim]);
    neighbor[dim] = std::clamp(neighbor[dim], config_.lower_bound, config_.upper_bound);
    return neighbor;
}

double ABCAlgorithm::evaluateFitness(const std::vector<double>& solution, const FitnessFunction& fitness_func) {
    ++function_evaluations_; return fitness_func(solution);
}

void ABCAlgorithm::calculateProbabilities(std::vector<double>& probabilities) {
    double sum = 0.0;
    for (int i = 0; i < config_.colony_size; ++i) { probabilities[i] = 1.0 / (1.0 + fitness_[i]); sum += probabilities[i]; }
    for (int i = 0; i < config_.colony_size; ++i) probabilities[i] /= sum;
}

int ABCAlgorithm::selectByProbability(const std::vector<double>& probabilities) {
    std::uniform_real_distribution<double> dist(0.0, 1.0);
    double r = dist(rng_), cumulative = 0.0;
    for (int i = 0; i < config_.colony_size; ++i) { cumulative += probabilities[i]; if (r <= cumulative) return i; }
    return config_.colony_size - 1;
}

void ABCAlgorithm::employedBeePhase(const FitnessFunction& fitness_func) {
#pragma omp parallel for schedule(dynamic)
    for (int i = 0; i < config_.colony_size; ++i) {
        std::vector<double> neighbor;
#pragma omp critical
        { neighbor = generateNeighbor(i); }
        double neighbor_fitness = fitness_func(neighbor);
#pragma omp critical
        {
            ++function_evaluations_;
            if (neighbor_fitness < fitness_[i]) { population_[i] = neighbor; fitness_[i] = neighbor_fitness; trials_[i] = 0; }
            else ++trials_[i];
        }
    }
}

void ABCAlgorithm::onlookerBeePhase(const FitnessFunction& fitness_func) {
    std::vector<double> probabilities(config_.colony_size);
    calculateProbabilities(probabilities);
    for (int i = 0; i < config_.colony_size; ++i) {
        int selected = selectByProbability(probabilities);
        std::vector<double> neighbor = generateNeighbor(selected);
        double neighbor_fitness = evaluateFitness(neighbor, fitness_func);
        if (neighbor_fitness < fitness_[selected]) { population_[selected] = neighbor; fitness_[selected] = neighbor_fitness; trials_[selected] = 0; }
        else ++trials_[selected];
    }
}

void ABCAlgorithm::scoutBeePhase(const FitnessFunction& fitness_func) {
    std::uniform_real_distribution<double> dist(config_.lower_bound, config_.upper_bound);
    for (int i = 0; i < config_.colony_size; ++i) {
        if (trials_[i] >= current_trial_limit_) {
            for (int j = 0; j < config_.dimension; ++j) population_[i][j] = dist(rng_);
            fitness_[i] = evaluateFitness(population_[i], fitness_func);
            trials_[i] = 0;
        }
    }
}

void ABCAlgorithm::updateBest() {
    for (int i = 0; i < config_.colony_size; ++i) {
        if (fitness_[i] < best_fitness_) { best_fitness_ = fitness_[i]; best_solution_ = population_[i]; }
    }
}

void ABCAlgorithm::adaptTrialLimit() {
    if (!config_.adaptive_trial_limit) return;
    double improvement = previous_best_ - best_fitness_;
    if (improvement < config_.stagnation_threshold) {
        ++stagnation_counter_;
        if (stagnation_counter_ > 10) current_trial_limit_ = std::max(10, current_trial_limit_ - static_cast<int>(config_.trial_limit * config_.adaptive_adjustment));
    } else { stagnation_counter_ = 0; current_trial_limit_ = std::min(config_.trial_limit * 2, current_trial_limit_ + 5); }
    previous_best_ = best_fitness_;
}

void ABCAlgorithm::saveCheckpoint(int iteration) {
    if (iteration % config_.checkpoint_interval == 0) {
        Checkpoint cp; cp.iteration = iteration; cp.population = population_; cp.fitness = fitness_;
        cp.trials = trials_; cp.best_solution = best_solution_; cp.best_fitness = best_fitness_; cp.trial_limit = current_trial_limit_;
        checkpoints_.push_back(cp);
    }
}

void ABCAlgorithm::restoreFromCheckpoint(const Checkpoint& checkpoint) {
    population_ = checkpoint.population; fitness_ = checkpoint.fitness; trials_ = checkpoint.trials;
    best_solution_ = checkpoint.best_solution; best_fitness_ = checkpoint.best_fitness; current_trial_limit_ = checkpoint.trial_limit;
}

ABCResult ABCAlgorithm::optimize(const FitnessFunction& fitness_func, const ProgressCallback& progress_callback) {
    auto start_time = std::chrono::high_resolution_clock::now();
    initializePopulation();
    for (int i = 0; i < config_.colony_size; ++i) fitness_[i] = evaluateFitness(population_[i], fitness_func);
    updateBest(); convergence_history_.push_back(best_fitness_);
    for (int iter = 1; iter <= config_.max_iterations; ++iter) {
        employedBeePhase(fitness_func); onlookerBeePhase(fitness_func); scoutBeePhase(fitness_func);
        updateBest(); adaptTrialLimit(); convergence_history_.push_back(best_fitness_); saveCheckpoint(iter);
        if (progress_callback) progress_callback(iter, best_fitness_);
    }
    auto end_time = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end_time - start_time);
    ABCResult result; result.best_solution = best_solution_; result.best_fitness = best_fitness_;
    result.convergence_history = convergence_history_; result.iterations_completed = config_.max_iterations;
    result.function_evaluations = function_evaluations_; result.execution_time_ms = duration.count() / 1000.0;
    result.final_population = population_; result.final_fitness = fitness_;
    return result;
}

}
