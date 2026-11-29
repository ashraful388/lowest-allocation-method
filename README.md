# Lowest Allocation Method for the transportation problem

Compute an initial feasible shipment plan from supplier capacities, customer demands and a matrix of unit costs. This Python implementation reproduces the two numerical examples in Babu, Helal, Hasan and Das (2013). A Northwest Corner implementation provides a comparison on the same inputs.

## Run a published example

Download or clone this repository and run the following commands from its directory using Python 3.8 or later. All dependencies are in the Python standard library.

```sh
python lam.py paper_1.json
python lam.py paper_2.json --method northwest
python -m unittest -v
```

| Input | Lowest Allocation Method | Northwest Corner |
| --- | ---: | ---: |
| paper_1.json | 410 | 540 |
| paper_2.json | 799 | 975 |

The output is JSON. Each entry in `shipments` gives the units shipped from a row supplier to a column destination. The field `total_cost` is the sum of shipped quantities multiplied by their unit costs. A custom instance uses the same JSON keys as the two examples.

## Method and scope

LAM selects the smallest positive remaining supply or demand, then the least expensive eligible route in that row or column. When several margins share the minimum, the implementation compares the eligible costs across those margins. Equal costs are resolved by row index, then column index. Alternative tie conventions can change the shipment plan.

The solver accepts integer costs and nonnegative integer quantities. For unbalanced totals it appends a dummy supplier or destination. Its unit cost defaults to zero and can be changed with the optional JSON key `dummy_cost`. Use a consistent scale for fractional quantities or costs.

The implementation returns positive shipments within a full allocation matrix. Degenerate instances may require additional zero basic variables for a subsequent transportation-simplex pivot. LAM is a heuristic. Establish optimality independently when that matters to the application.

## Source and citation

The 2026 Python implementation was prepared with OpenAI Codex from the published description. The four authors below introduced the method in 2013. Cite the paper when you use or compare the method. For computational reproducibility, also record the repository commit or release used.

Md. Ashraful Babu, Md. Abu Helal, Mohammad Sazzad Hasan and Utpal Kanti Das (2013). **Lowest Allocation Method (LAM): A New Approach to Obtain Feasible Solution of Transportation Model**. *International Journal of Scientific & Engineering Research*, 4(11), 1344–1348. [Read the paper](https://www.academia.edu/20872602/Lowest_Allocation_Method_LAM_A_New_Approach_to_Obtain_Feasible_Solution_of_Transportation_Model).

For the related Improved Vogel's Approximation Method, see Babu, Hoque and Uddin (2020), *OPSEARCH* 57, 221–245. [Article DOI](https://doi.org/10.1007/s12597-019-00429-5).
