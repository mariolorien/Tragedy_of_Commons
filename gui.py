"""
gui.py

Very simple GUI for the Tragedy of the Commons simulation.
- Controls at the TOP.
- Big blue canvas underneath.
- Big yellow fish.
"""

import random
from typing import Optional

import tkinter as tk
from tkinter import messagebox

from lake import Lake
from fishermen import Fishermen
from controller import Controller


class SimulationGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Tragedy of the Commons Simulation")

        # Force a decent size window so the canvas isn't squashed or off-screen
        self.root.geometry("900x700+100+100")

        self.lake: Optional[Lake] = None
        self.fishermen: Optional[Fishermen] = None
        self.controller: Optional[Controller] = None

        self._create_widgets()

    def _create_widgets(self) -> None:
        """
        Layout:
        - TOP: control panel (entries + buttons) in a frame.
        - BOTTOM: display frame with a big canvas + labels.
        """

        # TOP: controls
        self.control_frame = tk.Frame(self.root, padx=10, pady=10, bg="#f0f0f0")
        self.control_frame.pack(side=tk.TOP, fill=tk.X)

        # Number of fishermen
        tk.Label(self.control_frame, text="Number of fishermen:", bg="#f0f0f0").grid(row=0, column=0, sticky="w")
        self.entry_fishermen = tk.Entry(self.control_frame, width=10)
        self.entry_fishermen.insert(0, "2")
        self.entry_fishermen.grid(row=0, column=1, padx=5, pady=2)

        # Catch rate
        tk.Label(self.control_frame, text="Catch rate (fish/cycle):", bg="#f0f0f0").grid(row=1, column=0, sticky="w")
        self.entry_catch_rate = tk.Entry(self.control_frame, width=10)
        self.entry_catch_rate.insert(0, "5")
        self.entry_catch_rate.grid(row=1, column=1, padx=5, pady=2)

        # Reproduction
        tk.Label(self.control_frame, text="Reproduction (fish/cycle):", bg="#f0f0f0").grid(row=2, column=0, sticky="w")
        self.entry_reproduction = tk.Entry(self.control_frame, width=10)
        self.entry_reproduction.insert(0, "20")
        self.entry_reproduction.grid(row=2, column=1, padx=5, pady=2)

        # Initial stock
        tk.Label(self.control_frame, text="Initial stock (fish):", bg="#f0f0f0").grid(row=0, column=2, sticky="w", padx=(20, 0))
        self.entry_stock = tk.Entry(self.control_frame, width=10)
        self.entry_stock.insert(0, "150")
        self.entry_stock.grid(row=0, column=3, padx=5, pady=2)

        # Capacity
        tk.Label(self.control_frame, text="Capacity (fish):", bg="#f0f0f0").grid(row=1, column=2, sticky="w", padx=(20, 0))
        self.entry_capacity = tk.Entry(self.control_frame, width=10)
        self.entry_capacity.insert(0, "300")
        self.entry_capacity.grid(row=1, column=3, padx=5, pady=2)

        # Buttons
        self.play_button = tk.Button(self.control_frame, text="Play", command=self.start_simulation)
        self.play_button.grid(row=3, column=0, padx=5, pady=5, sticky="ew")

        self.stop_button = tk.Button(self.control_frame, text="Stop", command=self.stop_simulation)
        self.stop_button.grid(row=3, column=1, padx=5, pady=5, sticky="ew")

        self.restart_button = tk.Button(self.control_frame, text="Restart", command=self.restart_simulation)
        self.restart_button.grid(row=3, column=2, padx=5, pady=5, sticky="ew")

        # BOTTOM: display area
        self.display_frame = tk.Frame(self.root, padx=10, pady=10, bg="#ffffff")
        self.display_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Big canvas
        self.lake_canvas = tk.Canvas(self.display_frame, bg="lightblue")
        self.lake_canvas.pack(fill=tk.BOTH, expand=True)

        # Info labels
        self.label_sustainable = tk.Label(self.display_frame, text="Maximum sustainable extraction: -", bg="#ffffff")
        self.label_sustainable.pack()

        self.label_current = tk.Label(self.display_frame, text="Current extraction: -", bg="#ffffff")
        self.label_current.pack()

        self.info_label = tk.Label(self.display_frame, text="Lake status will appear here.", bg="#ffffff")
        self.info_label.pack(pady=5)

    def start_simulation(self) -> None:
        """
        Called when Play is pressed.
        """
        try:
            n_fishers = int(self.entry_fishermen.get())
            catch_rate = int(self.entry_catch_rate.get())
            reproduction = int(self.entry_reproduction.get())
            initial_stock = int(self.entry_stock.get())
            capacity = int(self.entry_capacity.get())
        except ValueError:
            messagebox.showerror("Input error", "Please enter valid integer values.")
            return

        # Create model objects
        self.lake = Lake(stock=initial_stock, capacity=capacity, reproduction=reproduction)
        self.fishermen = Fishermen(catch_rate=catch_rate, number_of_fishermen=n_fishers)
        self.controller = Controller(self.lake, self.fishermen, max_constant_cycles=50)

        # Initial draw + labels
        self.update_info_labels()
        self.draw_fish()

        # Start simulation loop
        self.run_simulation_step()

    def stop_simulation(self) -> None:
        if self.controller is not None:
            self.controller.running = False

    def restart_simulation(self) -> None:
        if self.controller is not None:
            self.controller.running = False

        self.lake = None
        self.fishermen = None
        self.controller = None

        self.lake_canvas.delete("all")
        self.label_sustainable.config(text="Maximum sustainable extraction: -")
        self.label_current.config(text="Current extraction: -")
        self.info_label.config(text="Simulation reset. Press Play to start.")

    def run_simulation_step(self) -> None:
        """
        One simulation step, then schedule next if still running.
        """
        if self.controller is None or self.lake is None or self.fishermen is None:
            return
        if not self.controller.running:
            return

        status = self.controller.run_cycle()

        self.update_info_labels()
        self.draw_fish()

        if status == "running":
            # slower: 1500 ms between cycles
            self.root.after(5500, self.run_simulation_step)
        else:
            if status == "depleted":
                msg = "Lake depleted. Simulation stopped."
            elif status == "capacity":
                msg = "Lake reached capacity. Simulation stopped."
            elif status == "constant":
                msg = "Lake stock stabilised. Simulation stopped."
            else:
                msg = "Simulation stopped."
            messagebox.showinfo("Simulation finished", msg)

    def update_info_labels(self) -> None:
        if self.lake is None or self.fishermen is None:
            return

        sustainable = self.lake.get_sustainable_extraction()
        current = self.fishermen.get_total_catch()

        self.label_sustainable.config(text=f"Maximum sustainable extraction: {sustainable} fish/cycle")
        self.label_current.config(text=f"Current extraction: {current} fish/cycle")
        self.info_label.config(text=f"Cycle: {self.lake.cycle} | Stock: {self.lake.stock} fish")

    def draw_fish(self) -> None:
        """
        Draws a big blue lake and up to 30 big yellow fish.
        """
        if self.lake is None:
            return

        # Clear any old drawing
        self.lake_canvas.delete("all")

        # Get current canvas size (it can resize with window)
        width = self.lake_canvas.winfo_width()
        height = self.lake_canvas.winfo_height()

        # Debug to terminal so we know canvas size and stock
        print(f"[DEBUG] canvas size = {width}x{height}, stock = {self.lake.stock}")

        # If size is still 1x1 (not yet laid out), force a default size
        if width < 10 or height < 10:
            width = 400
            height = 400

        # Draw big blue rectangle as lake background
        self.lake_canvas.create_rectangle(
            0, 0, width, height,
            fill="lightblue",
            outline="blue",
            width=2,
        )

        # How many fish to draw (cap for visibility)
        num_fish_to_draw = min(self.lake.stock, 30)

        for _ in range(num_fish_to_draw):
            # Fish size relative to canvas size (so they are big)
            fw = width // 20
            fh = height // 20

            x = random.randint(0, max(1, width - fw))
            y = random.randint(0, max(1, height - fh))

            self.lake_canvas.create_oval(
                x, y,
                x + fw, y + fh,
                fill="yellow",
                outline="red",
                width=2,
            )


def main() -> None:
        root = tk.Tk()
        app = SimulationGUI(root)
        root.mainloop()


if __name__ == "__main__":
    main()
