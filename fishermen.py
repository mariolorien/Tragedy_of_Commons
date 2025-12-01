from typing import List, Dict, Optional 
import numpy as np


class Fishermen: 
    def __init__ (self, catch_rate = 5, number_of_fishermen = 2) -> None:
        self.catch_rate: int = catch_rate  # number of fishes caught per cycle 
        self.number_of_fishermen: int = number_of_fishermen # Number of fishermen in the simulation 
        self.catch_history: dict[int, int] = {} # keep trach of the amont of fish caught in a cycle; cycle (main key) + qty


    def get_total_catch(self) -> int:
        """
        Returns the total number of fish caught in a cycle 
        """
        return self.number_of_fishermen * self.catch_rate 

    def caught_fish(self, cycle: int) -> dict: 
        """
        Compute and stores the total catch for a given cycle 
        """
        total = self.get_total_catch()

        self.catch_history[cycle]= total 
        return  total 

    


        