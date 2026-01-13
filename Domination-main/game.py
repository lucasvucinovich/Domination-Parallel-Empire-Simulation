#Libraries
import tkinter as tk
from PIL import Image, ImageTk
import random
import threading
import time
import pygame
import concurrent.futures

# Initialize the main tkinter window
root = tk.Tk()
root.geometry("1000x700")

# Function to play background music using pygame
def play_music():
    pygame.mixer.init()
    try:
        pygame.mixer.music.load("Main Title (From The Game Of Thrones Soundtrack).mp3")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)  # Loop indefinitely
    except pygame.error as e:
        print(f"Error loading or playing music: {e}")

# Start music in a separate thread to prevent blocking the UI
def start_music_thread():
    threading.Thread(target=play_music, daemon=True).start()

start_music_thread()  # Start background music

# Display the main game map
def show_main_map():
    root.attributes("-fullscreen", True)  # Fullscreen
    root.configure(bg="black")
    canvas.config(bg="black", highlightthickness=0)  # Black background for the canvas
    canvas.pack(side="left", fill="both", expand=True)  # Expand canvas to fill screen
    
    # Create a frame for the battle log
    log_frame = tk.Frame(root, width=200, bg="#f9f9f9")
    log_frame.pack(side="right", fill="y")
    
    # Text widget for the battle log
    battle_log = tk.Text(
        log_frame, font=("Times New Roman", 12), width=30, height=40, wrap="word",
        state="disabled", bg="#f9f9f9", fg="black")
    battle_log.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Add scrollbar to the battle log
    scrollbar = tk.Scrollbar(log_frame, command=battle_log.yview)
    scrollbar.pack(side="right", fill="y")
    battle_log.config(yscrollcommand=scrollbar.set)
    
    global battle_log_widget
    battle_log_widget = battle_log  # Store reference to the battle log widget
    root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))  # Exit fullscreen on Escape

# Update battle log with a new message
def update_battle_log(text):
    battle_log_widget.config(state="normal")  # Enable text widget for editing
    battle_log_widget.insert("end", text + "\n")  # Add text at the end
    battle_log_widget.config(state="disabled")  # Disable editing
    battle_log_widget.see("end")  # Scroll to the latest message

# Update ownership labels on the map
def update_map_labels():
    for empire in ownership_history:
        ultimate_owner = ownership_history[empire][-1]
        if empire in labels:
            canvas.itemconfig(labels[empire], text=ultimate_owner)  # Update text for each label

# Start simulation mode in a separate thread
def start_simulation():
    threading.Thread(target=main_game_loop, daemon=True).start()

# Create the game's intro screen
def create_intro_screen():
    global intro_screen
    intro_screen = tk.Frame(root)
    intro_screen.pack(fill="both", expand=True)
    
    # Load and display background image
    intro_image_path = "old map.jpg"
    intro_background = Image.open(intro_image_path)
    intro_background = intro_background.resize((1000, 700), Image.Resampling.LANCZOS)
    intro_photo = ImageTk.PhotoImage(intro_background)
    canvas = tk.Canvas(intro_screen, width=1000, height=700, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_image(0, 0, anchor="nw", image=intro_photo)
    canvas.image = intro_photo  # Keep reference to avoid garbage collection
    
    # Add title and buttons
    canvas.create_rectangle(200, 100, 800, 200, fill="black", stipple="gray50", outline="")
    canvas.create_text(500, 150, text="The Last One Standing!", font=("Times New Roman", 36, "bold"), fill="white")
    simulation_button = tk.Button(root, text="Simulation", font=("Times New Roman", 16),
                                   command=lambda: [intro_screen.destroy(), show_main_map(), start_simulation()])
    user_button = tk.Button(root, text="User", font=("Times New Roman", 16), command=start_human_game)
    canvas.create_window(500, 300, window=simulation_button)  # Position simulation button
    canvas.create_window(500, 360, window=user_button)  # Position user button

# Load and set up the main map background
image_path = "map.png"
background_image = Image.open(image_path)
scaled_image = background_image.resize((950, 650))
background_photo = ImageTk.PhotoImage(scaled_image)
canvas = tk.Canvas(root, width=1000, height=700)
canvas.create_image(500, 350, anchor="center", image=background_photo)

# Define coordinates for country markers and ownership
country_centers = {
    "Vikings": (80, 330), 
    "Mongolia": (300, 335),
    "Rome": (280, 215), 
    "Russia": (740, 200), 
    "Atacama": (310, 520), 
    "Greece": (450, 270), 
    "China": (530, 450), 
    "France": (865, 400), 
    "Egypt": (80, 560),
    "Britain": (740, 590)
}

ownership_history = {country: [country] for country in country_centers}  # Initial ownership for each country
labels = {}
markers = {}

# Create markers and labels for each country on the map
for country, (x, y) in country_centers.items():
    oval = canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill="green")  # Green markers
    text_label = canvas.create_text(x, y + 25, text=country, fill="black", font=("Times New Roman", 12))
    markers[country] = oval
    labels[country] = text_label  # Store references for later updates

# Empire class for managing empire stats and logic
class Empire:  
    def __init__(self, name, weapons=None, warriors=None, technology=None, Skills=None, resources=None):
        self.name = name
        total_budget = 50000
        if None in (weapons, warriors, technology, Skills, resources):
            weights = [random.random() for _ in range(5)]
            total_weights = sum(weights)
            allocations = [int(total_budget * (weight / total_weights)) for weight in weights]
            self.weapons, self.warriors, self.technology, self.Skills, self.resources = allocations
        else:
            self.weapons = weapons
            self.warriors = warriors
            self.technology = technology
            self.Skills = Skills
            self.resources = resources

        self.has_nuclear_bomb = self.technology >= 20000  # Nuclear bomb requires high technology
        self.lock = threading.Lock()

    def use_nuclear_bomb(self):
        if self.has_nuclear_bomb:
            self.has_nuclear_bomb = False
            return True
        return False

    def calculate_points(self):
        # Calculate total points for the empire based on thier values
        return (self.weapons * 4 + self.warriors * 5 + self.technology * 3
                + self.Skills * 5 + self.resources * 3)

    def lose_random_percentage(self):
        # Randomly reduce resources to simulate losses
        reduction_percentage = random.randint(15, 100) / 100
        with self.lock:
            self.weapons = int(self.weapons * (1 - reduction_percentage))
            self.warriors = int(self.warriors * (1 - reduction_percentage))
            self.technology = int(self.technology * (1 - reduction_percentage))
            self.Skills = int(self.Skills * (1 - reduction_percentage))
            self.resources = int(self.resources * (1 - reduction_percentage))
        return reduction_percentage

    def absorb_resources(self, other_empire):
        # Transfer resources from a defeated empire
        with self.lock:
            self.weapons += other_empire.weapons
            self.warriors += other_empire.warriors
            self.technology += other_empire.technology
            self.Skills += other_empire.Skills
            self.resources += other_empire.resources

    def __str__(self):
        return (f"{self.name}: Weapons={self.weapons}, Warriors={self.warriors}, "
                f"Technology={self.technology}, Skills={self.Skills}, Resources={self.resources}, "
                f"Nuclear Bomb: {self.has_nuclear_bomb}, Points: {self.calculate_points()}")

def update_marker_color(empire_name, color):
    oval = markers.get(empire_name)
    if oval:
        canvas.itemconfig(oval, fill=color)
    root.update_idletasks()

# Battle function for managing stats logic, and movements
def battle(empire1, empire2, empires, empire_lock):
    with empire_lock:
        print(f"Battle Start: {empire1.name} vs {empire2.name}")
        update_battle_log(f"Battle Start: {empire1.name} vs {empire2.name}")
        update_marker_color(empire1.name, "red")
        update_marker_color(empire2.name, "red")
    
    time.sleep(5)

    # Nuclear bomb
    if empire1.has_nuclear_bomb and empire2.has_nuclear_bomb:
        update_battle_log(f"{empire1.name} and {empire2.name} both used nuclear bombs! Both are destroyed!")
        empires.remove(empire1)
        empires.remove(empire2)
        canvas.itemconfig(markers[empire1.name], state="hidden")
        canvas.itemconfig(markers[empire2.name], state="hidden")
        return
    elif empire1.has_nuclear_bomb:
        update_battle_log(f"{empire1.name} used a nuclear bomb and destroyed {empire2.name}!")
        empire1.use_nuclear_bomb()
        empires.remove(empire2)
        canvas.itemconfig(markers[empire2.name], state="hidden")
        return
    elif empire2.has_nuclear_bomb:
        update_battle_log(f"{empire2.name} used a nuclear bomb and destroyed {empire1.name}!")
        empire2.use_nuclear_bomb()
        empires.remove(empire1)
        canvas.itemconfig(markers[empire1.name], state="hidden")
        return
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
        print(f"Winner: {winner.name} absorbed {loser.name} after battle.")
        update_battle_log(f"{loser.name} is now under {winner.name}'s control.")
        update_marker_color(winner.name, "green")  
        for empire, history in ownership_history.items():
            if history[-1] == loser.name:
                ownership_history[empire].append(winner.name)
        if loser in empires:
            empires.remove(loser)
            canvas.itemconfig(markers[loser.name], fill="green")  
            ownership_history[loser.name].append(winner.name)
        update_map_labels()  

cold_weather_countries = {"Rome", "France", "Russia", "Greece", "Vikings"}
hot_weather_countries = {"Mongolia", "Atacama", "China", "Britain", "Egypt"}

# Weather problem
def trigger_weather_event(empires, empire_lock):
    weather_type = random.choice(["Winter", "Summer"])
    affected_countries = []
    if weather_type == "Winter":
        message = "Winter is coming!"
        affected_countries = [empire for empire in empires if empire.name not in cold_weather_countries]
    else:
        message = "A sandstorm is coming!"
        affected_countries = [empire for empire in empires if empire.name not in hot_weather_countries]
    with empire_lock:
        box_x1, box_y1 = 250, 60
        box_x2, box_y2 = 750, 120
        box_id = canvas.create_rectangle(box_x1, box_y1, box_x2, box_y2, fill="brown")
        text_id = canvas.create_text((box_x1 + box_x2) // 2, (box_y1 + box_y2) // 2, 
                                      text=message, font=("Times New Roman", 30, "bold"), fill="gold")
        root.update_idletasks()
        update_battle_log(f"{message} Affected Empires: {[empire.name for empire in affected_countries]}")
        root.after(5000, remove_weather_event, box_id, text_id)
        time.sleep(5)
    for empire in affected_countries:
        if empire.resources < 20000:
            reduction_percentage = random.randint(15, 50) / 100
            empire.weapons = int(empire.weapons * (1 - reduction_percentage))
            empire.warriors = int(empire.warriors * (1 - reduction_percentage))
            empire.technology = int(empire.technology * (1 - reduction_percentage))
            empire.Skills = int(empire.Skills * (1 - reduction_percentage))
            empire.resources = int(empire.resources * (1 - reduction_percentage))
            update_battle_log(f"{empire.name} lost {int(reduction_percentage * 100)}% points due to {weather_type}.")
            if weather_type == "Winter":
                update_battle_log(f"Soldiers from {empire.name} Empire are freezing!")
            else:
                update_battle_log(f"Soldiers from {empire.name} Empire are struggling in the sandstorm.")
        else:
            update_battle_log(f"{empire.name} resisted the {weather_type} due to sufficient resources!")

def remove_weather_event(box_id, text_id):
    canvas.delete(box_id)
    canvas.delete(text_id)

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
        Empire("Britain")]
    # User player
    if player_empire:
        empires = [empire for empire in empires if empire.name != selected_country]
        empires.append(player_empire)
    weather_event_triggered = False
    empire_lock = threading.Lock()  
    round_counter = 1  
    while len(empires) > 1:
        print(f"\nRound {round_counter}")
        update_battle_log(f"Round {round_counter}")
        print("\nEmpire Stats:")
        for empire in empires:
            print(f"{empire}")
        if not weather_event_triggered and random.random() < 0.5:
            trigger_weather_event(empires, empire_lock)
            weather_event_triggered = True
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for _ in range(len(empires) // 2):
                if len(empires) < 2:
                    break
                empire1, empire2 = random.sample(empires, 2)
                futures.append(executor.submit(battle, empire1, empire2, empires, empire_lock))
            concurrent.futures.wait(futures)
        update_map_labels()
        round_counter += 1
    winner = empires[0]
    for empire in ownership_history:
        ownership_history[empire] = [winner.name]  
    update_map_labels() 
    update_battle_log("\nAll empires conquered!")
    print("\nAll empires conquered!")
    update_battle_log(f"{winner.name} owns the world")
    print(f"{winner.name} owns the world")
    update_battle_log(f"Final Stats:\n{winner}")
    print(f"Final Stats:\n{winner}")
    text = f"{winner.name} was the last one standing!"
    rect_x1, rect_y1 = 200, 50  
    rect_x2, rect_y2 = 800, 150  
    canvas.create_rectangle(rect_x1, rect_y1, rect_x2, rect_y2, fill="brown")
    canvas.create_text((rect_x1 + rect_x2) // 2, (rect_y1 + rect_y2) // 2,text=text,font=("Times New Roman", 30, "bold"),fill="gold")

# Budget allocation
def allocate_resources(country_name):
    total_allocation = sum(int(entry.get() or 0) for entry in entries.values())
    if total_allocation > 50000:
        error_label.config(text="Error: Allocated budget exceeds 50,000 points!", fg="red")
    else:
        player_empire = Empire(
            country_name,
            weapons=int(entries["Weapons"].get() or 0),
            warriors=int(entries["Warriors"].get() or 0),
            technology=int(entries["Technology"].get() or 0),
            Skills=int(entries["Skills"].get() or 0),
            resources=int(entries["Resources"].get() or 0)
        )
        allocation_screen.destroy()
        show_main_map()
        threading.Thread(target=lambda: main_game_loop(selected_country=country_name, player_empire=player_empire)).start()

# Parameters allocation
def show_allocation_screen(country_name):
    global allocation_screen, entries, error_label
    if selection_screen:
        selection_screen.destroy()
    allocation_screen = tk.Frame(root)
    allocation_screen.pack(fill="both", expand=True)
    title_label = tk.Label(
        allocation_screen,
        text=f"Allocate Resources for {country_name}",
        font=("Times New Roman", 24, "bold"),)
    title_label.pack()
    instructions_label = tk.Label(
        allocation_screen,
        text="Your budget is 50,000. Spend it wisely:",
        font=("Times New Roman", 16),)
    instructions_label.pack()
    entries = {}
    feedback_labels = {}
    info_messages = {
        "Weapons": "Arm your forces",
        "Warriors": "How big is your army?",
        "Technology": "Nuclear Bomb = 20,000",
        "Skills": "How well can your soldiers fight?",
        "Resources": "20,000 = weather protection",}
    for param in ["Weapons", "Warriors", "Technology", "Skills", "Resources"]:
        frame = tk.Frame(allocation_screen)
        frame.pack(pady=5, anchor="w")
        tk.Label(frame, text=f"{param}:", font=("Times New Roman", 14)).pack(side="left")
        entry = tk.Entry(frame, font=("Times New Roman", 14), width=10)
        entry.pack(side="left", padx=5)
        entries[param] = entry
        feedback_label = tk.Label(frame, text="", font=("Times New Roman", 10), fg="Black", width=40, anchor="w")
        feedback_label.pack(side="left", padx=10)
        feedback_labels[param] = feedback_label
        entry.bind("<Enter>", lambda event, fl=feedback_label, msg=info_messages[param]: on_enter_field(event, fl, msg))
        entry.bind("<Leave>", lambda event, fl=feedback_label: on_leave_field(event, fl))
    confirm_button = tk.Button(
        allocation_screen,
        text="Confirm",
        font=("Times New Roman", 16),
        command=lambda: allocate_resources(country_name),)
    confirm_button.pack(pady=20)
    error_label = tk.Label(allocation_screen, text="", font=("Times New Roman", 14), fg="red")
    error_label.pack()

def on_enter_field(event, feedback_label, message):
    feedback_label.config(text=message)

def on_leave_field(event, feedback_label):
    feedback_label.config(text="")

def select_country(country_name):
    show_allocation_screen(country_name)

# Start User playing (not simulation)
def start_human_game():
    global selection_screen
    intro_screen.destroy()  
    selection_screen = tk.Frame(root)
    selection_screen.pack(fill="both", expand=True)
    tk.Label(selection_screen, text="Select Your Empire", font=("Times New Roman", 24, "bold")).pack(pady=20)
    for country in country_centers.keys():
        tk.Button(selection_screen, text=country, font=("Times New Roman", 16),
                  command=lambda c=country: select_country(c)).pack(pady=5)

intro_screen = tk.Frame(root)
intro_screen.pack(fill="both", expand=True)

create_intro_screen()
root.mainloop()
