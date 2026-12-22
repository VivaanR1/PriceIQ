import streamlit as st
from economics import PricingModel
import numpy as np
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="PriceIQ",
    page_icon="📈",
    layout="wide"
)

st.title("📈 PriceIQ")
st.subheader("Economic Pricing Optimization Tool")

st.write(
    "Analyze consumer demand, pricing strategies, "
    "and profit-maximizing business decisions."
)

# Sidebar inputs
st.sidebar.header("Market Conditions")

market_demand = st.sidebar.number_input(
    "Market Demand (at $0)",
    min_value=1,
    value=1000
)

sensitivity = st.sidebar.number_input(
    "Price Sensitivity",
    min_value=0.1,
    value=20.0
)

unit_cost = st.sidebar.number_input(
    "Production Cost per Unit ($)",
    min_value=0.0,
    value=10.0
)

fixed_cost = st.sidebar.number_input(
    "Fixed Costs ($)",
    min_value=0.0,
    value=500.0
)

max_price = market_demand / sensitivity

price = st.sidebar.slider(
    "Current Selling Price ($)",
    min_value=0.0,
    max_value=float(max_price),
    value=min(30.0, float(max_price))
)

# Create economic model
model = PricingModel(
    market_demand,
    sensitivity,
    unit_cost,
    fixed_cost
)

# Current pricing results
st.header("Current Pricing Analysis")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Quantity Demanded", f"{model.demand(price):,.1f}")
col2.metric("Total Revenue", f"${model.revenue(price):,.2f}")
col3.metric("Total Cost", f"${model.total_cost(price):,.2f}")
col4.metric("Profit", f"${model.profit(price):,.2f}")

# Elasticity analysis
st.header("Economic Analysis")

elasticity = model.elasticity(price)

col1, col2, col3 = st.columns(3)

if elasticity is not None:
    col1.metric("Price Elasticity", f"{elasticity:.2f}")

    if abs(elasticity) > 1:
        col2.metric("Demand Type", "Elastic")
    elif abs(elasticity) < 1:
        col2.metric("Demand Type", "Inelastic")
    else:
        col2.metric("Demand Type", "Unit Elastic")
else:
    col1.metric("Price Elasticity", "Undefined")
    col2.metric("Demand Type", "No Demand")

col3.metric("Marginal Cost", f"${model.marginal_cost():,.2f}")

if model.demand(price) > 0:
    st.write(f"Marginal Revenue: ${model.marginal_revenue(price):,.2f}")

# Optimal pricing
st.header("Optimal Pricing Strategy")

optimal = model.optimal_summary()
improvement = optimal["Profit"] - model.profit(price)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Optimal Price", f"${optimal['Price']:,.2f}")
col2.metric("Optimal Demand", f"{optimal['Demand']:,.1f}")
col3.metric("Maximum Profit", f"${optimal['Profit']:,.2f}")
col4.metric("Profit Improvement", f"${improvement:,.2f}")

# Numerical verification
numerical_price = model.numerical_optimal_price()

st.caption(
    f"Numerical optimization result: ${numerical_price:,.2f}"
)

# Pricing recommendation
if optimal["Demand"] <= 0:
    st.warning(
        "Production costs are too high to justify sales "
        "under the current demand model."
    )
elif price < optimal["Price"] - 0.01:
    st.info(
        "Consider increasing your price to improve profitability."
    )
elif price > optimal["Price"] + 0.01:
    st.info(
        "Consider decreasing your price to improve profitability."
    )
else:
    st.success(
        "Your current price is approximately profit-maximizing."
    )

if optimal["Profit"] < 0:
    st.warning(
        "Even the optimal pricing strategy produces a loss "
        "under the current cost assumptions."
    )

st.header("Economic Visualizations")

prices = np.linspace(0, max_price, 200)

data = pd.DataFrame({
    "Price": prices,
    "Demand": [model.demand(p) for p in prices],
    "Revenue": [model.revenue(p) for p in prices],
    "Total Cost": [model.total_cost(p) for p in prices],
    "Profit": [model.profit(p) for p in prices]
})

col1, col2 = st.columns(2)

demand_fig = px.line(
    data,
    x="Demand",
    y="Price",
    title="Consumer Demand Curve",
    labels={
        "Demand": "Quantity Demanded",
        "Price": "Price ($)"
    }
)

demand_fig.add_scatter(
    x=[model.demand(price)],
    y=[price],
    mode="markers",
    name="Current Price",
    marker=dict(size=12, color="red")
)

col1.plotly_chart(demand_fig, use_container_width=True)

profit_fig = px.line(
    data,
    x="Price",
    y="Profit",
    title="Profit Optimization Curve",
    labels={
        "Price": "Selling Price ($)",
        "Profit": "Profit ($)"
    }
)

profit_fig.add_vline(
    x=optimal["Price"],
    line_dash="dash",
    line_color="green",
    annotation_text="Optimal Price"
)

profit_fig.add_hline(
    y=0,
    line_dash="dot",
    line_color="gray"
)

profit_fig.add_scatter(
    x=[optimal["Price"]],
    y=[optimal["Profit"]],
    mode="markers",
    name="Maximum Profit",
    marker=dict(size=12, color="green")
)

col2.plotly_chart(profit_fig, use_container_width=True)

revenue_fig = px.line(
    data,
    x="Price",
    y=["Revenue", "Total Cost", "Profit"],
    title="Revenue, Cost and Profit Analysis",
    labels={
        "Price": "Selling Price ($)",
        "value": "Amount ($)",
        "variable": "Economic Metric"
    }
)

st.plotly_chart(revenue_fig, use_container_width=True)

quantities = np.linspace(0, market_demand, 200)

marginal_data = pd.DataFrame({
    "Quantity": quantities,
    "Marginal Revenue": (
        market_demand - 2 * quantities
    ) / sensitivity,
    "Marginal Cost": unit_cost
})

marginal_fig = px.line(
    marginal_data,
    x="Quantity",
    y=["Marginal Revenue", "Marginal Cost"],
    title="Marginal Revenue vs. Marginal Cost",
    labels={
        "Quantity": "Quantity Produced",
        "value": "Marginal Value ($)",
        "variable": "Economic Metric"
    }
)

if optimal["Demand"] > 0:
    marginal_fig.add_vline(
        x=optimal["Demand"],
        line_dash="dash",
        line_color="green",
        annotation_text="Optimal Quantity"
    )

st.plotly_chart(marginal_fig, use_container_width=True)

st.header("Pricing Strategy Comparison")

strategies = [
    ("Current Pricing", price),
    ("Revenue Maximization", model.revenue_maximizing_price()),
    ("Profit Maximization", model.optimal_price())
]

break_even = model.break_even_prices()

for i, p in enumerate(break_even):
    strategies.append((f"Break-Even {i + 1}", p))

comparison = []

for strategy, p in strategies:
    comparison.append({
        "Strategy": strategy,
        "Price ($)": p,
        "Quantity": model.demand(p),
        "Revenue ($)": model.revenue(p),
        "Cost ($)": model.total_cost(p),
        "Profit ($)": model.profit(p),
        "Elasticity": model.elasticity(p)
    })

comparison_df = pd.DataFrame(comparison)

st.dataframe(
    comparison_df.round(2),
    use_container_width=True,
    hide_index=True
)

comparison_fig = px.bar(
    comparison_df,
    x="Strategy",
    y=["Revenue ($)", "Cost ($)", "Profit ($)"],
    barmode="group",
    title="Financial Outcomes by Pricing Strategy"
)

st.plotly_chart(
    comparison_fig,
    use_container_width=True
)

if not break_even:
    st.warning(
        "No break-even price exists under the current "
        "market and cost assumptions."
    )

st.download_button(
    label="Download Pricing Analysis (CSV)",
    data=comparison_df.to_csv(index=False),
    file_name="priceiq_analysis.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "PriceIQ | Microeconomics and Computational Optimization | "
    "Developed by Vivaan Ravji"
)

st.caption(
    "Educational simulation based on linear demand and "
    "constant marginal costs. Results are model-based estimates."
)