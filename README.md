# Auto CMake Generator

A small interactive Python tool that creates a practical `CMakeLists.txt` for
a C++ executable. Answer a few questions, and it generates the project setup,
source discovery, C++ standard, and optional Git dependencies for you.

## What it generates

- A CMake minimum version and project declaration
- A C++ standard configuration
- Recursive discovery of C/C++ source files
- An executable target
- Optional dependencies downloaded with CMake's `FetchContent`
- Optional libraries linked to the executable target

The generated file can be saved directly as `CMakeLists.txt` or printed for
you to copy.

## Requirements

- Python 3.9 or newer
- CMake
- A C++ compiler

The Python dependency is [`questionary`](https://github.com/tmbo/questionary),
which provides the interactive prompts.

## Quick start

```bash
git clone https://github.com/computery01/Auto-CMake-Generator.git
cd Auto-CMake-Generator

python -m pip install -r requirements.txt
python main.py
```

The wizard asks for:

1. Project name and version
2. Minimum CMake version
3. C++ standard
4. Executable name
5. Source directory
6. Optional dependencies, including their Git URL and tag, branch, or commit
7. Optional target libraries to link

At the end, choose whether to save the result or print it in the terminal.

## Example

If you enter:

- Project name: `MyApp`
- Project version: `1.0`
- Minimum CMake version: `3.10`
- C++ standard: `20`
- Executable name: `my_app`
- Source directory: `src`
- Dependency: `abseil-cpp` from `https://github.com/abseil/abseil-cpp.git`

The generator can produce a file similar to:

```cmake
cmake_minimum_required(VERSION 3.10)
project(MyApp VERSION 1.0)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
file(GLOB_RECURSE EXECUTABLE_SOURCES
    [=[src/*.c]=]
    [=[src/*.C]=]
    [=[src/*.cc]=]
    [=[src/*.cpp]=]
    [=[src/*.cxx]=]
    [=[src/*.c++]=]
)
add_executable(my_app ${EXECUTABLE_SOURCES})
include(FetchContent)
FetchContent_Declare(
    abseil-cpp
    GIT_REPOSITORY [=[https://github.com/abseil/abseil-cpp.git]=]
    GIT_TAG [=[20240116.2]=]
)
FetchContent_MakeAvailable(abseil-cpp)
```

Dependency names and link targets must match the names exposed by the
dependency's CMake package.

## Scope

This is a boilerplate generator, not a complete CMake project manager. It is
best suited for small C++ executables that need a clean starting point. The
generated file is intentionally ordinary CMake: easy to read, customize, and
commit to your project.
