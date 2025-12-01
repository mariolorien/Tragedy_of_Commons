# lake.py

from typing import Tuple


class Lake:
    def __init__(self, stock: int = 150, capacity: int = 300, reproduction: int = 30) -> None:
        """
        Create a new Lake instance.

        Parameters
        ----------
        stock : int
            Initial number of fish in the lake.
        capacity : int
            Maximum number of fish the lake can hold.
        reproduction : int
            Number of new fish added to the stock each cycle (reproduction rate).
        """
        # Current number of fish in the lake.
        self.stock: int = stock

        # Maximum number of fish the lake can hold.
        self.capacity: int = capacity

        # Number of fish that are born per cycle.
        self.reproduction: int = reproduction

        # Number of fish caught in the current cycle (set by Controller).
        self.catch: int = 0

        # Cycle counter: how many cycles have passed.
        self.cycle: int = 0

        # Graphical sizes (used by the GUI).
        self.lake_size: Tuple[int, int] = (400, 400)
        self.fish_size: Tuple[int, int] = (16, 16)

    def get_sustainable_extraction(self) -> int:
        """
        Return the maximum sustainable extraction per cycle.

        In this simple model, we assume that if total catch equals
        the reproduction rate, the stock will stay roughly constant.
        So the sustainable extraction is just 'reproduction'.
        """
        return self.reproduction

    def update_stock(self) -> str:
        """
        Update the lake stock for one cycle.

        Steps:
        - Increment the cycle counter.
        - Compute new stock = old stock - catch + reproduction.
        - Apply boundaries: stock cannot go below 0 or above capacity.
        - Return a status string to indicate what happened.

        Returns
        -------
        str
            One of:
            - "depleted"  : stock has reached 0 or below.
            - "capacity"  : stock has reached or exceeded capacity.
            - "running"   : stock is between 0 and capacity.
        """
        # Move to the next cycle.
        self.cycle += 1

        # Compute the updated stock.
        updated_stock = self.stock - self.catch + self.reproduction

        # Depleted case.
        if updated_stock <= 0:
            self.stock = 0
            return "depleted"

        # Capacity reached case.
        if updated_stock >= self.capacity:
            self.stock = self.capacity
            return "capacity"

        # Normal running case.
        self.stock = updated_stock
        return "running"
