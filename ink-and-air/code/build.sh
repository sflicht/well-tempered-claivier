#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -ffast-math -o engine audio.cpp -l:libfluidsynth.so.3
