# Rock Climbing Competition Simulator

A desktop application that simulates a live bouldering competition using three data structures implemented in C++, visualized through a Python GUI.

## Data Structures

- **BST** - stores the competitor registry, keyed by competitor ID
- **Red-Black Tree** - maintains the live leaderboard, keyed by score
- **Binomial Heap** - manages the waiting queue for each boulder problem, supports O(log n) queue merging

The C++ engines are compiled from source and run as background processes. Python communicates with them using JSON over stdin/stdout.

## Requirements

- Python 3.10+
- g++ with C++17 support (MinGW or MSYS2 on Windows)
- matplotlib and networkx

## Setup

**1. Install Python dependencies**
```
pip install -r requirements.txt
```

**2. Compile the C++ engines**
```
build.bat
```

**3. Run the application**
```
python python\app.py
```

or double-click `run.bat`.

## Project Structure

```
cpp/
    bst_engine.cpp       BST competitor registry
    rbt_engine.cpp       Red-Black Tree leaderboard
    heap_engine.cpp      Binomial Heap wall queue
python/
    app.py               GUI (Tkinter)
    simulation.py        Competition logic
    engines.py           Subprocess wrappers for C++ engines
    visualizer.py        Tree and heap visualization (networkx + matplotlib)
build.bat                Compiles all three C++ engines
run.bat                  Launches the application
```
