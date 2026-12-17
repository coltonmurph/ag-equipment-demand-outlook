"""Monthly model run: backtests, final SARIMAX refit, outlook, scenario grid.

Run from anywhere:  python models/train.py
Reads data/warehouse.duckdb (built by build_db.py), writes 5 CSVs to data/outputs/.
The research version with all the explanation lives in notebooks/modeling.ipynb.
"""
from pathlib import Path
import warnings

import duckdb
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

warnings.filterwarnings("ignore")  # SARIMAX convergence warnings clutter the Actions log

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "data" / "outputs"

H = 6                                   # forecast horizon (months)
START = pd.Timestamp("2006-01-01")      # first backtest origin
PURDUE_START = pd.Timestamp("2019-01-01")
LEADS = {"net_farm_income": 8, "SOYBEANS": 8, "CORN": 13}


def gbm_model():
    return HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05,
                                         max_depth=3, random_state=0)


def add_errors(bt):
    bt["error"] = bt["forecast"] - bt["actual"]
    bt["abs_error"] = bt["error"].abs()
    bt["ape"] = bt["abs_error"] / bt["actual"] * 100
    return bt


def add_direction(bt):
    bt["actual_up"] = bt["actual"] > bt["last6"]
    bt["pred_up"] = bt["forecast"] > bt["last6"]
    bt["direction_correct"] = bt["actual_up"] == bt["pred_up"]
    return bt


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    # ---------- load ----------
    con = duckdb.connect(str(DB), read_only=True)
    df = con.sql("select * from model_monthly order by date").df().set_index("date")
    con.close()

    df = df[df["A33AVS_real"].notna()]
    y = df["A33AVS_real"]
    log_y = np.log(y)
    print(f"Target: {y.index.min():%Y-%m} to {y.index.max():%Y-%m}, {len(y)} months")

    origins = y.index[(y.index >= START) & (y.index <= y.index[-1 - H])]

    # ---------- naive monthly backtest ----------
    rows = []
    for origin in origins:
        pos = y.index.get_loc(origin)
        for h in range(1, H + 1):
            rows.append({"origin": origin, "horizon": h, "model": "naive",
                         "forecast": y[origin], "actual": y.iloc[pos + h]})
    bt_naive = add_errors(pd.DataFrame(rows))

    # ---------- SARIMAX monthly backtest ----------
    yoy = pd.DataFrame({c: df[c].pct_change(12, fill_method=None) * 100 for c in LEADS})
    X = pd.DataFrame({f"{c}_lead{L}": yoy[c].shift(L) for c, L in LEADS.items()})
    valid = X.notna().all(axis=1)

    rows = []
    for origin in origins:
        train = (log_y.index <= origin) & valid
        res = SARIMAX(log_y[train], exog=X[train], order=(1, 1, 1)).fit(disp=False)
        pos = y.index.get_loc(origin)
        future = y.index[pos + 1: pos + 1 + H]
        fc = np.exp(res.forecast(steps=H, exog=X.loc[future]))
        for h, (date, value) in enumerate(zip(future, fc), start=1):
            rows.append({"origin": origin, "horizon": h, "model": "sarimax",
                         "forecast": value, "actual": y[date]})
    bt_sarimax = add_errors(pd.DataFrame(rows))
    print("SARIMAX backtest done")

    # ---------- GBM monthly backtest ----------
    feat = pd.DataFrame(index=y.index)
    feat["chg_1m"] = log_y.diff(1)
    feat["chg_3m"] = log_y.diff(3)
    feat["chg_12m"] = log_y.diff(12)
    for c in ["net_farm_income", "SOYBEANS", "CORN"]:
        yc = df[c].pct_change(12, fill_method=None) * 100
        feat[f"{c}_yoy"] = yc
        feat[f"{c}_yoy_3ago"] = yc.shift(3)
        feat[f"{c}_yoy_6ago"] = yc.shift(6)

    rows = []
    for h in range(1, H + 1):
        target = log_y.shift(-h) - log_y
        for origin in origins:
            pos = y.index.get_loc(origin)
            train_idx = y.index[: pos - h + 1]   # only rows whose answer was known at the origin
            y_tr = target.loc[train_idx]
            keep = y_tr.notna()
            model = gbm_model().fit(feat.loc[train_idx][keep], y_tr[keep])
            change = model.predict(feat.loc[[origin]])[0]
            rows.append({"origin": origin, "horizon": h, "model": "gbm",
                         "forecast": np.exp(log_y[origin] + change),
                         "actual": y.iloc[pos + h]})
    bt_gbm = add_errors(pd.DataFrame(rows))
    print("GBM backtest done")

    backtest_monthly = pd.concat([bt_naive, bt_sarimax, bt_gbm], ignore_index=True)

    comparison_monthly = (backtest_monthly
                          .groupby(["model", "horizon"])
                          .agg(mape=("ape", "mean"), mae=("abs_error", "mean"),
                               bias=("error", "mean"), n=("ape", "size"))
                          .round(3).reset_index())

    # ---------- 6-month-average target ----------
    next6_avg = pd.Series([y.iloc[i + 1: i + 1 + H].mean() if i + H < len(y) else np.nan
                           for i in range(len(y))], index=y.index)
    last3_avg = y.rolling(3).mean()
    last6_avg = y.rolling(6).mean()
    target6 = np.log(next6_avg) - np.log(last3_avg)

    simple_cols = ["chg_12m", "net_farm_income_yoy",
                   "net_farm_income_yoy_3ago", "net_farm_income_yoy_6ago"]

    rows = []
    for origin in origins:
        pos = y.index.get_loc(origin)
        if np.isnan(next6_avg[origin]):
            continue
        train_idx = y.index[: pos - H + 1]
        y_tr = target6.loc[train_idx]
        keep = y_tr.notna()

        ridge = make_pipeline(SimpleImputer(), StandardScaler(), Ridge(alpha=1.0))
        ridge.fit(feat.loc[train_idx, simple_cols][keep], y_tr[keep])
        ridge_change = ridge.predict(feat.loc[[origin], simple_cols])[0]

        gbm = gbm_model().fit(feat.loc[train_idx][keep], y_tr[keep])
        gbm_change = gbm.predict(feat.loc[[origin]])[0]

        base = last3_avg[origin]
        for name, fc in [("naive", base),
                         ("ridge", np.exp(np.log(base) + ridge_change)),
                         ("gbm", np.exp(np.log(base) + gbm_change))]:
            rows.append({"origin": origin, "model": name, "forecast": fc,
                         "actual": next6_avg[origin], "last6": last6_avg[origin]})
    bt6 = add_direction(add_errors(pd.DataFrame(rows)))

    # ---------- Purdue comparison (2019+ origins only) ----------
    cii = df["capital_investment_index"]
    feat["cii"] = cii
    feat["cii_3ago"] = cii.shift(3)
    feat["cii_6ago"] = cii.shift(6)
    feat["cii_12ago"] = cii.shift(12)
    feat["cii_yoy"] = cii.diff(12)
    purdue_cols = ["chg_12m", "cii", "cii_3ago", "cii_6ago", "cii_12ago", "cii_yoy"]

    rows = []
    for origin in [o for o in origins if o >= PURDUE_START]:
        pos = y.index.get_loc(origin)
        if np.isnan(next6_avg[origin]):
            continue
        train_idx = y.index[: pos - H + 1]
        X_tr = feat.loc[train_idx, purdue_cols]
        y_tr = target6.loc[train_idx]
        keep = y_tr.notna() & X_tr.notna().all(axis=1)
        x_now = feat.loc[[origin], purdue_cols]
        if keep.sum() < 12 or x_now.isna().any(axis=None):
            continue
        ridge_p = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(X_tr[keep], y_tr[keep])
        change = ridge_p.predict(x_now)[0]
        rows.append({"origin": origin, "model": "ridge_purdue",
                     "forecast": np.exp(np.log(last3_avg[origin]) + change),
                     "actual": next6_avg[origin], "last6": last6_avg[origin]})
    bt6_p = add_direction(add_errors(pd.DataFrame(rows)))

    def summarize(bt, sample):
        out = (bt.groupby("model")
               .agg(mape=("ape", "mean"), mae=("abs_error", "mean"), bias=("error", "mean"),
                    direction_accuracy=("direction_correct", "mean"), n=("ape", "size"))
               .round(3).reset_index())
        out.insert(0, "sample", sample)
        return out

    same = bt6[bt6["origin"].isin(bt6_p["origin"])]
    comparison_6mo = pd.concat([
        summarize(bt6, f"all origins {START:%Y}+"),
        summarize(pd.concat([same, bt6_p]), f"Purdue origins {PURDUE_START:%Y}+"),
    ], ignore_index=True)

    # ---------- final SARIMAX refit: farm income sensitivity ----------
    res = SARIMAX(log_y[valid], exog=X[valid], order=(1, 1, 1)).fit(disp=False)
    name = f"net_farm_income_lead{LEADS['net_farm_income']}"
    beta = res.params[name]
    beta_lo, beta_hi = res.conf_int().loc[name]
    print(f"{name}: coef {beta:.4f} (95% CI {beta_lo:.4f} to {beta_hi:.4f}), p={res.pvalues[name]:.4f}")

    # ---------- outlook: naive 6-month level with backtest error band ----------
    last_date = y.index[-1]
    point = last3_avg.iloc[-1]
    naive_mape = (comparison_monthly[comparison_monthly["model"] == "naive"]
                  .set_index("horizon")["mape"])
    future_dates = pd.date_range(last_date + pd.offsets.MonthBegin(1), periods=H, freq="MS")
    forecast_outlook = pd.DataFrame({
        "date": future_dates,
        "horizon": range(1, H + 1),
        "forecast": point,
        "mape_pct": [naive_mape[h] for h in range(1, H + 1)],
    })
    forecast_outlook["low"] = forecast_outlook["forecast"] * (1 - forecast_outlook["mape_pct"] / 100)
    forecast_outlook["high"] = forecast_outlook["forecast"] * (1 + forecast_outlook["mape_pct"] / 100)
    forecast_outlook["last_actual_date"] = last_date
    forecast_outlook = forecast_outlook.round(2)

    # ---------- scenario grid for the What-If page ----------
    changes = np.arange(-30, 31, 5)
    effect = (np.exp(beta * changes) - 1) * 100
    effect_lo = (np.exp(beta_lo * changes) - 1) * 100
    effect_hi = (np.exp(beta_hi * changes) - 1) * 100
    scenario_grid = pd.DataFrame({
        "farm_income_growth_change_pts": changes,
        "effect_pct": effect,
        # min/max so "smaller" and "larger" read right on both sides of zero
        "effect_smaller_pct": np.where(changes >= 0, effect_lo, effect_hi),
        "effect_larger_pct": np.where(changes >= 0, effect_hi, effect_lo),
        "shipments_if_applied": point * (1 + effect / 100),
    }).round(2)
    scenario_grid["coef"] = round(beta, 6)
    scenario_grid["coef_low"] = round(beta_lo, 6)
    scenario_grid["coef_high"] = round(beta_hi, 6)

    # ---------- save ----------
    forecast_outlook.to_csv(OUT / "forecast_outlook.csv", index=False)
    scenario_grid.to_csv(OUT / "scenario_grid.csv", index=False)
    comparison_monthly.to_csv(OUT / "model_comparison_monthly.csv", index=False)
    comparison_6mo.to_csv(OUT / "model_comparison_6mo.csv", index=False)
    backtest_monthly.round(4).to_csv(OUT / "backtest_monthly.csv", index=False)

    print("\nMonthly MAPE by horizon:")
    print(comparison_monthly.pivot(index="horizon", columns="model", values="mape"))
    print("\n6-month-average comparison:")
    print(comparison_6mo[["sample", "model", "mape", "direction_accuracy", "n"]])
    print(f"\nSaved 5 files to {OUT}")


if __name__ == "__main__":
    main()