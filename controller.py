from typing import Optional

from lake import Lake
from fishermen import Fishermen


class Controller:
    def __init__(self, lake: Lake, fishermen: Fishermen, max_constant_cycles: int = 50) -> None:
        """
        Controller for the Tragedy of the Commons simulation.

        Parameters
        ----------
        lake : Lake
            The Lake instance whose stock will be updated each cycle.
        fishermen : Fishermen
            The Fishermen instance that provides total catch per cycle.
        max_constant_cycles : int
            Number of consecutive cycles with (approximately) constant stock
            required to stop the simulation under the 'constant stock' condition.
        """
        # References to the main model components
        self.lake: Lake = lake              # The Lake object used in the simulation.
        self.fishermen: Fishermen = fishermen  # The Fishermen object (for total catch).

        # Simulation control flags and counters
        self.running: bool = True              # Whether the simulation should keep running.
        self.constant_cycles: int = 0          # How many cycles stock has been effectively constant.
        self.max_constant_cycles: int = max_constant_cycles

        # Previous stock level, used to detect "constant" behaviour.
        self.previous_stock: Optional[int] = None

    def run_cycle(self) -> str:
        """
        Run one simulation cycle.

        Steps:
        - Ask Fishermen for the total catch this cycle.
        - Set this catch into the Lake.
        - Call Lake.update_stock() to update stock and cycle.
        - Check stopping conditions:
            * depleted  : stock <= 0
            * capacity  : stock >= capacity
            * constant  : stock unchanged for max_constant_cycles
        - Return a status string.

        Returns
        -------
        str
            One of:
            - "running"   : simulation continues
            - "depleted"  : lake has been depleted
            - "capacity"  : lake reached its capacity
            - "constant"  : stock stable for max_constant_cycles
            - "stopped"   : was already stopped before this call
        """
        # If we already decided to stop, don't do anything else.
        if not self.running:
            return "stopped"

        # 1. Get total catch from fishermen.
        total_catch = self.fishermen.get_total_catch()

        # 2. Pass this catch into the Lake.
        self.lake.catch = total_catch

        # 3. Update the Lake stock and get the immediate status.
        status = self.lake.update_stock()

        # If the Lake says "depleted" or "capacity", we stop here.
        if status in ("depleted", "capacity"):
            self.running = False
            return status

        # 4. Check for "constant stock" behaviour.
        # If we had a previous stock value, compare change.
        if self.previous_stock is not None:
            change = self.lake.stock - self.previous_stock
            if change == 0:
                # No change → treat as constant.
                self.constant_cycles += 1
            else:
                # Stock changed → reset constant counter.
                self.constant_cycles = 0
        else:
            # First time we track.
            self.constant_cycles = 0

        # Update previous stock for the next cycle.
        self.previous_stock = self.lake.stock

        # If stock has been constant long enough, stop the simulation.
        if self.constant_cycles >= self.max_constant_cycles:
            self.running = False
            return "constant"

        # If none of the stopping conditions triggered, we keep running.
        return "running"
