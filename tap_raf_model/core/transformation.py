"""
ProductTransformation class representing a production process
"""

from dataclasses import dataclass, field
from typing import List, Set


@dataclass
class ProductTransformation:
    """
    Represents a product transformation: inputs -> output with catalysts

    In the TAP model, each good is created from a specific combination of parent goods.
    This transformation can be catalyzed by other goods in the economy.

    Attributes:
        id: Unique identifier for this transformation
        inputs: List of good IDs that are inputs (parents)
        output: Good ID that is produced
        catalysts: Set of good IDs that catalyze this transformation
        creation_time: Time step when this transformation was introduced
    """

    id: int
    inputs: List[int]
    output: int
    catalysts: Set[int] = field(default_factory=set)
    creation_time: int = 0

    def __post_init__(self):
        """Validate transformation attributes"""
        assert self.id >= 0, "Transformation ID must be non-negative"
        assert len(self.inputs) > 0, "Transformation must have at least one input"
        assert self.output >= 0, "Output must be non-negative"
        assert self.creation_time >= 0, "Creation time must be non-negative"
        # Ensure output is not in inputs (no self-production)
        assert self.output not in self.inputs, "Output cannot be its own input"

    @property
    def num_inputs(self) -> int:
        """Number of input goods"""
        return len(self.inputs)

    @property
    def num_catalysts(self) -> int:
        """Number of catalysts"""
        return len(self.catalysts)

    @property
    def is_catalyzed(self) -> bool:
        """Whether this transformation has at least one catalyst"""
        return len(self.catalysts) > 0

    def add_catalyst(self, good_id: int):
        """Add a catalyst to this transformation"""
        assert good_id >= 0, "Catalyst ID must be non-negative"
        # Output cannot catalyze its own production (would be circular at single step)
        # However, we allow it as it can be part of larger cycles
        self.catalysts.add(good_id)

    def remove_catalyst(self, good_id: int):
        """Remove a catalyst from this transformation"""
        self.catalysts.discard(good_id)

    def has_catalyst_from(self, available_goods: Set[int]) -> bool:
        """
        Check if this transformation has a catalyst from a given set of goods

        Args:
            available_goods: Set of good IDs that are available

        Returns:
            True if at least one catalyst is in available_goods
        """
        return len(self.catalysts & available_goods) > 0

    def inputs_available_from(self, available_goods: Set[int]) -> bool:
        """
        Check if all inputs are available from a given set of goods

        Args:
            available_goods: Set of good IDs that are available

        Returns:
            True if all inputs are in available_goods
        """
        return all(inp in available_goods for inp in self.inputs)

    def __repr__(self) -> str:
        catalyst_str = f" [{len(self.catalysts)} cats]" if self.catalysts else " [no cat]"
        return f"T{self.id}({self.inputs} -> {self.output}{catalyst_str})"

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, ProductTransformation):
            return self.id == other.id
        return False
