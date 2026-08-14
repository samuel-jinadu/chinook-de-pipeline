#!/bin/bash

#Goto project root
cd "$(dirname "$(realpath "$0")")" 2>/dev/null || cd "$(cd "$(dirname "$0")" && pwd)"
cd ..

# the actual find script
find . \
    \( \
        -name .git -o \
        -name .vscode -o \
        -name .idea -o \
        -name node_modules -o \
        -name __pycache__ -o \
        -name .pytest_cache -o \
        -name .mypy_cache -o \
        -name .ruff_cache -o \
        -name .tox -o \
        -name .venv -o \
        -name venv -o \
        -name env -o \
        -name dist -o \
        -name build -o \
        -name target -o \
        -name out -o \
        -name .next -o \
        -name .nuxt -o \
        -name coverage -o \
        -name .terraform -o \
        -name vendor -o \
        -name .cache -o \
        -name .parcel-cache -o \
        -name tmp -o \
        -name temp \
    \) -prune -o \
    \( -type d -printf "[DIR]  %p\n" \) -o \
    \( -type f \
        ! -name "*.csv" \
        ! -name "*.lock" \
        ! -name ".env" \
        ! -name ".env.*" \
        ! -name "*.log" \
        ! -name ".DS_Store" \
        ! -name "*.pyc" \
        ! -name "*.pyo" \
        ! -name "*.class" \
        ! -name "package-lock.json" \
        ! -name "pnpm-lock.yaml" \
        ! -name "go.sum" \
        ! -name "*.min.js" \
        ! -name "*.min.css" \
        ! -name "*.map" \
        ! -name "*.sqlite" \
        -exec sh -c 'echo "--- $1 ---"; cat "$1"' _ {} \; \
    \) \
    > proj.txt