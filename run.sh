#!/bin/bash

set -e
python -m tests.test_assembler
python -m tests.test_interpreter
python -m tests.vector_examples