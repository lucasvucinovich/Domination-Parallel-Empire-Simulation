# Domination — Parallel Strategy Game Simulation

**Domination** is a strategy-based simulation game developed as part of the **Operating Systems & Parallel Computing** course.
The project demonstrates **real-world use of parallelism and multithreading** by simulating battles between empires, dynamic weather events, and concurrent game mechanics within an interactive graphical interface.

---

## Project Overview

In *Domination*, players (or the system in simulation mode) manage empires competing to become **the last one standing**.
Each empire allocates resources strategically and engages in battles that are executed **in parallel using threads**, allowing multiple battles and background processes to occur simultaneously.

The project focuses on:

* Applying **parallel computing concepts**
* Managing **concurrency and shared resources**
* Visualizing algorithmic performance in a real-time simulation

---

## Game Features

### Empires & Strategy

* 10 empires (e.g., Vikings, China, Rome, Egypt)
* Each empire has:

  * Weapons
  * Warriors
  * Skills
  * Technology
  * Resources
* Players allocate an initial **50,000-point budget** strategically

### Nuclear Bomb Mechanic

* Investing **≥ 20,000 points in Technology** grants a nuclear bomb
* Automatically used as a last resort to guarantee victory in a losing battle

### Weather Events

* Random **Winter** or **Sandstorm**
* Empires are either warm- or cold-resistant
* Non-resistant empires lose points unless enough resources were allocated

### Battle Log & Visualization

* Live battle log displayed on the UI
* Color-coded empire markers:

  * 🟢 Idle
  * 🔴 In battle
* Final winner displayed on the map

---

## Parallelism & Concurrency Design

Parallelism is **central to the project’s architecture**:

### Fixed Threads

* **GUI Thread** (Tkinter)
* **Simulation Thread** (game logic coordinator)
* **Music Thread** (Pygame background music)

### ⚔ Variable Threads

* Each battle runs in its **own thread**
* Weather events spawn separate threads
* Managed via `concurrent.futures.ThreadPoolExecutor`

### Thread Safety

* Shared resources protected with **thread locks**
* Prevents race conditions during battles and resource transfers

This design ensures:

* Smooth UI updates
* Stable execution
* Concurrent battles without data corruption

---

## Object-Oriented Design

The project uses **Object-Oriented Programming (OOP)** to model real-world entities:

* `Empire` class encapsulates:

  * Attributes (resources, technology, points)
  * Behaviors (battle logic, resource absorption, nuclear usage)
* Promotes modularity, readability, and extensibility

---

## Technologies Used

* **Python**
* **Tkinter** (GUI)
* **Threading & concurrent.futures**
* **Pygame** (audio)
* **Pillow (PIL)** (image handling)
* **Random & Time modules**

---

## How to Run the Game

### Clone the Repository

```bash
git clone https://github.com/your-username/domination-game.git
cd domination-game
```

### Install Dependencies

```bash
pip install pillow pygame
```

### Run the Game

```bash
python game.py
```

### Choose Mode

* **Simulation Mode** → automated battles
* **User Mode** → manually allocate resources and play

---

## Performance & Evaluation

Based on extensive testing and analysis:

* **Average simulation time**: ~64 seconds (100+ runs)
* **CPU usage**: ~50–60% on an 8-core system
* **Max concurrent battle threads**: 10
* Stable performance for **5–15 empires**
* Minor slowdown for 15+ empires (expected scaling behavior)

Visualizations and performance analysis are documented in the **final report** .

---

## Key Results & Insights

* Parallel execution significantly improves responsiveness
* Thread limits provide a good balance between speed and stability
* Strategic resource allocation strongly influences outcomes
* Balanced strategies outperform single-dimension dominance

Figures and charts illustrating these results are included in the report (Figures 1–6).

---

## Challenges Faced

* Initial attempts using real-world map coordinates caused performance issues
* Solution: custom-designed map image with simplified coordinates
* Careful thread synchronization required to avoid race conditions

---

## Future Improvements

* Support for more empires and maps
* AI-based strategy optimization
* Networked multiplayer mode
* Enhanced performance metrics and logging
* Improved scalability beyond current thread limits

---

## Documentation

* **Final Project Report**: See `Domination Report.pdf` for full analysis, figures, and results 
* **Source Code**: `game.py` contains the complete implementation 


