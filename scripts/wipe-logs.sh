#!/bin/bash

# Go to the directory where the script is located and navigate to project root
cd "$(dirname "$(realpath "$0")")" 2>/dev/null || cd "$(cd "$(dirname "$0")" && pwd)"
cd ..

truncate -s 0 *.log