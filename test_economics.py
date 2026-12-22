import pytest
from economics import PricingModel


def test_demand():
    model = PricingModel(1000, 20, 10, 500)
    assert model.demand(30) == 400


def test_zero_demand():
    model = PricingModel(1000, 20, 10, 500)
    assert model.demand(60) == 0


def test_revenue():
    model = PricingModel(1000, 20, 10, 500)
    assert model.revenue(30) == 12000


def test_total_cost():
    model = PricingModel(1000, 20, 10, 500)
    assert model.total_cost(30) == 4500


def test_profit():
    model = PricingModel(1000, 20, 10, 500)
    assert model.profit(30) == 7500


def test_elasticity():
    model = PricingModel(1000, 20, 10, 500)
    assert model.elasticity(30) == -1.5


def test_undefined_elasticity():
    model = PricingModel(1000, 20, 10, 500)
    assert model.elasticity(50) is None


def test_marginal_revenue():
    model = PricingModel(1000, 20, 10, 500)
    assert model.marginal_revenue(30) == 10


def test_marginal_cost():
    model = PricingModel(1000, 20, 10, 500)
    assert model.marginal_cost() == 10


def test_optimal_price():
    model = PricingModel(1000, 20, 10, 500)
    assert model.optimal_price() == 30


def test_numerical_optimization():
    model = PricingModel(1000, 20, 10, 500)
    assert model.numerical_optimal_price() == pytest.approx(
        30, abs=0.001
    )


def test_revenue_maximization():
    model = PricingModel(1000, 20, 10, 500)
    assert model.revenue_maximizing_price() == 25


def test_break_even():
    model = PricingModel(1000, 20, 10, 500)
    prices = model.break_even_prices()

    assert len(prices) == 2

    for price in prices:
        assert model.profit(price) == pytest.approx(
            0, abs=0.001
        )


def test_no_break_even():
    model = PricingModel(1000, 20, 10, 20000)
    assert model.break_even_prices() == []


def test_high_production_cost():
    model = PricingModel(1000, 20, 60, 500)
    assert model.optimal_price() == 50
    assert model.demand(model.optimal_price()) == 0


def test_profit_maximization():
    model = PricingModel(1000, 20, 10, 500)
    optimal = model.optimal_price()

    for price in range(51):
        assert model.profit(optimal) >= model.profit(price)