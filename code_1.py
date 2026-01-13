import tkinter as tk
from PIL import Image, ImageTk
import random
import threading
import time
import concurrent.futures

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

        self.has_nuclear_bomb = self.technology >= 20000  
        self.lock = threading.Lock()

    def use_nuclear_bomb(self):
        if self.has_nuclear_bomb:
            self.has_nuclear_bomb = False
            return True
        return False

    def calculate_points(self):
        return (self.weapons * 4 + self.warriors * 5 + self.technology * 3
                + self.Skills * 5 + self.resources * 3)

    def lose_random_percentage(self):
        reduction_percentage = random.randint(15, 100) / 100
        with self.lock:
            self.weapons = int(self.weapons * (1 - reduction_percentage))
            self.warriors = int(self.warriors * (1 - reduction_percentage))
            self.technology = int(self.technology * (1 - reduction_percentage))
            self.Skills = int(self.Skills * (1 - reduction_percentage))
            self.resources = int(self.resources * (1 - reduction_percentage))
        return reduction_percentage

    def absorb_resources(self, other_empire):
        with self.lock:
            self.weapons += other_empire.weapons
            self.warriors += other_empire.warriors
            self.technology += other_empire.technology
            self.Skills += other_empire.Skills
            self.resources += other_empire.resources

    def __str__(self):
        return (f"{self.name}: Weapons={self.weapons}, Warriors={self.warriors}, "
                f"Technology={self.technology}, Skills={self.Skills}, Resources={self.resources}, "
                f"Has Nuclear Bomb: {self.has_nuclear_bomb}, Points: {self.calculate_points()}")

class Game:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("1000x700")
        self.canvas = tk.Canvas(self.root, width=1000, height=700)
        self.battle_log_widget = None
        self.markers = {}
        self.country_centers = {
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
        self.battle_reds = ["#FF0000"]

    def show_main_map(self):
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="black")
        self.canvas.config(bg="black", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        
        log_frame = tk.Frame(self.root, width=200, bg="#f9f9f9") 
        log_frame.pack(side="right", fill="y")
        
        battle_log = tk.Text(
            log_frame, font=("Times New Roman", 12), width=30, height=40, wrap="word",
            state="disabled", bg="#f9f9f9", fg="black")
        battle_log.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(log_frame, command=battle_log.yview)
        scrollbar.pack(side="right", fill="y")
        battle_log.config(yscrollcommand=scrollbar.set)
        
        self.battle_log_widget = battle_log
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))

    def update_battle_log(self, text):
        self.battle_log_widget.config(state="normal")    
        self.battle_log_widget.insert("end", text + "\n")   
        self.battle_log_widget.config(state="disabled")      
        self.battle_log_widget.see("end")

    def initialize_map(self):
        image_path = "Domination-main/map.png"
        background_image = Image.open(image_path)
        scaled_image = background_image.resize((950, 650))
        background_photo = ImageTk.PhotoImage(scaled_image)
        
        self.canvas.create_image(500, 350, anchor="center", image=background_photo)
        self.canvas.image = background_photo  
        
        for country, (x, y) in self.country_centers.items():
            oval = self.canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill="green")
            self.canvas.create_text(x, y + 25, text=country, fill="black", font=("Times New Roman", 12))
            self.markers[country] = oval

    def update_marker_color(self, empire_name, color):
        oval = self.markers.get(empire_name)
        if oval:
            self.canvas.itemconfig(oval, fill=color)
        self.root.update_idletasks()

    def battle(self, empire1, empire2, empires, empire_lock):
        with empire_lock:
            print(f"Battle Start: {empire1.name} vs {empire2.name}")
            self.update_battle_log(f"Battle Start: {empire1.name} vs {empire2.name}")
            self.update_marker_color(empire1.name, "red")
            self.update_marker_color(empire2.name, "red")
        
        time.sleep(5)

        if empire1.has_nuclear_bomb and empire2.has_nuclear_bomb:
            self.update_battle_log(f"{empire1.name} and {empire2.name} both used nuclear bombs! Both are destroyed!")
            empires.remove(empire1)
            empires.remove(empire2)
            self.canvas.itemconfig(self.markers[empire1.name], state="hidden")
            self.canvas.itemconfig(self.markers[empire2.name], state="hidden")
            return
        elif empire1.has_nuclear_bomb:
            self.update_battle_log(f"{empire1.name} used a nuclear bomb and destroyed {empire2.name}!")
            empire1.use_nuclear_bomb()
            empires.remove(empire2)
            self.canvas.itemconfig(self.markers[empire2.name], state="hidden")
            return
        elif empire2.has_nuclear_bomb:
            self.update_battle_log(f"{empire2.name} used a nuclear bomb and destroyed {empire1.name}!")
            empire2.use_nuclear_bomb()
            empires.remove(empire1)
            self.canvas.itemconfig(self.markers[empire1.name], state="hidden")
            return

        points1 = empire1.calculate_points()
        points2 = empire2.calculate_points()
        winner, loser = (empire1, empire2) if points1 > points2 else (empire2, empire1)
        winner.lose_random_percentage()
        loser.lose_random_percentage()
        winner.absorb_resources(loser)

        with empire_lock:
            self.update_battle_log(f"Winner: {winner.name} absorbed {loser.name}")
            self.update_marker_color(winner.name, "green")
            empires.remove(loser)
            self.canvas.itemconfig(self.markers[loser.name], state="hidden")

    def main_game_loop(self):
        empires = [Empire(name) for name in self.country_centers.keys()]
        weather_event_triggered = False
        empire_lock = threading.Lock()
        round_counter = 1

        while len(empires) > 1:
            print(f"\nRound {round_counter}")
            self.update_battle_log(f"Round {round_counter}")
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                futures = []
                for _ in range(len(empires) // 2):
                    if len(empires) < 2:
                        break
                    empire1, empire2 = random.sample(empires, 2)
                    futures.append(executor.submit(self.battle, empire1, empire2, empires, empire_lock))
                concurrent.futures.wait(futures)
            round_counter += 1

        winner = empires[0]
        self.update_battle_log("\nAll empires conquered!")
        self.update_battle_log(f"{winner.name} owns the world")
        self.update_battle_log(f"Final Stats:\n{winner}")

    def create_intro_screen(self):
        intro_screen = tk.Frame(self.root)
        intro_screen.pack(fill="both", expand=True)
        
        intro_image_path = "Domination-main/old map.jpg"
        intro_background = Image.open(intro_image_path)
        intro_background = intro_background.resize((1000, 700), Image.Resampling.LANCZOS)
        intro_photo = ImageTk.PhotoImage(intro_background)
        
        intro_canvas = tk.Canvas(intro_screen, width=1000, height=700, highlightthickness=0)
        intro_canvas.pack(fill="both", expand=True)
        intro_canvas.create_image(0, 0, anchor="nw", image=intro_photo)
        intro_canvas.image = intro_photo 
        
        intro_canvas.create_rectangle(200, 100, 800, 200, fill="black", stipple="gray50", outline="")
        intro_canvas.create_text(500, 150, text="The Last One Standing!", font=("Times New Roman", 36, "bold"), fill="white")
        
        simulation_button = tk.Button(self.root, text="Simulation", font=("Times New Roman", 16),
                                      command=lambda: [intro_screen.destroy(), self.show_main_map(), self.start_simulation()])
        intro_canvas.create_window(500, 300, window=simulation_button)

game = Game()
game.create_intro_screen()
game.initialize_map()
game.root.mainloop()
