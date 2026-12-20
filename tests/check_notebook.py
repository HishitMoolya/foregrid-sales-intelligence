"""Run the published notebook from a clean kernel without changing the checkout."""
from pathlib import Path

import nbformat
from nbclient import NotebookClient


root = Path(__file__).resolve().parents[1]
notebook = nbformat.read(root / "notebooks/forecast_validation.ipynb", as_version=4)
nbformat.validate(notebook)
cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
for cell in cells:
    cell.outputs = []
    cell.execution_count = None

NotebookClient(notebook, kernel_name="python3", timeout=180, allow_errors=False).execute(cwd=str(root))
assert cells and all(cell.execution_count is not None for cell in cells)
assert any("image/png" in output.get("data", {}) for cell in cells for output in cell.outputs)
for cell in cells:
    for output in cell.outputs:
        if output.output_type == "stream":
            print(output.text.strip())
print(f"Executed {len(cells)} code cells and rendered the comparison chart.")
