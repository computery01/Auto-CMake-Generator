# Automatic sensible CMakeLists.txt generator

This is a Python script that can generate a sensible CMakeLists.txt file. Answer some questions about your project, and it will spit out a simple CMakeLists.txt file which you can either write directly to disk or copy and paste.

## Why does this exist?

This isn't meant to be the end-all CMake genreator. If it were, it'd need to be thousands of lines codes deep, and no one has the patience for that.
What I wanted to achieve with this is to be a simple program which generates a basic boilerplate file which supports external dependencies (such as Abseil or Boost).

## Why do I need this if AI can do this for me?

ChatGPT servers can go down. Local models (that you can actually run on your PC) haven't really advanced.

## How do I run this?

Clone the repo, install the dependencies and run it.
