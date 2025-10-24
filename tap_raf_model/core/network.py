"""
Network class representing the product transformation network
"""

import networkx as nx
from typing import Dict, Set, List, Optional, Tuple
from .good import Good
from .transformation import ProductTransformation


class Network:
    """
    Product transformation network with optimized operations for RAF detection

    This class maintains the bipartite graph structure of goods and transformations,
    with efficient caching for frequently accessed properties.

    Attributes:
        goods: Dictionary mapping good ID to Good object
        transformations: Dictionary mapping transformation ID to ProductTransformation
        food_set: Set of good IDs that form the food set (initial M0 goods)
    """

    def __init__(self, food_set_size: int = 10):
        """
        Initialize network with food set

        Args:
            food_set_size: Number of initial goods (M0)
        """
        self.goods: Dict[int, Good] = {}
        self.transformations: Dict[int, ProductTransformation] = {}
        self.food_set: Set[int] = set()

        # NetworkX graph for efficient operations
        # Bipartite: goods (type='good') and transformations (type='transformation')
        self.graph = nx.DiGraph()

        # Caches for optimization (invalidated on modification)
        self._cache_valid = False
        self._cached_producible: Optional[Set[int]] = None
        self._cached_reachable: Optional[Dict[int, Set[int]]] = None

        # Initialize food set
        self._initialize_food_set(food_set_size)

    def _initialize_food_set(self, size: int):
        """Create initial food set goods"""
        for i in range(size):
            good = Good(id=i, parents=[], creation_time=0, is_food=True)
            self.goods[i] = good
            self.food_set.add(i)
            self.graph.add_node(i, type='good', is_food=True)

    def add_good(self, good: Good):
        """
        Add a good to the network

        Args:
            good: Good object to add
        """
        assert good.id not in self.goods, f"Good {good.id} already exists"
        self.goods[good.id] = good
        self.graph.add_node(good.id, type='good', is_food=good.is_food)
        self._invalidate_cache()

    def add_transformation(self, transformation: ProductTransformation):
        """
        Add a transformation to the network

        Args:
            transformation: ProductTransformation object to add
        """
        assert transformation.id not in self.transformations, \
            f"Transformation {transformation.id} already exists"

        self.transformations[transformation.id] = transformation

        # Add transformation node
        trans_node = f"T{transformation.id}"
        self.graph.add_node(trans_node, type='transformation')

        # Add edges: inputs -> transformation -> output
        for inp in transformation.inputs:
            self.graph.add_edge(inp, trans_node, edge_type='input')

        self.graph.add_edge(trans_node, transformation.output, edge_type='output')

        # Add catalysis edges (dashed in visualization)
        for catalyst in transformation.catalysts:
            self.graph.add_edge(catalyst, trans_node, edge_type='catalysis')

        self._invalidate_cache()

    def add_catalyst(self, transformation_id: int, catalyst_good_id: int):
        """
        Add a catalyst to an existing transformation

        Args:
            transformation_id: ID of the transformation
            catalyst_good_id: ID of the good acting as catalyst
        """
        assert transformation_id in self.transformations
        assert catalyst_good_id in self.goods

        trans = self.transformations[transformation_id]
        trans.add_catalyst(catalyst_good_id)

        # Update graph
        trans_node = f"T{transformation_id}"
        self.graph.add_edge(catalyst_good_id, trans_node, edge_type='catalysis')

        self._invalidate_cache()

    def _invalidate_cache(self):
        """Invalidate cached computations"""
        self._cache_valid = False
        self._cached_producible = None
        self._cached_reachable = None

    @property
    def num_goods(self) -> int:
        """Total number of goods"""
        return len(self.goods)

    @property
    def num_transformations(self) -> int:
        """Total number of transformations"""
        return len(self.transformations)

    @property
    def num_alive_goods(self) -> int:
        """Number of alive goods (for death rate mu)"""
        return sum(1 for g in self.goods.values() if g.is_alive)

    def get_alive_goods(self) -> Set[int]:
        """Get set of alive good IDs"""
        return {gid for gid, g in self.goods.items() if g.is_alive}

    def get_producible_goods(
        self,
        transformation_ids: Optional[Set[int]] = None,
        food_set: Optional[Set[int]] = None
    ) -> Set[int]:
        """
        Compute which goods can be produced from a food set using given transformations

        This is a key operation for RAF detection, so it's optimized with caching.

        Args:
            transformation_ids: Set of transformation IDs to use (None = all)
            food_set: Set of good IDs available initially (None = self.food_set)

        Returns:
            Set of good IDs that can be produced
        """
        if food_set is None:
            food_set = self.food_set
        if transformation_ids is None:
            transformation_ids = set(self.transformations.keys())

        # Check cache for full network case
        if (transformation_ids == set(self.transformations.keys()) and
            food_set == self.food_set and
            self._cache_valid and
            self._cached_producible is not None):
            return self._cached_producible.copy()

        # Compute producible goods iteratively
        producible = food_set.copy()
        changed = True

        while changed:
            changed = False
            for tid in transformation_ids:
                trans = self.transformations[tid]
                # Check if all inputs are producible and output is not yet producible
                if (trans.output not in producible and
                    all(inp in producible for inp in trans.inputs)):
                    producible.add(trans.output)
                    changed = True

        # Cache if using full network
        if (transformation_ids == set(self.transformations.keys()) and
            food_set == self.food_set):
            self._cached_producible = producible.copy()
            self._cache_valid = True

        return producible

    def get_catalyzed_transformations(
        self,
        available_goods: Set[int],
        transformation_ids: Optional[Set[int]] = None
    ) -> Set[int]:
        """
        Get transformations that have at least one catalyst from available goods

        Args:
            available_goods: Set of good IDs that are available as catalysts
            transformation_ids: Set of transformation IDs to check (None = all)

        Returns:
            Set of transformation IDs that are catalyzed
        """
        if transformation_ids is None:
            transformation_ids = set(self.transformations.keys())

        catalyzed = set()
        for tid in transformation_ids:
            trans = self.transformations[tid]
            if trans.has_catalyst_from(available_goods):
                catalyzed.add(tid)

        return catalyzed

    def subnetwork(self, transformation_ids: Set[int]) -> 'Network':
        """
        Create a subnetwork containing only specified transformations

        Args:
            transformation_ids: Set of transformation IDs to include

        Returns:
            New Network object with subset of transformations
        """
        # Create new network with same food set
        subnet = Network(food_set_size=0)
        subnet.food_set = self.food_set.copy()

        # Add food set goods
        for fid in self.food_set:
            subnet.goods[fid] = self.goods[fid]
            subnet.graph.add_node(fid, type='good', is_food=True)

        # Add transformations and required goods
        goods_needed = set()
        for tid in transformation_ids:
            trans = self.transformations[tid]
            subnet.transformations[tid] = trans

            # Track which goods are needed
            goods_needed.update(trans.inputs)
            goods_needed.add(trans.output)
            goods_needed.update(trans.catalysts)

        # Add non-food goods that are needed
        for gid in goods_needed:
            if gid not in subnet.goods:
                subnet.goods[gid] = self.goods[gid]
                subnet.graph.add_node(gid, type='good', is_food=False)

        # Rebuild graph edges
        for tid in transformation_ids:
            trans = subnet.transformations[tid]
            trans_node = f"T{tid}"
            subnet.graph.add_node(trans_node, type='transformation')

            for inp in trans.inputs:
                subnet.graph.add_edge(inp, trans_node, edge_type='input')

            subnet.graph.add_edge(trans_node, trans.output, edge_type='output')

            for catalyst in trans.catalysts:
                subnet.graph.add_edge(catalyst, trans_node, edge_type='catalysis')

        return subnet

    def __repr__(self) -> str:
        return (f"Network(goods={self.num_goods}, transformations={self.num_transformations}, "
                f"food_set={len(self.food_set)})")
