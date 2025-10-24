"""
Good class representing a product/artifact in the economy
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Good:
    """
    Represents a good (product/artifact) in the TAP economy

    Attributes:
        id: Unique identifier for this good
        parents: List of good IDs that were combined to create this good
        creation_time: Time step when this good was created
        is_food: True if this is part of the initial food set (M0)
        is_alive: False if this good has "died" (death rate mu > 0)
    """

    id: int
    parents: List[int] = field(default_factory=list)
    creation_time: int = 0
    is_food: bool = False
    is_alive: bool = True

    def __post_init__(self):
        """Validate good attributes"""
        assert self.id >= 0, "Good ID must be non-negative"
        assert self.creation_time >= 0, "Creation time must be non-negative"
        if self.is_food:
            assert len(self.parents) == 0, "Food set goods have no parents"
            assert self.creation_time == 0, "Food set goods created at t=0"

    @property
    def num_parents(self) -> int:
        """Number of parents used to create this good"""
        return len(self.parents)

    def kill(self):
        """Mark this good as dead (for death rate mu)"""
        self.is_alive = False

    def __repr__(self) -> str:
        food_str = " [FOOD]" if self.is_food else ""
        alive_str = "" if self.is_alive else " [DEAD]"
        parent_str = f" from {self.parents}" if self.parents else ""
        return f"Good({self.id}{food_str}{alive_str}, t={self.creation_time}{parent_str})"

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, Good):
            return self.id == other.id
        return False
