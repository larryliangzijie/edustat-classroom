import io
import numpy as np
import pandas as pd
import plotly.express as px
from scipy.stats import pearsonr
import statsmodels.api as sm

METHODS = ["Descriptive Statistics", "Pearson Correlation", "Simple Linear Regression", "Data Visualization"]
CHARTS = ["Histogram", "Bar chart", "Scatter plot", "Box plot"]
GUIDES = [
    "Summarize the center, spread and range of one numeric variable.",
    "Measure the direction and strength of a linear relationship between two numeric variables.",
    "Estimate how the average outcome changes as one predictor increases.",
    "Explore a distribution, count categories or compare two measurements."
]


def read_data(raw, name):
    if name.lower().endswith(".csv"):
        df = pd.read_csv(io.BytesIO(raw))
    elif name.lower().endswith(".xlsx"):
        df = pd.read_excel(io.BytesIO(raw), engine="openpyxl")
    else:
        raise ValueError("Choose a CSV or XLSX file.")
    if df.empty:
        raise ValueError("The file needs column headings and at least one observation.")
    df.columns = df.columns.map(str)
    if not df.columns.is_unique:
        raise ValueError("Use a unique name for each column.")
    return df


def paired(cfg):
    return cfg["method"] in METHODS[1:3] or (cfg["method"] == METHODS[3] and cfg["chart"] == CHARTS[2])


def analyze(df, cfg):
    method, x, y, chart = (cfg[k] for k in ("method", "x", "y", "chart"))
    if method not in METHODS or (method == METHODS[3] and chart not in CHARTS):
        raise ValueError("Choose an available analysis.")
    pair = paired(cfg)
    if pair and x == y:
        raise ValueError("Choose two different variables.")
    cols = [x, y] if pair else [x]
    if any(c not in df for c in cols):
        raise ValueError("Select a column from the current dataset.")
    data = df[cols].replace([np.inf, -np.inf], np.nan).dropna()
    bar = method == METHODS[3] and chart == CHARTS[1]
    if not bar and any(not pd.api.types.is_numeric_dtype(data[c]) or pd.api.types.is_bool_dtype(data[c]) for c in cols):
        raise ValueError("This method requires numeric variables.")
    n = len(data)
    if n < (3 if method in METHODS[1:3] else 2 if method == METHODS[0] else 1):
        raise ValueError("Too few complete observations. Choose another variable or dataset.")
    a = data[x]
    metrics = {"Sample size": n}
    if method == METHODS[0]:
        metrics.update(Mean=a.mean(), Median=a.median(), **{"Standard deviation": a.std(), "Minimum": a.min(), "Maximum": a.max()})
        note = f"The average {x} is {a.mean():.4g}. Half of the observations lie at or below the median of {a.median():.4g}."
    elif method in METHODS[1:3]:
        b = data[y]
        if min(a.nunique(), b.nunique()) < 2:
            raise ValueError("Both variables must vary across observations.")
        if method == METHODS[1]:
            r, p = pearsonr(a, b)
            metrics.update({"Pearson r": r, "P-value": p})
            note = f"The linear association is {'positive' if r > 0 else 'negative' if r < 0 else 'zero'} (r = {r:.4g}). Association alone cannot establish causation."
        else:
            model = sm.OLS(b.to_numpy(), sm.add_constant(a.to_numpy())).fit()
            metrics.update({"Intercept": model.params[0], "Slope": model.params[1], "R-squared": model.rsquared, "P-value": model.pvalues[1]})
            note = f"A one-unit increase in {x} corresponds to an estimated change of {model.params[1]:.4g} units in {y}. The fitted line explains {model.rsquared:.1%} of the observed variation."
    else:
        note = {"Histogram": "Each bar counts observations in a numeric interval.", "Bar chart": "Each bar counts observations with the same value.", "Scatter plot": "Each point represents one complete pair of observations.", "Box plot": "The box spans the middle half of the observations. The line inside marks the median."}[chart]
    if not all(np.isfinite(v) for v in metrics.values()):
        raise ValueError("The values exceed the numerical range for this calculation.")
    return {"metrics": {k: float(v) if k != "Sample size" else n for k,v in metrics.items()}, "note": note, "excluded": len(df)-n}


def figure(df, c):
    m, x, y, chart = (c[k] for k in ("method","x","y","chart"))
    if m == METHODS[0]:
        return None
    df = df.replace([np.inf,-np.inf], np.nan).dropna(subset=[x,y] if paired(c) else [x])
    if paired(c):
        fig = px.scatter(df, x=x, y=y, trendline="ols" if m == METHODS[2] else None)
    elif chart == CHARTS[1]:
        counts = df[x].value_counts()
        fig = px.bar(x=counts.index.astype(str), y=counts.values, labels={"x":x,"y":"Count"})
    else:
        fig = (px.box if chart == CHARTS[3] else px.histogram)(df, x=x)
    fig.update_traces(marker_color="#6557c6", selector=dict(mode="markers"))
    return fig
