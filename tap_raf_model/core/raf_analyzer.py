"""
RAF (Reflexively Autocatalytic and Food-generated) set detection and analysis

Implements RAF algorithm from Hordijk & Steel (2004, 2017) as applied to
TAP product transformation networks.
"""

from dataclasses import dataclass
from typing import Set, Dict, List, Optional, Tuple
import random
from .network import Network


@dataclass
class RAF:
    """
    Represents a Reflexively Autocatalytic and Food-generated (RAF) set

    A RAF set is a subset of transformations such that:
    1. Each transformation is catalyzed by at least one good involved in the RAF
    2. Each good can be produced from the food set through RAF transformations

    Attributes:
        transformation_ids: Set of transformation IDs in this RAF
        network: The full network this RAF is part of
        food_set: Set of good IDs forming the food set
    """
    transformation_ids: Set[int]
    network: Network
    food_set: Set[int]

    def __post_init__(self):
        """Validate RAF"""
        if len(self.transformation_ids) > 0:
            assert self.is_valid(), "Invalid RAF: does not satisfy RAF conditions"

    @property
    def size(self) -> int:
        """Number of transformations in this RAF"""
        return len(self.transformation_ids)

    @property
    def goods_involved(self) -> Set[int]:
        """All goods involved in this RAF (inputs, outputs, catalysts)"""
        goods = set()
        for tid in self.transformation_ids:
            trans = self.network.transformations[tid]
            goods.update(trans.inputs)
            goods.add(trans.output)
            goods.update(trans.catalysts)
        return goods

    @property
    def producible_goods(self) -> Set[int]:
        """Goods that can be produced from food set via RAF transformations"""
        return self.network.get_producible_goods(
            transformation_ids=self.transformation_ids,
            food_set=self.food_set
        )

    def is_valid(self) -> bool:
        """Check if this satisfies RAF conditions"""
        if len(self.transformation_ids) == 0:
            return True

        producible = self.food_set.copy()
        catalyzed = set()

        # Iteratively compute producible goods and catalyzed transformations
        changed = True
        while changed:
            changed = False

            for tid in self.transformation_ids:
                trans = self.network.transformations[tid]

                # Check if transformation is catalyzed by producible goods
                if tid not in catalyzed:
                    if trans.has_catalyst_from(producible):
                        catalyzed.add(tid)
                        changed = True

                # Check if output can be produced
                if (trans.output not in producible and
                    all(inp in producible for inp in trans.inputs)):
                    producible.add(trans.output)
                    changed = True

        # RAF conditions:
        # 1. All transformations must be catalyzed
        if len(catalyzed) != len(self.transformation_ids):
            return False

        # 2. All outputs must be producible from food set
        for tid in self.transformation_ids:
            trans = self.network.transformations[tid]
            if trans.output not in producible:
                return False

        return True

    def subnetwork(self) -> Network:
        """Extract subnetwork containing only this RAF"""
        return self.network.subnetwork(self.transformation_ids)

    def overlaps_with(self, other: 'RAF') -> float:
        """
        Calculate overlap with another RAF

        Returns:
            Fraction of transformations in common (Jaccard similarity)
        """
        if self.size == 0 or other.size == 0:
            return 0.0

        intersection = self.transformation_ids & other.transformation_ids
        union = self.transformation_ids | other.transformation_ids

        return len(intersection) / len(union) if len(union) > 0 else 0.0

    def __repr__(self) -> str:
        return f"RAF(size={self.size}, goods={len(self.goods_involved)})"

    def __len__(self) -> int:
        return self.size

    def __bool__(self) -> bool:
        return self.size > 0


class RAFAnalyzer:
    """
    Analyzer for detecting and studying RAF sets in TAP networks

    Implements the RAF algorithm (Hordijk & Steel 2004) and extensions
    for finding maxRAFs, irrRAFs, and analyzing robustness.
    """

    def __init__(self, network: Optional[Network] = None, food_set: Optional[Set[int]] = None):
        """
        Initialize RAF analyzer

        Args:
            network: Network to analyze (can be set later)
            food_set: Food set to use (defaults to network.food_set)
        """
        self.network = network
        self.food_set = food_set if food_set is not None else (
            network.food_set if network is not None else set()
        )

    def find_max_raf(
        self,
        network: Optional[Network] = None,
        food_set: Optional[Set[int]] = None
    ) -> RAF:
        """
        Find the maximal RAF (maxRAF) in a network

        Implements the iterative removal algorithm from Hordijk & Steel (2004).

        Algorithm:
        1. Start with all transformations as candidates
        2. Iteratively remove transformations that cannot be in a RAF:
           - Not catalyzed by any producible good
           - Has inputs that cannot be produced
        3. Repeat until no more removals occur

        Args:
            network: Network to analyze (uses self.network if None)
            food_set: Food set to use (uses self.food_set if None)

        Returns:
            RAF object with maximal set (empty if no RAF exists)
        """
        if network is None:
            network = self.network
        if food_set is None:
            food_set = self.food_set

        assert network is not None, "Network must be provided"

        # Start with all transformations
        candidates = set(network.transformations.keys())

        if len(candidates) == 0:
            return RAF(set(), network, food_set)

        # Iteratively remove transformations that can't be in RAF
        changed = True
        while changed:
            changed = False

            # Compute currently producible goods
            producible = self._compute_producible(candidates, food_set, network)

            # Compute catalyzed transformations
            catalyzed = self._compute_catalyzed(candidates, producible, network)

            # Remove uncatalyzed or unproducible transformations
            to_remove = set()
            for tid in candidates:
                trans = network.transformations[tid]

                # Check if catalyzed
                if tid not in catalyzed:
                    to_remove.add(tid)
                    continue

                # Check if all inputs are producible
                if not all(inp in producible for inp in trans.inputs):
                    to_remove.add(tid)
                    continue

            if len(to_remove) > 0:
                candidates -= to_remove
                changed = True

        return RAF(candidates, network, food_set)

    def _compute_producible(
        self,
        transformation_ids: Set[int],
        food_set: Set[int],
        network: Network
    ) -> Set[int]:
        """
        Compute goods producible from food set using given transformations

        Args:
            transformation_ids: Set of transformation IDs available
            food_set: Initial goods available
            network: Network containing transformations

        Returns:
            Set of producible good IDs
        """
        return network.get_producible_goods(transformation_ids, food_set)

    def _compute_catalyzed(
        self,
        transformation_ids: Set[int],
        available_goods: Set[int],
        network: Network
    ) -> Set[int]:
        """
        Compute which transformations are catalyzed by available goods

        Args:
            transformation_ids: Set of transformation IDs to check
            available_goods: Set of goods available as catalysts
            network: Network containing transformations

        Returns:
            Set of transformation IDs that are catalyzed
        """
        return network.get_catalyzed_transformations(available_goods, transformation_ids)

    def find_irr_rafs(
        self,
        max_raf: RAF,
        sample_size: int = 100,
        max_attempts: int = 10000
    ) -> List[RAF]:
        """
        Find irreducible RAFs (irrRAFs) within a maxRAF

        An irrRAF is a minimal RAF that cannot be reduced further.
        This uses random sampling as finding all irrRAFs is computationally expensive.

        Args:
            max_raf: The maxRAF to find irrRAFs within
            sample_size: Number of irrRAFs to find
            max_attempts: Maximum attempts to find unique irrRAFs

        Returns:
            List of irrRAF objects
        """
        if len(max_raf) == 0:
            return []

        irr_rafs = []
        found_rafs = set()  # Track unique RAFs by their transformation sets

        attempts = 0
        while len(irr_rafs) < sample_size and attempts < max_attempts:
            attempts += 1

            # Randomly remove transformations until we get an irrRAF
            candidate = max_raf.transformation_ids.copy()
            random.shuffle(list(candidate))  # Random order for removal

            for tid in list(candidate):
                # Try removing this transformation
                test_set = candidate - {tid}

                # Check if remaining set is still a RAF
                test_raf = RAF(test_set, max_raf.network, max_raf.food_set)

                if len(test_set) > 0 and test_raf.is_valid():
                    # Can remove this one, continue reducing
                    candidate = test_set
                # If not valid, keep tid and try next one

            # Check if we found a new unique irrRAF
            candidate_frozen = frozenset(candidate)
            if candidate_frozen not in found_rafs and len(candidate) > 0:
                irr_raf = RAF(candidate, max_raf.network, max_raf.food_set)
                if irr_raf.is_valid():
                    irr_rafs.append(irr_raf)
                    found_rafs.add(candidate_frozen)

        if len(irr_rafs) < sample_size:
            print(f"Warning: Only found {len(irr_rafs)} unique irrRAFs in {attempts} attempts")

        return irr_rafs

    def measure_robustness(self, raf: RAF) -> Dict[int, int]:
        """
        Measure robustness of RAF by removing each transformation individually

        For each transformation in the RAF, measure how much the RAF size
        decreases when that transformation is removed.

        Args:
            raf: RAF to analyze

        Returns:
            Dict mapping transformation ID to RAF size reduction
        """
        robustness = {}

        for tid in raf.transformation_ids:
            # Remove this transformation
            reduced_set = raf.transformation_ids - {tid}

            # Find maxRAF in remaining network
            reduced_raf = self.find_max_raf(
                network=raf.network.subnetwork(reduced_set),
                food_set=raf.food_set
            )

            # Measure reduction
            reduction = raf.size - reduced_raf.size
            robustness[tid] = reduction

        return robustness

    def find_sub_rafs(self, max_raf: RAF, min_size: int = 1) -> List[RAF]:
        """
        Find all subRAFs within a maxRAF above a minimum size

        Warning: This can be computationally expensive for large RAFs.

        Args:
            max_raf: The maxRAF to find subRAFs within
            min_size: Minimum size for subRAFs

        Returns:
            List of subRAF objects
        """
        # For large RAFs, use sampling instead of exhaustive search
        if len(max_raf) > 20:
            print(f"Warning: maxRAF has {len(max_raf)} transformations, "
                  f"using sampling instead of exhaustive search")
            return self.find_irr_rafs(max_raf, sample_size=100)

        # Exhaustive search for smaller RAFs
        # TODO: Implement if needed for specific analysis
        raise NotImplementedError("Exhaustive subRAF search not yet implemented")

    def __repr__(self) -> str:
        return f"RAFAnalyzer(network_size={self.network.num_transformations if self.network else 0})"
