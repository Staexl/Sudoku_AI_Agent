import time
from sudoku_agent import SudokuLogic
import copy

logic = SudokuLogic()

print("Starting benchmark for report...")

for diff in ['Easy', 'Medium', 'Hard']:
    print(f"Testing {diff}...")
    board = logic.generate_puzzle(diff)
    
    start = time.time()
    logic.solve_combined(copy.deepcopy(board))
    end = time.time()
    
    print(f"Time for {diff}: {end - start:.6f} seconds")
    print("-" * 30)

print("Benchmark complete.")
