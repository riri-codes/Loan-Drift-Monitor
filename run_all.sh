#!/bin/bash
# AI-assisted: generated with Claude
# Runs the whole monitoring pipeline from scratch.
set -e
python -m src.generate_applications
python -m src.data_contract
python -m src.scenarios
python -m src.monitor
python -m src.slices
python -m src.gate
python -m src.dossier
python -m src.extras
python -m pytest
echo "All done. Start the dashboard with: streamlit run dashboard.py"
