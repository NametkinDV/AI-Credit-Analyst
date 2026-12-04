def get_value(indicator, year):
    return indicator.values.get(str(year))

def calculation(data):
    indicators = data.financial_indicators
    year = data.reporting_year

    current_assets = get_value(indicators.current_assets, year)
    short_term_liabilities = get_value(indicators.short_term_liabilities, year)
    revenue = get_value(indicators.revenue, year)
    previous_revenue = get_value(indicators.revenue, year - 1)
    net_profit = get_value(indicators.net_profit, year)
    equity = get_value(indicators.equity, year)
    total_assets = get_value(indicators.total_assets, year)

    metrics = {}

    if current_assets is not None and short_term_liabilities:
        metrics["current_ratio"] = (current_assets / short_term_liabilities)
    else: metrics["current_ratio"] = None

    if revenue is not None and revenue != 0 and net_profit is not None:
        metrics["net_profit_margin"] = net_profit / revenue
    else: metrics["net_profit_margin"] = None

    if total_assets is not None and total_assets != 0 and equity is not None:
        metrics["equity_ratio"] = equity / total_assets
    else: metrics["equity_ratio"] = None

    if previous_revenue is not None and previous_revenue != 0 and revenue is not None:
        metrics["previous_growth"] = ((revenue - previous_revenue) / previous_revenue)
    else: metrics["previous_growth"] = None

    return metrics