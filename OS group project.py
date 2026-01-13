import threading
import concurrent.futures
import random
import time

class Empire:
    def __init__(self, name):
        self.name = name
        self.weapons = random.randint(5000, 10000)
        self.warriors = random.randint(5000, 10000)
        self.budget = random.randint(5000, 10000)
        self.lands = random.randint(5000, 10000)
        self.wealth = random.randint(5000, 10000)
        self.lock = threading.Lock()

    def calculate_points(self):
        return (self.weapons * 2 + self.warriors * 1 + self.budget * 3 
                + self.lands * 2 + self.wealth * 3)

    def lose_random_percentage(self):
        reduction_percentage = random.randint(15, 100) / 100
        with self.lock:
            self.weapons = int(self.weapons * (1 - reduction_percentage))
            self.warriors = int(self.warriors * (1 - reduction_percentage))
            self.budget = int(self.budget * (1 - reduction_percentage))
            self.lands = int(self.lands * (1 - reduction_percentage))
            self.wealth = int(self.wealth * (1 - reduction_percentage))
        return reduction_percentage

    def absorb_resources(self, other_empire):
        with self.lock:
            self.weapons += other_empire.weapons
            self.warriors += other_empire.warriors
            self.budget += other_empire.budget
            self.lands += other_empire.lands
            self.wealth += other_empire.wealth

    def __str__(self):
        return (f"{self.name}: Weapons={self.weapons}, Warriors={self.warriors}, "
                f"Budget={self.budget}, Lands={self.lands} sq km, Wealth={self.wealth} gold, "
                f"Points: {self.calculate_points()}")

def battle(empire1, empire2, empires, empire_lock=threading.Lock()):
    with empire_lock:
        print(f"\nBattle Start: {empire1.name} vs {empire2.name}")
    time.sleep(1)

    points1 = empire1.calculate_points()
    points2 = empire2.calculate_points()

    if points1 > points2:
        winner, loser = empire1, empire2
    else:
        winner, loser = empire2, empire1

    winner.lose_random_percentage()
    loser.lose_random_percentage()
    winner.absorb_resources(loser)

    with empire_lock:
        print(f"\nWinner: {winner.name} absorbed {loser.name} after battle.")
        print(f"{winner}")

    with empire_lock:
        if loser in empires:
            empires.remove(loser)

def main():
    # Initialize empires
    empires = [
        Empire("Rome"),
        Empire("Greece"),
        Empire("Vikings"),
        Empire("Egypt"),
        Empire("Mongolia")
    ]

    print("Initial Empires:")
    for empire in empires:
        print(empire)
    while len(empires) > 1:
        busy_empires = set()
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            futures = []
            for _ in range(len(empires) // 2):
                available_empires = [empire for empire in empires if empire not in busy_empires]
                if len(available_empires) < 2:
                    break
                empire1, empire2 = random.sample(available_empires, 2)
                busy_empires.add(empire1)
                busy_empires.add(empire2)
                futures.append(executor.submit(battle, empire1, empire2, empires))
            concurrent.futures.wait(futures)

    winner = empires[0]
    print("\nAll empires conquered!")
    print(f"{winner.name} owns the world")
    print(f"Final Stats: {winner}")

if __name__ == "__main__":
    main()

