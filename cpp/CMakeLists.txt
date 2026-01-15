cmake_minimum_required(VERSION 3.16)
project(ABCAlgorithm VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Optimization flags
if(CMAKE_BUILD_TYPE STREQUAL "Release")
    if(MSVC)
        set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} /O2 /DNDEBUG")
    else()
        set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} -O3 -march=native -DNDEBUG")
    endif()
endif()

# Find OpenMP
find_package(OpenMP)

# Include directories
include_directories(${CMAKE_SOURCE_DIR}/include)

# ABC Library
add_library(abc_lib STATIC
    src/abc.cpp
    src/benchmark.cpp
)

if(OpenMP_CXX_FOUND)
    target_link_libraries(abc_lib PUBLIC OpenMP::OpenMP_CXX)
    target_compile_definitions(abc_lib PUBLIC USE_OPENMP)
endif()

# Main executable
add_executable(abc_cli src/main.cpp)
target_link_libraries(abc_cli PRIVATE abc_lib)

# Installation
install(TARGETS abc_lib abc_cli
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
    RUNTIME DESTINATION bin
)

install(FILES include/abc.hpp DESTINATION include)

# Testing (optional)
option(BUILD_TESTS "Build tests" OFF)
if(BUILD_TESTS)
    enable_testing()
    add_executable(test_abc tests/test_abc.cpp)
    target_link_libraries(test_abc PRIVATE abc_lib)
    add_test(NAME ABCTest COMMAND test_abc)
endif()
