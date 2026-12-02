#!/usr/bin/env python3
"""Run the pinned CHIPS-FF single-record MLearn workflow."""

import os

from chipsff.mlearn_db_analyzer import MLearnForcesAnalyzer


os.chdir("/app/data")
analyzer = MLearnForcesAnalyzer(
    calculator_type="mace",
    mlearn_elements=["Ge"],
    output_dir="/app/artifacts",
    calculator_settings={},
)
analyzer.run()
