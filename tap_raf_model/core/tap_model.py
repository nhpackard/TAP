"""
TAP Model simulation engine

Implements Algorithm 1 from Hordijk et al. (2023), with optimizations and extensions.
"""

import numpy as np
from typing import Optional, Tuple, List
from dataclasses import dataclass, field
from scipy.special import comb
import random

from ..config import TAPParameters
from .good import Good
from .transformation import ProductTransformation
from .network import Network


@dataclass
class SimulationState:
    """State of simulation at a given time step"""
    time: int
    num_goods: int
    num_transformations: int
    num_alive_goods: int
    new_goods_this_step: int = 0


@dataclass
class SimulationResult:
    """Complete result of a TAP simulation run"""
    network: Network
    params: TAPParameters
    final_time: int
    final_num_goods: int
    states: List[SimulationState] = field(default_factory=list)
    converged: bool = True

    @property
    def food_set(self):
        """Food set from network"""
        return self.network.food_set


class TAPModel:
    """
    TAP (Theory of the Adjacent Possible) Model simulation engine

    Implements combinatorial innovation process where new goods are created
    by combining existing goods, with random catalysis assignments.

    Based on Algorithm 1 from Hordijk et al. (2023), Section 2, page 4.
    """

    def __init__(self, params: Optional[TAPParameters] = None):
        """
        Initialize TAP model

        Args:
            params: TAPParameters object (uses defaults if None)
        """
        self.params = params if params is not None else TAPParameters()

        # Set random seed if provided
        if self.params.random_seed is not None:
            np.random.seed(self.params.random_seed)
            random.seed(self.params.random_seed)

        # Initialize network
        self.network = Network(food_set_size=self.params.M0)

        # Simulation state
        self.current_time = 0
        self.next_good_id = self.params.M0  # Food set is 0..M0-1
        self.next_transformation_id = 0

        # Track history
        self.states: List[SimulationState] = []
        self._record_state(new_goods=0)

    def _record_state(self, new_goods: int = 0):
        """Record current state"""
        state = SimulationState(
            time=self.current_time,
            num_goods=self.network.num_goods,
            num_transformations=self.network.num_transformations,
            num_alive_goods=self.network.num_alive_goods,
            new_goods_this_step=new_goods
        )
        self.states.append(state)

    @property
    def Mt(self) -> int:
        """Current number of goods"""
        return self.network.num_goods

    @property
    def Mt_alive(self) -> int:
        """Current number of alive goods (relevant when mu > 0)"""
        return self.network.num_alive_goods

    def run(self) -> SimulationResult:
        """
        Run TAP simulation until Mt >= M_threshold

        Returns:
            SimulationResult with network and statistics
        """
        converged = True

        while self.Mt < self.params.M_threshold:
            self.step()

            # Safety check
            if self.current_time >= self.params.max_time_steps:
                converged = False
                print(f"Warning: Reached max time steps ({self.params.max_time_steps}) "
                      f"with Mt={self.Mt}")
                break

        return SimulationResult(
            network=self.network,
            params=self.params,
            final_time=self.current_time,
            final_num_goods=self.Mt,
            states=self.states,
            converged=converged
        )

    def step(self) -> int:
        """
        Execute one time step of TAP model (Algorithm 1)

        Returns:
            Number of new goods created in this step
        """
        self.current_time += 1
        new_goods_count = 0

        # Get alive goods for combination (relevant when mu > 0)
        if self.params.mu > 0:
            alive_goods = list(self.network.get_alive_goods())
            Mt_effective = len(alive_goods)
        else:
            alive_goods = list(self.network.goods.keys())
            Mt_effective = self.Mt

        # Algorithm 1, lines 5-17: For each possible number of parents i
        for i in range(1, self.params.K + 1):
            if Mt_effective < i:
                # Not enough goods to form i-parent combinations
                continue

            # Line 6: Calculate expected number of new goods from i parents
            # s_i = α^i * C(Mt, i) where C is binomial coefficient
            s_i = (self.params.alpha ** i) * comb(Mt_effective, i, exact=False)

            # Line 7: Draw from Poisson distribution
            r_i = np.random.poisson(s_i)

            # Lines 8-16: Create r_i new goods
            for j in range(r_i):
                # Line 10: Select i random parents
                parents = random.sample(alive_goods, i)

                # Line 9: Create new good
                new_good = Good(
                    id=self.next_good_id,
                    parents=parents,
                    creation_time=self.current_time,
                    is_food=False
                )
                self.network.add_good(new_good)

                # Create product transformation
                transformation = ProductTransformation(
                    id=self.next_transformation_id,
                    inputs=parents,
                    output=new_good.id,
                    creation_time=self.current_time
                )

                # Lines 12-14: Assign catalysis randomly
                self._assign_catalysis(transformation, new_good.id)

                self.network.add_transformation(transformation)

                # Update counters
                self.next_good_id += 1
                self.next_transformation_id += 1
                new_goods_count += 1

        # Apply death rate if mu > 0
        if self.params.mu > 0:
            self._apply_death_rate()

        # Record state
        self._record_state(new_goods=new_goods_count)

        return new_goods_count

    def _assign_catalysis(self, transformation: ProductTransformation, new_good_id: int):
        """
        Assign random catalysis for a new transformation (Algorithm 1, lines 12-14)

        Args:
            transformation: The new transformation to assign catalysis to
            new_good_id: ID of the new good being produced
        """
        # Get all goods that can be catalysts
        if self.params.allow_food_catalysis:
            candidate_goods = list(self.network.goods.keys())
        else:
            candidate_goods = [gid for gid in self.network.goods.keys()
                             if not self.network.goods[gid].is_food]

        # Line 12: For each existing good (now including the new one)
        for y in candidate_goods:
            # Line 13: With probability pc, assign new good as catalyst to production of y
            if random.random() < self.params.p_catalysis:
                # Find transformation that produces y (if it exists and isn't current one)
                for trans_id, trans in self.network.transformations.items():
                    if trans.output == y and trans_id != transformation.id:
                        trans.add_catalyst(new_good_id)

        # Line 14: With probability pc, assign existing goods as catalysts to new transformation
        for y in candidate_goods:
            if random.random() < self.params.p_catalysis:
                transformation.add_catalyst(y)

    def _apply_death_rate(self):
        """
        Apply death rate mu to goods

        Each non-food good dies with probability mu.
        Dead goods cannot be used as parents for new goods.
        """
        for good_id, good in self.network.goods.items():
            if not good.is_food and good.is_alive:
                if random.random() < self.params.mu:
                    good.kill()

    def get_state(self) -> SimulationState:
        """Get current simulation state"""
        return self.states[-1] if self.states else self._record_state()

    def reset(self):
        """Reset simulation to initial state"""
        self.__init__(self.params)

    def __repr__(self) -> str:
        return (f"TAPModel(t={self.current_time}, Mt={self.Mt}, "
                f"transformations={self.network.num_transformations})")
