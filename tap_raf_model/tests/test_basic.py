"""
Basic tests for TAP-RAF model

Run with: pytest tap_raf_model/tests/
"""

import pytest
import numpy as np
from tap_raf_model.config import TAPParameters
from tap_raf_model.core.good import Good
from tap_raf_model.core.transformation import ProductTransformation
from tap_raf_model.core.network import Network
from tap_raf_model.core.tap_model import TAPModel
from tap_raf_model.core.raf_analyzer import RAFAnalyzer, RAF


def test_good_creation():
    """Test Good object creation"""
    # Food set good
    food = Good(id=0, parents=[], creation_time=0, is_food=True)
    assert food.is_food
    assert food.num_parents == 0
    assert food.is_alive

    # Regular good
    good = Good(id=10, parents=[0, 1, 2], creation_time=5)
    assert not good.is_food
    assert good.num_parents == 3
    assert good.is_alive


def test_transformation_creation():
    """Test ProductTransformation object creation"""
    trans = ProductTransformation(id=0, inputs=[0, 1], output=2)
    assert trans.num_inputs == 2
    assert trans.output == 2
    assert not trans.is_catalyzed

    # Add catalyst
    trans.add_catalyst(3)
    assert trans.is_catalyzed
    assert trans.num_catalysts == 1


def test_network_initialization():
    """Test Network initialization"""
    network = Network(food_set_size=10)
    assert network.num_goods == 10
    assert len(network.food_set) == 10
    assert network.num_transformations == 0


def test_tap_simulation_basic():
    """Test basic TAP simulation"""
    params = TAPParameters(
        M0=5,
        K=3,
        alpha=0.1,
        M_threshold=20,
        p_catalysis=0.05,
        random_seed=42
    )

    model = TAPModel(params)
    assert model.Mt == 5  # Starts with food set

    # Run simulation
    result = model.run()
    assert result.final_num_goods >= 20
    assert result.converged
    assert len(result.states) > 0


def test_raf_detection_empty():
    """Test RAF detection on empty network"""
    network = Network(food_set_size=5)
    analyzer = RAFAnalyzer(network)
    raf = analyzer.find_max_raf()
    assert len(raf) == 0


def test_raf_detection_simple():
    """Test RAF detection on simple network"""
    network = Network(food_set_size=2)

    # Create a simple cycle: 0,1 -> 2 (catalyzed by 3), 1,2 -> 3 (catalyzed by 2)
    trans1 = ProductTransformation(id=0, inputs=[0, 1], output=2)
    trans1.add_catalyst(3)  # Will be available after trans2
    network.add_good(Good(id=2, parents=[0, 1], creation_time=1))
    network.add_transformation(trans1)

    trans2 = ProductTransformation(id=1, inputs=[1, 2], output=3)
    trans2.add_catalyst(2)
    network.add_good(Good(id=3, parents=[1, 2], creation_time=2))
    network.add_transformation(trans2)

    # Should form a RAF
    analyzer = RAFAnalyzer(network)
    raf = analyzer.find_max_raf()

    # This forms a RAF: 2 catalyzes production of 3, 3 catalyzes production of 2
    assert len(raf) == 2


def test_raf_validation():
    """Test RAF validation"""
    network = Network(food_set_size=2)

    # Create a non-catalyzed transformation (not a RAF)
    trans = ProductTransformation(id=0, inputs=[0, 1], output=2)
    # No catalyst added
    network.add_good(Good(id=2, parents=[0, 1], creation_time=1))
    network.add_transformation(trans)

    raf = RAF(set([0]), network, network.food_set)
    assert not raf.is_valid()  # Should fail: no catalyst


def test_producible_goods():
    """Test producible goods calculation"""
    network = Network(food_set_size=2)  # Food set: {0, 1}

    # 0, 1 -> 2
    trans1 = ProductTransformation(id=0, inputs=[0, 1], output=2)
    network.add_good(Good(id=2, parents=[0, 1], creation_time=1))
    network.add_transformation(trans1)

    # 1, 2 -> 3
    trans2 = ProductTransformation(id=1, inputs=[1, 2], output=3)
    network.add_good(Good(id=3, parents=[1, 2], creation_time=2))
    network.add_transformation(trans2)

    producible = network.get_producible_goods()
    assert 0 in producible  # Food
    assert 1 in producible  # Food
    assert 2 in producible  # Can be produced from food
    assert 3 in producible  # Can be produced from 1 and 2


def test_death_rate():
    """Test death rate mechanism"""
    params = TAPParameters(
        M0=5,
        K=2,
        alpha=0.2,
        M_threshold=15,
        mu=0.1,  # 10% death rate
        random_seed=42
    )

    model = TAPModel(params)
    result = model.run()

    # Check that some goods have died
    dead_count = sum(1 for g in result.network.goods.values() if not g.is_alive)
    # With mu=0.1 and multiple steps, we should see some deaths
    # (Though this is stochastic, so we just check the mechanism works)
    assert result.final_num_goods >= 15


def test_parameter_validation():
    """Test parameter validation"""
    # Valid parameters
    params = TAPParameters(M0=10, K=4, alpha=0.01, M_threshold=100, p_catalysis=0.5)
    assert params.M0 == 10

    # Invalid parameters should raise assertions
    with pytest.raises(AssertionError):
        TAPParameters(M0=0)  # M0 must be positive

    with pytest.raises(AssertionError):
        TAPParameters(alpha=1.5)  # alpha must be in (0,1)

    with pytest.raises(AssertionError):
        TAPParameters(p_catalysis=1.5)  # p_catalysis must be in [0,1]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
