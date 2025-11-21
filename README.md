# AIM Algorithm – v0.2 Full Core Model

This project contains a fully wired, runnable prototype of the AIM Algorithm v0.2 core:

- Role-aware (duelist / initiator / controller / sentinel)
- Teamwork-first metrics
- Trend and consistency signals
- Light math: z-score style normalization, EWMA-like trend smoothing, tanh squashing
- Outputs:
  - `aim_index` in [-1, 1]
  - `offset_points` in [0, 100]
  - `confidence` in [0, 1]
  - `drivers` (top contributors)
  - RR trajectory estimate
  - Simple written coaching notes

## Quickstart

1. (Optional) Create and activate a virtual environment:

   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

2. Open this folder in VS Code.

3. In the Run and Debug panel, select "Run AIM v0.2 demo" and start it,
   or run manually:

   ```bash
   python examples/run_demo.py
   ```

4. Edit examples/demo_input.json or create your own script that imports:

   ```python
   from aim_algorithm import MatchStats, calculate_aim
   ```

   and pass a MatchStats instance into calculate_aim.
