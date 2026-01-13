import tkinter as tk
from PIL import Image, ImageTk
import random
import threading
import time
import concurrent.futures

# Create the main Tkinter root window
root = tk.Tk()
root.title("Domination!")
root.geometry("1000x700")

# Load and resize the background image
image_path = "mapa.png"
background_image = Image.open(image_path)
scaled_image = background_image.resize((950, 650))
background_photo = ImageTk.PhotoImage(scaled_image)

# Create a canvas to display the map
canvas = tk.Canvas(root, width=1000, height=700)
canvas.create_image(500, 350, anchor="center", image=background_photo)  # Add the background image


# Define country locations on the map
country_centers = {
    "Vikings": (70, 250),
    "Mongolia": (280, 280),
    "Rome": (400, 105),
    "Russia": (740, 150),
    "Atacama": (100, 520),
    "Greece": (270, 440),
    "China": (550, 550),
    "France": (550, 300),
    "Egypt": (750, 550),
    "Britain": (780, 380)
}

# Add markers for each country
markers = {}
for country, (x, y) in country_centers.items():
    oval = canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill="green")
    canvas.create_text(x, y + 25, text=country, fill="black", font=("Arial", 12))
    markers[country] = oval

# Empire class
class Empire:
    def _init_(self, name, weapons=0, warriors=0, lands=0, wealth=0):
        self.name = name
        self.weapons = weapons or random.randint(5000, 10000)
        self.warriors = warriors or random.randint(5000, 10000)
        self.budget = 50000  # Fixed budget for allocation
        self.lands = lands or random.randint(5000, 10000)
        self.wealth = wealth or random.randint(5000, 10000)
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

    def _str_(self):
        return (f"{self.name}: Weapons={self.weapons}, Warriors={self.warriors}, "
                f"Budget={self.budget}, Lands={self.lands} sq km, Wealth={self.wealth} gold, "
                f"Points: {self.calculate_points()}")

# Function to update marker colors
def update_marker_color(empire_name, color):
    oval = markers.get(empire_name)
    if oval:
        canvas.itemconfig(oval, fill=color)
    root.update_idletasks()

# Battle logic
def battle(empire1, empire2, empires, empire_lock=threading.Lock()):
    with empire_lock:
        print(f"\nBattle Start: {empire1.name} vs {empire2.name}")
        update_marker_color(empire1.name, "red")
        update_marker_color(empire2.name, "red")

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
        update_marker_color(empire1.name, "green")
        update_marker_color(empire2.name, "green")

        if loser in empires:
            empires.remove(loser)
            canvas.itemconfig(markers[loser.name], state="hidden")

# Main game loop
def main_game_loop(selected_country=None, player_empire=None):
    empires = [
        Empire("Vikings"),
        Empire("Mongolia"),
        Empire("Rome"),
        Empire("Russia"),
        Empire("Atacama"),
        Empire("Greece"),
        Empire("China"),
        Empire("France"),
        Empire("Egypt"),
        Empire("Britain")
    ]

    # Replace the selected country with the player's customized empire
    if player_empire:
        empires = [empire for empire in empires if empire.name != selected_country]
        empires.append(player_empire)

    # Battle loop for simulation
    while len(empires) > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = []
            for _ in range(len(empires) // 2):
                if len(empires) < 2:
                    break
                empire1, empire2 = random.sample(empires, 2)
                futures.append(executor.submit(battle, empire1, empire2, empires))
            concurrent.futures.wait(futures)

    winner = empires[0]
    print(f"\nAll empires conquered! {winner.name} owns the world.")

# The allocate_resources function that triggers the start of the simulation
def allocate_resources(country_name):
    total_allocation = sum(int(entry.get() or 0) for entry in [weapons_entry, warriors_entry, lands_entry, wealth_entry])
    if total_allocation > 50000:
        error_label.config(text="Error: Allocated budget exceeds 50,000 points!", fg="red")
    else:
        player_empire = Empire(
            country_name,
            weapons=int(weapons_entry.get() or 0),
            warriors=int(warriors_entry.get() or 0),
            lands=int(lands_entry.get() or 0),
            wealth=int(wealth_entry.get() or 0)
        )
        allocation_screen.destroy()  # Dismiss the resource allocation screen
        canvas.pack()  # Repack the canvas to show the simulation screen
        threading.Thread(target=lambda: main_game_loop(selected_country=country_name, player_empire=player_empire)).start()

# Function to show the resource allocation screen for the user
def show_allocation_screen(country_name):
    selection_screen.destroy()  # Dismiss the country selection screen

    global allocation_screen, weapons_entry, warriors_entry, lands_entry, wealth_entry, error_label
    allocation_screen = tk.Frame(root)
    allocation_screen.pack(fill="both", expand=True)

    title_label = tk.Label(allocation_screen, text=f"Allocate Resources for {country_name}", font=("Arial", 24, "bold"), pady=20)
    title_label.pack()

    instructions_label = tk.Label(allocation_screen, text="Allocate a total of 50,000 points across the categories below.", font=("Arial", 16))
    instructions_label.pack()

    def create_entry_row(label_text):
        frame = tk.Frame(allocation_screen)
        frame.pack(pady=5)
        label = tk.Label(frame, text=label_text, font=("Arial", 14))
        label.pack(side="left", padx=5)
        entry = tk.Entry(frame, font=("Arial", 14))
        entry.pack(side="left")
        return entry

    # Create entry fields for resource allocation
    weapons_entry = create_entry_row("Weapons:")
    warriors_entry = create_entry_row("Warriors:")
    lands_entry = create_entry_row("Lands:")
    wealth_entry = create_entry_row("Wealth:")

    confirm_button = tk.Button(allocation_screen, text="Confirm", font=("Arial", 16), command=lambda: allocate_resources(country_name))
    confirm_button.pack(pady=20)

    error_label = tk.Label(allocation_screen, text="", font=("Arial", 14))
    error_label.pack()

# Function to handle country selection and transition to resource allocation screen
def select_country(country_name):
    show_allocation_screen(country_name)

# Function to display country selection screen
def start_human_game():
    intro_screen.destroy()  # Remove the initial intro screen

    global selection_screen
    selection_screen = tk.Frame(root)
    selection_screen.pack(fill="both", expand=True)

    title_label = tk.Label(selection_screen, text="Select Your Country", font=("Arial", 24, "bold"), pady=20)
    title_label.pack()

    for country in country_centers.keys():
        country_button = tk.Button(selection_screen, text=country, font=("Arial", 16), command=lambda c=country: select_country(c))
        country_button.pack(pady=5)

# Intro screen for game title and mode selection
intro_screen = tk.Frame(root)
intro_screen.pack(fill="both", expand=True)

title_label = tk.Label(intro_screen, text="Domination!", font=("Arial", 36, "bold"), pady=20)
title_label.pack()

simulate_button = tk.Button(intro_screen, text="Simulate", font=("Arial", 16), command=lambda: [intro_screen.destroy(), canvas.pack(), threading.Thread(target=main_game_loop).start()])
simulate_button.pack(pady=10)

play_button = tk.Button(intro_screen, text="Play Yourself", font=("Arial", 16), command=start_human_game)
play_button.pack(pady=10)

# Start the Tkinter event loop
root.mainloop()






