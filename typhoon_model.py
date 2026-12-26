"""Basis risk in parametric typhoon insurance for the Philippines.

Hazard (storm tracks -> wind) -> damage to homes -> payout contract -> price -> test on two new storms.
Run:  python typhoon_model.py            (about 5 minutes; writes output/results.md and three charts)
      python typhoon_model.py --years 20000 --copies 10      (quick run)
"""
import argparse, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import binomtest, spearmanr
warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
PERSONS_PER_HOME = 4.1          # 2020 census average household size
COST_OF_CAPITAL = 0.0475        # Solvency II risk margin rate from 30 January 2027
NEW = ["Tino", "Uwan"]          # storms kept out of the design
WORST = 0.25                    # "worst-hit" = quarter of towns with the highest share of damaged homes
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#8a8a8a"


# ---------------------------------------------------------------- 1. hazard: wind from the storm track
def dense(track, step=0.5):
    """Six-hourly track -> half-hourly positions with wind in m/s and storm motion."""
    t = track.sort_values("time"); h = (t.time - t.time.iloc[0]).dt.total_seconds().values / 3600; n = np.arange(0, h[-1] + 1e-6, step)
    f = lambda c: np.interp(n, h[t[c].notna()], t[c].dropna()) if t[c].notna().sum() > 1 else np.full(len(n), np.nan)
    la, lo, v, p, r = f("lat"), f("lon"), f("wind_kt") * 0.514444, f("pressure_hpa"), f("rmw_nm") * 1.852
    return np.column_stack([la, lo, v, p, np.gradient(lo) * 111.2 * np.cos(np.radians(la)) / step / 3.6, np.gradient(la) * 111.2 / step / 3.6, r])


def town_wind(o, lat, lon, size=1.0, observed_size=False):
    """Highest wind (km/h, one-minute mean) at each town: Holland (1980) profile plus storm motion."""
    o = o[o[:, 2] > 12]; la, lo, v, p, vx, vy, robs = (o[:, i:i + 1] for i in range(7)); la0 = np.radians(la)
    dx = (lon - lo) * 111.2 * np.cos(la0); dy = (lat - la) * 111.2; r = np.maximum(np.hypot(dx, dy), 1.0)
    vs = np.maximum(v - 0.55 * np.hypot(vx, vy), 8.0)                                   # wind without the storm's own motion
    rm = np.clip(46.4 * np.exp(-0.0155 * vs + 0.0169 * np.abs(la)), 8, 80) * size       # Willoughby et al. (2006)
    if observed_size: rm = robs
    b = np.clip(vs ** 2 * 1.15 * np.e / (100 * np.maximum(1010 - p, 5)), 1.0, 2.2)
    f = 2 * 7.292e-5 * np.sin(la0); q = (rm / r) ** b; h = r * 1000 * f / 2
    g = np.sqrt(vs ** 2 * np.exp(1 - q) * q + h ** 2) - h
    w = g + 0.55 * (-vx * dy + vy * dx) / r * np.clip(g / vs, 0, 1)                     # stronger on the right-hand side
    return np.where(r < 500, w, 0).max(0) * 3.6 if len(o) else np.zeros(len(lat))


# ---------------------------------------------------------------- 2. damage and 3. contract
def share_model(d, cols):
    """Logit model for the share of homes damaged."""
    x = lambda z: sm.add_constant(z[cols] / 50.0, has_constant="add"); m = sm.GLM(d.share, x(d), family=sm.families.Binomial()).fit()
    return lambda z: m.predict(x(z)), m


def ramp(x, a, e): return np.clip((np.asarray(x, float) - a) / (e - a), 0, 1)


GRID = {"rain": (np.arange(40, 260, 20), np.arange(80, 421, 20)), "gust": (np.arange(40, 150, 10), np.arange(60, 221, 10)), "wind": (np.arange(60, 190, 10), np.arange(90, 401, 10))}


def unpaid(pay, d): return ((d.share - pay).clip(lower=0) * d.homes).sum() / (d.share * d.homes).sum()


def design(d, index):
    """Choose start a, end e and top payout m so that total payout = total damage and the unpaid share is smallest."""
    best = None; loss = (d.share * d.homes).sum()
    for a in GRID[index][0]:
        for e in GRID[index][1]:
            if e <= a: continue
            r = ramp(d[index], a, e); paid = (r * d.homes).sum()
            if paid <= 0 or loss / paid > 1: continue
            u = unpaid(loss / paid * r, d)
            if best is None or u < best[0]: best = (u, a, e, loss / paid)
    return best[1:]


def payout(d, index, c): return pd.Series(c[2] * ramp(d[index], c[0], c[1]), d.index)


def design_two(d):
    """Contract with both triggers: the larger of the wind payout and a share h of the rain payout."""
    best = None; loss = (d.share * d.homes).sum(); s, n = d.share.values, d.homes.values
    for a in range(100, 171, 10):
        for e in range(a + 30, 401, 20):
            w = ramp(d.wind, a, e)
            for ar in range(80, 241, 40):
                for er in range(ar + 60, 421, 60):
                    q = ramp(d.rain, ar, er)
                    for h in (.1, .2, .35, .5):
                        r = np.maximum(w, h * q); m = loss / (r * n).sum()
                        if m > 1: continue
                        u = (np.clip(s - m * r, 0, None) * n).sum() / loss
                        if best is None or u < best[0]: best = (u, a, e, ar, er, h, m)
    return best[1:]


def payout_two(d, c): return pd.Series(c[5] * np.maximum(ramp(d.wind, c[0], c[1]), c[4] * ramp(d.rain, c[2], c[3])), d.index)


def found(d, index):
    """Share of the worst-hit towns that are paid when the trigger pays exactly that many towns."""
    w = (d.share >= d.share.quantile(1 - WORST)) & (d.share > 0); n = int(w.sum())
    return (w & (d[index].rank(ascending=False, method="first") <= n)).sum() / n


# ---------------------------------------------------------------- 4. price: simulated years
def event_set(tracks, towns, copies, rng, size=1.0, since=1980, noise=1.0):
    la, lo = towns.lat.values, towns.lon.values; hist, year, sims = [], [], []; small = lambda o: o[(o[:, 0] > 2) & (o[:, 0] < 24) & (o[:, 1] > 112) & (o[:, 1] < 132)]
    for i, t in tracks[(tracks.time.dt.year >= since) & (tracks.time.dt.year <= 2024)].groupby("track_id", sort=False):
        if len(t) < 3: continue
        o = small(dense(t))
        if not len(o): continue
        w = town_wind(o, la, lo, size)
        if w.max() < 60: continue
        hist.append(w); year.append(t.time.iloc[0].year)
        for _ in range(copies):                                       # same storm, moved and made weaker or stronger
            z = o.copy(); z[:, 0] += rng.normal(0, .6 * noise); z[:, 1] += rng.normal(0, .6 * noise); k = np.clip(rng.normal(1, .08 * noise), .75, 1.25)
            z[:, 2] *= k; z[:, 3] = 1010 - (1010 - z[:, 3]) * k ** 1.6; sims.append(town_wind(z, la, lo, size).astype(np.float32))
    return np.array(hist), np.array(year), np.array(sims), len(hist) / (2025 - since)


def price(sims, rate, towns, c, years, rng):
    w = (towns.population / towns.population.sum()).values; pay = c[2] * ramp(sims, c[0], c[1]); ev = pay @ w
    n = rng.poisson(rate, years); tot = np.bincount(np.repeat(np.arange(years), n), ev[rng.integers(0, len(ev), n.sum())], years)
    q = np.quantile(tot, [.99, .995]); return dict(average=tot.mean(), one_in_100=q[0], one_in_200=q[1], premium=tot.mean() + COST_OF_CAPITAL * (q[1] - tot.mean())), pay.mean(0) * rate


# ---------------------------------------------------------------- 5. red flags in flood projects
def red_flags(d):
    d = d.copy(); d["y"] = np.log1p(d.damaged_homes / d.population * 1000); d["has"] = (d.flood_projects > 0).astype(int); d["flag"] = d.share_near_budget.fillna(0) * d.has
    d["pm"] = d.poverty.isna().astype(int); d["pv"] = d.poverty.fillna(d.poverty.mean()); d["lpop"] = np.log(d.population); d["past"] = np.log1p(d.past_damage_per_1000); d["g"] = d.province + d.storm; d = d[d.groupby("g").g.transform("size") > 1]; out = []     # a province needs two towns to compare
    for name, z in (("Provinces with full lists", d[d.full_province == 1]), ("All listed towns", d)):
        m = smf.ols("y ~ has + flag + rain + gust + wind + pv + pm + lpop + past + C(g)", z).fit(cov_type="HC3")
        for v, lab in (("has", "Has a project"), ("flag", "Red flags, none to all")):
            lo, hi = m.conf_int().loc[v]; out.append((name, len(z), lab, *(np.exp([m.params[v], lo, hi]) - 1), m.pvalues[v], np.exp(2.8 * m.bse[v])))
    return pd.DataFrame(out, columns=["sample", "towns", "variable", "effect", "low", "high", "p", "detectable"])


# ---------------------------------------------------------------- charts
def style(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0, colors=INK); ax.spines["bottom"].set_color("#cccccc")


def charts(d, res, out):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK, "pdf.fonttype": 42})
    old = d[~d.storm.isin(NEW)]; b = pd.cut(old.wind, [0, 60, 90, 120, 150, 180, 210, 400]); m = old.groupby(b).share.mean() * 100
    fig, ax = plt.subplots(figsize=(6.3, 2.9)); lab = ["under 60", "60–90", "90–120", "120–150", "150–180", "180–210", "over 210"]; ax.bar(lab, m, width=.62, color=BLUE)
    for i, v in enumerate(m): ax.text(i, v + 1, f"{v:.1f}" if v < 10 else f"{v:.0f}", ha="center")
    ax.set_yticks([]); ax.set_xlabel("Highest wind in the town (km/h)"); ax.set_title("Average share of homes damaged (%)", loc="left", fontsize=10); style(ax); fig.tight_layout(); fig.savefig(out / "damage_by_wind.pdf"); fig.savefig(out / "damage_by_wind.png", dpi=180); plt.close(fig)
    u = res["unpaid"]; order = list(dict.fromkeys(d.storm)); y = np.arange(len(order))[::-1].astype(float); y[-2:] -= .6
    fig, ax = plt.subplots(figsize=(6.3, 4.1))
    for yy, s in zip(y, order):
        ax.plot([u.loc[s, "rain"] * 100, u.loc[s, "wind"] * 100], [yy, yy], color="#d5d5d5", lw=2, zorder=1)
        ax.scatter(u.loc[s, "rain"] * 100, yy, s=52, marker="s", color=ORANGE, zorder=3, edgecolor="white"); ax.scatter(u.loc[s, "wind"] * 100, yy, s=60, color=BLUE, zorder=3, edgecolor="white")
    yr = d.groupby("storm").year.first(); ax.set_yticks(y); ax.set_yticklabels([f"{s} {yr[s]}" for s in order]); ax.set_xlim(0, 104); ax.set_xlabel("Damage left without payout (%)"); ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
    ax.axhline((y[-3] + y[-2]) / 2, color="#cccccc", lw=.8, ls=(0, (4, 3))); ax.text(1, (y[-3] + y[-2]) / 2 - .12, "new storms", va="top", color="#666666", fontsize=8)
    ax.scatter([], [], s=60, color=BLUE, label="Wind contract"); ax.scatter([], [], s=52, marker="s", color=ORANGE, label="Rain contract"); ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-.02, 1), borderaxespad=0.2); style(ax); fig.tight_layout(); fig.savefig(out / "unpaid_by_storm.pdf"); fig.savefig(out / "unpaid_by_storm.png", dpi=180); plt.close(fig)
    z = d[d.storm == "Uwan"].sort_values("share"); o = res["uwan_track"]; fig, axs = plt.subplots(1, 2, figsize=(6.3, 4.2), sharey=True, layout="constrained")
    from matplotlib.colors import LinearSegmentedColormap
    cm = LinearSegmentedColormap.from_list("b", ["#dbe9fb", "#257de0", "#0b2f66"])
    for ax, c, t, vm in ((axs[0], z.share * 100, "Homes damaged (%)", 50), (axs[1], z.payout_wind * 100, "Contract payout (%)", 50)):
        k = ax.scatter(z.lon, z.lat, c=c, s=15, cmap=cm, vmin=0, vmax=vm, edgecolor="#9db4d0", linewidth=.3, zorder=3); ax.plot(o[:, 1], o[:, 0], color=ORANGE, lw=1.6, zorder=2); ax.set_xlim(118.6, 125.6); ax.set_ylim(11.6, 19); ax.set_aspect(1 / np.cos(np.radians(15.5))); ax.set_title(t, loc="left", fontsize=10); ax.set_xticks([120, 122, 124]); ax.set_xticklabels(["120°E", "122°E", "124°E"]); style(ax)
    axs[0].set_yticks([12, 14, 16, 18]); axs[0].set_yticklabels(["12°N", "14°N", "16°N", "18°N"]); axs[0].annotate("path of\nthe storm", (123.9, 14.62), (123.6, 16.6), fontsize=8, color="#b5470f", arrowprops=dict(arrowstyle="-", color="#b5470f", lw=.7)); cb = fig.colorbar(k, ax=axs, shrink=.6, pad=.02, extend="max"); cb.outline.set_visible(False)
    fig.savefig(out / "uwan_map.pdf"); fig.savefig(out / "uwan_map.png", dpi=180); plt.close(fig)


# ---------------------------------------------------------------- run
def main(a):
    out = HERE / "output"; out.mkdir(exist_ok=True); rng = np.random.default_rng(a.seed); L = []; say = lambda *x: (print(*x), L.append(" ".join(map(str, x)))); table = lambda t: say("\n" + t.to_markdown(floatfmt=".3f") + "\n")
    d = pd.read_csv(HERE / "data/town_storm.csv").rename(columns={"rain_2day_mm": "rain", "era5_gust_kmh": "gust"}); towns = pd.read_csv(HERE / "data/towns.csv"); tr = pd.read_csv(HERE / "data/tracks.csv", parse_dates=["time"], keep_default_na=True)
    ok = tr.pressure_hpa.notna() & (tr.wind_kt >= 25); k = np.polyfit(np.log(tr.wind_kt[ok]), np.log((1010 - tr.pressure_hpa[ok]).clip(lower=2)), 1); miss = tr.pressure_hpa.isna(); tr.loc[miss, "pressure_hpa"] = 1010 - np.exp(np.polyval(k, np.log(tr.wind_kt[miss].clip(lower=15))))
    d["homes"] = d.population / PERSONS_PER_HOME; d["share"] = (d.damaged_homes / d.homes).clip(upper=1); trk = {s: dense(tr[tr.storm == s]) for s in d.storm.unique()}
    def winds(size): return pd.concat([pd.Series(town_wind(trk[s], g.lat.values, g.lon.values, size), g.index) for s, g in d.groupby("storm", sort=False)])
    d["wind"] = winds(1.0); d["wind_real_size"] = np.nan
    for s in NEW: g = d[d.storm == s]; d.loc[g.index, "wind_real_size"] = town_wind(trk[s], g.lat.values, g.lon.values, observed_size=True)
    old, new = d[~d.storm.isin(NEW)], d[d.storm.isin(NEW)]; storms = list(dict.fromkeys(d.storm)); past = [s for s in storms if s not in NEW]; res = {"uwan_track": trk["Uwan"]}
    say("# Results\n"); say(f"{len(old)} town records and {old.damaged_homes.sum():,.0f} damaged homes in {len(past)} older storms; {len(new)} records and {new.damaged_homes.sum():,.0f} in {NEW}. Records with damage above the number of homes: {(d.damaged_homes > d.homes).sum()}")

    say("\n## Which trigger finds the worst-hit towns"); F = pd.DataFrame({i: {s: found(d[d.storm == s], i) for s in storms} for i in ("rain", "gust", "wind")}); table(F)
    say("All older storms ranked together:", {i: round(float(found(old, i)), 3) for i in F}); w = int((F.wind > F.rain).sum()); say(f"Wind better than rain in {w} of {len(F)} storms, sign test p = {binomtest(w, len(F)).pvalue:.4f}; mean over storms", F.mean().round(3).to_dict()); say("Uwan with its real size:", round(found(d[d.storm == "Uwan"], "wind_real_size"), 3))
    say("Highest ERA5 gust and highest track wind:", d.groupby("storm", sort=False)[["gust", "wind"]].max().round(0).to_dict("index"))

    say("\n## Damage model (each storm predicted from the other older storms; new storms from all ten)"); rows = {}
    for nm, cols in (("ERA5 gust", ["gust"]), ("track wind", ["wind"])):
        P = pd.concat([share_model(old[old.storm != s], cols)[0](old[old.storm == s]) for s in past] + [share_model(old, cols)[0](new)]); rows[nm] = {s: (P * d.homes)[d.storm == s].sum() / d.damaged_homes[d.storm == s].sum() for s in storms}
        base = np.concatenate([(old.share[old.storm == s] - old.share[old.storm != s].mean()) ** 2 for s in past]).mean(); rows[nm]["skill, older"] = 1 - ((P[old.index] - old.share) ** 2).mean() / base; rows[nm]["skill, new"] = 1 - ((P[new.index] - new.share) ** 2).mean() / ((new.share - old.share.mean()) ** 2).mean()
        rows[nm]["rank corr, older"] = spearmanr(P[old.index], old.share)[0]
    table(pd.DataFrame(rows)); say("Coefficients", share_model(old, ["wind"])[1].params.round(3).to_dict()); b = pd.cut(old.wind, [0, 60, 90, 120, 150, 180, 210, 400]); table(old.groupby(b).share.agg(["size", "mean", "median"]))

    say("## Contracts designed on the ten older storms"); C = {i: design(old, i) for i in GRID}; C2 = design_two(old); rows = {}
    for i in GRID:
        P = pd.concat([payout(old[old.storm == s], i, design(old[old.storm != s], i)) for s in past]); N = payout(new, i, C[i]); f = lambda s: unpaid(N[new.storm == s], new[new.storm == s])
        rows[i] = dict(start=C[i][0], end=C[i][1], top=C[i][2], older_left_out=unpaid(P, old), older_same_budget=unpaid(P * (old.share * old.homes).sum() / (P * old.homes).sum(), old), Tino=f("Tino"), Uwan=f("Uwan"), both=unpaid(N, new), paid_to_damage_older=(P * old.homes).sum() / (old.share * old.homes).sum(), paid_to_damage_new=(N * new.homes).sum() / (new.share * new.homes).sum())
    P = pd.concat([payout_two(old[old.storm == s], design_two(old[old.storm != s])) for s in past]); N = payout_two(new, C2); f = lambda s: unpaid(N[new.storm == s], new[new.storm == s])
    rows["wind and rain"] = dict(start=C2[0], end=C2[1], top=C2[5], older_left_out=unpaid(P, old), older_same_budget=unpaid(P * (old.share * old.homes).sum() / (P * old.homes).sum(), old), Tino=f("Tino"), Uwan=f("Uwan"), both=unpaid(N, new), paid_to_damage_older=(P * old.homes).sum() / (old.share * old.homes).sum(), paid_to_damage_new=(N * new.homes).sum() / (new.share * new.homes).sum()); table(pd.DataFrame(rows).T); say("Two-trigger terms (wind start, wind end, rain start, rain end, rain share, top):", [round(float(v), 3) for v in C2])
    N = payout(new, "wind", C["wind"]); loss = (new.share * new.homes).sum(); over = (N - new.share).clip(lower=0) * new.homes
    say(f"Wind contract on the new storms, % of the damage: paid {(N * new.homes).sum() / loss * 100:.1f}, of which matches damage {(1 - unpaid(N, new)) * 100:.1f} and exceeds the damage of the town {over.sum() / loss * 100:.1f}; {(N > 0).sum()} of {len(new)} towns paid, {(over > 0).sum()} of them more than their damage; paid in Uwan {(N * new.homes)[new.storm == 'Uwan'].sum() / (N * new.homes).sum() * 100:.0f}% of the money")
    for s in NEW: g = new[new.storm == s]; p = pd.Series(C["wind"][2] * ramp(g.wind_real_size, *C["wind"][:2]), g.index); say(f"{s}, wind contract with the real storm size: unpaid {unpaid(p, g):.3f}, paid/damage {(p * g.homes).sum() / (g.share * g.homes).sum():.2f}, highest wind {g.wind.max():.0f} / {g.wind_real_size.max():.0f} km/h")
    o = trk["Uwan"]; k = np.argmin(np.hypot(o[:, 0] - 15.9, o[:, 1] - 121.9)); vs = o[k, 2] - .55 * np.hypot(o[k, 4], o[k, 5]); say(f"Uwan near landfall: radius of strongest wind {o[k, 6]:.0f} km recorded, {46.4 * np.exp(-.0155 * vs + .0169 * o[k, 0]):.0f} km from the formula"); o = trk["Tino"]; k = np.argmin(np.abs(o[:, 1] - 123.8)); vs = o[k, 2] - .55 * np.hypot(o[k, 4], o[k, 5]); say(f"Tino over Cebu: {o[k, 6]:.0f} km recorded, {46.4 * np.exp(-.0155 * vs + .0169 * o[k, 0]):.0f} km from the formula")

    say("\n## Every storm left out in turn, all 12 storms"); A = {}
    for i in list(GRID) + ["wind and rain"]:
        q = [(payout_two(d[d.storm == s], design_two(d[d.storm != s])) if i == "wind and rain" else payout(d[d.storm == s], i, design(d[d.storm != s], i))) for s in storms]; q = pd.concat(q); d["p_" + i] = q; A[i] = {**{s: unpaid(q[d.storm == s], d[d.storm == s]) for s in storms}, "All": unpaid(q, d), "All, same budget": unpaid(q * (d.share * d.homes).sum() / (q * d.homes).sum(), d), "paid/damage": (q * d.homes).sum() / (d.share * d.homes).sum()}
    A = pd.DataFrame(A); table(A); bs = []
    for _ in range(1000):
        s = rng.choice(storms, len(storms)); g = lambda c: sum(((d.share - d[c]).clip(lower=0) * d.homes)[d.storm == x].sum() for x in s) / sum((d.share * d.homes)[d.storm == x].sum() for x in s); bs.append((g("p_rain") - g("p_wind"), g("p_wind") - g("p_wind and rain")))
    bs = np.array(bs); say("Rain minus wind, 95% range over storms:", np.percentile(bs[:, 0], [2.5, 97.5]).round(3), "| wind minus both triggers:", np.percentile(bs[:, 1], [2.5, 97.5]).round(3))
    fixed = {i: pd.concat([payout(d[d.storm == s], i, design(old[old.storm != s], i) if s in past else C[i]) for s in storms]) for i in ("rain", "wind")}; res["unpaid"] = pd.DataFrame({i: {s: unpaid(fixed[i][d.storm == s], d[d.storm == s]) for s in storms} for i in fixed}); d["payout_wind"] = fixed["wind"]; say("\nUnpaid share shown in the chart"); table(res["unpaid"])

    say("## Price of the wind contract, % of the insured amount"); H, yr, S, rate = event_set(tr, towns, a.copies, rng); c = C["wind"]; R, t = price(S, rate, towns, c, a.years, rng); w = (towns.population / towns.population.sum()).values; hy = pd.Series((c[2] * ramp(H, c[0], c[1])) @ w).groupby(yr).sum().reindex(range(1980, 2025), fill_value=0)
    say(f"{len(H)} storms 1980-2024, {rate:.2f} a year, {len(S)} simulated storms, {a.years:,} years"); say({k: round(float(v) * 100, 2) for k, v in R.items()}); say("Real storms 1980-2024: average", round(hy.mean() * 100, 2), "95% range", (np.percentile([rng.choice(hy.values, 45).mean() for _ in range(5000)], [2.5, 97.5]) * 100).round(2), "largest years", (hy.nlargest(4) * 100).round(1).to_dict())
    for v in (120, 160, 200): say(f"Times a year a town has wind of {v} km/h or more: real {(H >= v).mean() * rate:.4f}, simulated {(S >= v).mean() * rate:.4f}")
    towns["rate"] = t * 100; pr = towns.groupby("province").apply(lambda g: np.average(g.rate, weights=g.population)).sort_values(ascending=False); say("Average payout by province, highest:", pr.head(6).round(1).to_dict(), "lowest:", pr.tail(4).round(3).to_dict()); rc = lambda z: round(z[["rate", "poverty"]].corr(method="spearman").iloc[0, 1], 2); say(f"Rank correlation of risk and poverty, by town: all {rc(towns)}, north of 10 degrees N {rc(towns[towns.lat >= 10])}")
    say("\n### Sensitivity"); q = {"Base": {**R}}; few = max(a.copies // 4, 5)
    for nm, kw in (("Storm size 25% smaller", dict(size=.75)), ("Storm size 50% larger", dict(size=1.5)), ("Storms since 2000 only", dict(since=2000)), ("No change to past storms", dict(noise=0))):
        _, _, z, r = event_set(tr, towns, few if nm != "No change to past storms" else 1, rng, **kw); cc = c
        if "size" in kw: e = old.assign(wind=winds(kw["size"])[old.index]); cc = design(e, "wind"); n_ = new.assign(wind=winds(kw["size"])[new.index]); left = pd.concat([payout(e[e.storm == s], "wind", design(e[e.storm != s], "wind")) for s in past])
        q[nm] = price(z, r, towns, cc, a.years, rng)[0]
        if "size" in kw: say(f"{nm}: contract designed again, start {cc[0]:.0f}, end {cc[1]:.0f} km/h, top {cc[2]:.2f}; same terms as the main contract would cost {price(z, r, towns, c, a.years, np.random.default_rng(3))[0]['average'] * 100:.2f}% a year on average"); q[nm].update(unpaid_older=unpaid(left, e), unpaid_new=unpaid(payout(n_, "wind", cc), n_))
    table(pd.DataFrame(q).T * 100)

    say("## Red flags in flood projects and damage (Tino and Uwan)"); RF = red_flags(new); table(RF.set_index("sample"))
    charts(d, res, out); (out / "results.md").write_text("\n".join(L)); print("written to", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--years", type=int, default=100_000); p.add_argument("--copies", type=int, default=40); p.add_argument("--seed", type=int, default=7); main(p.parse_args())
