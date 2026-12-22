from scipy.optimize import minimize_scalar

class PricingModel:
    def __init__(self, market_demand, sensitivity, unit_cost, fixed_cost):
        self.market_demand = market_demand
        self.sensitivity = sensitivity
        self.unit_cost = unit_cost
        self.fixed_cost = fixed_cost

    def demand(self, price):
        return max(0, self.market_demand - self.sensitivity * price)

    def revenue(self, price):
        return price * self.demand(price)

    def total_cost(self, price):
        return self.fixed_cost + self.unit_cost * self.demand(price)

    def profit(self, price):
        return self.revenue(price) - self.total_cost(price)

    def elasticity(self, price):
        quantity = self.demand(price)

        if quantity == 0:
            return None

        return -self.sensitivity * price / quantity

    def marginal_revenue(self, price):
        quantity = self.demand(price)
        return (self.market_demand - 2 * quantity) / self.sensitivity

    def marginal_cost(self):
        return self.unit_cost

    def optimal_price(self):
        a = self.market_demand
        b = self.sensitivity
        c = self.unit_cost

        price = (a + b * c) / (2 * b)

        return min(price, a / b)

    def numerical_optimal_price(self):
        max_price = self.market_demand / self.sensitivity

        result = minimize_scalar(
            lambda price: -self.profit(price),
            bounds=(0, max_price),
            method="bounded"
        )

        return max(
            [0, result.x, max_price],
            key=self.profit
        )

    def optimal_summary(self):
        price = self.optimal_price()

        return {
            "Price": price,
            "Demand": self.demand(price),
            "Revenue": self.revenue(price),
            "Total Cost": self.total_cost(price),
            "Profit": self.profit(price),
            "Elasticity": self.elasticity(price)
        }
    def revenue_maximizing_price(self):
        return self.market_demand / (2 * self.sensitivity)

    def break_even_prices(self):
        a = self.market_demand
        b = self.sensitivity
        c = self.unit_cost
        f = self.fixed_cost

        discriminant = (a + b * c)**2 - 4 * b * (a * c + f)

        if discriminant < 0:
            return []

        p1 = (a + b * c - discriminant**0.5) / (2 * b)
        p2 = (a + b * c + discriminant**0.5) / (2 * b)

        prices = []

        for price in [p1, p2]:
            if 0 <= price <= a / b and price not in prices:
                prices.append(price)

        return prices