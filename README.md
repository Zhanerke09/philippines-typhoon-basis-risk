# When the Trigger Misses

Parametric insurance pays when a measured value, such as wind speed, passes a limit. It pays quickly, but it can miss real damage. This is called basis risk. This model measures how much typhoon damage to homes in the Philippines would be left without a payout, and what the contract would cost.

It covers 12 typhoons, ten from 2014 to 2020 and two from November 2025. The contracts are hypothetical, but the storms and the damage are real.

## Main result

A wind contract and a rain contract were designed on the ten older storms. On those storms wind is clearly better. On the two new storms, which were not used in the design, the wind contract leaves **91% of the damage without payout**, against 47% for rain.

![Damage left without payout by storm](output/unpaid_by_storm.png)

| Damage left without payout | Older storms | Tino 2025 | Uwan 2025 | Both new storms |
| --- | --- | --- | --- | --- |
| Wind contract | 47% | 98% | 83% | 91% |
| Rain contract | 68% | 58% | 33% | 47% |

**Tino brought severe floods.** Wind does not measure that. The highest wind in any town with damage was 152 km/h, only a little above the 130 km/h at which payout starts.

**Uwan was unusually wide.** Near landfall its strongest wind was 56 km from the centre, while the standard formula gives 26 km. The contract paid along the path of the storm, but the heaviest damage was further south.

![Uwan: damage and payout](output/uwan_map.png)

**Storm size is a promising trigger.** With the recorded size of Uwan, the share without payout falls from 83% to 43%. This was checked after the contract had failed, so it is an idea and not a tested design.

**Using both triggers does not solve it.** When each of the 12 storms is left out in turn, a contract with wind and rain leaves 50% without payout, against 51% for wind alone.

**The wind contract costs about 4.0% of the insured amount a year.**

| Price of the wind contract | % of the insured amount |
| --- | --- |
| Average payout a year | 3.0 |
| Payout in a 1-in-100 year | 20.4 |
| Payout in a 1-in-200 year | 23.5 |
| Premium | 4.0 |

For the real storms of 1980 to 2024, the contract would have paid 2.7% a year on average (95% range 1.5 to 4.3%).

**Flood control projects.** Towns with suspicious flood control contracts did not have clearly more damage. The test could only detect large differences, so this does not show that corruption has no effect.

Full tables are in [`output/results.md`](output/results.md). The full text is in [`report/typhoon_basis_risk_report.pdf`](report/typhoon_basis_risk_report.pdf).

## Why it matters for an insurer

- A contract that fits past storms well can still fail on the next ones. It should be tested on storms that were not used in the design.
- The total payout can hide the problem. On the new storms the wind contract pays 31% of the damage, but only 9 points of this meet real damage. The rest goes to towns that receive more than they lost.
- The risk of being hit and receiving nothing can alone make it rational to buy little cover (Clarke, 2016). The share of damage without payout measures this risk before the contract is sold.

## How it works

1. **Hazard.** Wind in each town is calculated from the storm track with the Holland (1980) wind profile. Rain is the highest two-day total.
2. **Vulnerability.** The share of damaged homes is linked to wind with a logistic curve.
3. **Contract.** Payout starts at one value and is complete at a higher one (wind: 130 and 290 km/h). Both values are chosen to leave as little damage as possible without payout.
4. **Test.** Each older storm is tested with a contract designed on the other nine. Tino and Uwan are tested with the contract designed on all ten.
5. **Simulation.** 294 storms from 1980 to 2024 are moved and made weaker or stronger to build 100,000 simulated years.
6. **Price.** Premium = average payout + cost of capital x (1-in-200-year payout - average payout).

## Validation

- **Wind against rain.** Wind finds the worst-hit towns better than rain in 11 of 12 storms (sign test, p = 0.006). This is about ranking the towns within a storm. The contracts are compared in the main result.
- **Simulated against real wind.** A town has wind of 120 km/h or more 0.198 times a year in the real storms and 0.202 times in the simulation. At 160 km/h it is 0.061 and 0.067, and at 200 km/h 0.015 and 0.018. The simulation slightly overstates the strongest winds. It is built from the same storms, so this is not an independent test.
- **Contract on unseen storms.** Every result for a storm comes from a contract that was designed without it.

## Run it

Needs Python 3.12 or later. All input files are included.

```
pip install -r requirements.txt
python typhoon_model.py
```

The full run takes about 5 minutes. All result tables and charts are written to `output/`. For a quick run, use `python typhoon_model.py --years 20000 --copies 10`.

## Files

| File | Content |
| --- | --- |
| `typhoon_model.py` | The whole model |
| `data/town_storm.csv` | Damaged homes, rain and gusts for each town and storm |
| `data/towns.csv` | Towns with coordinates, population and poverty |
| `data/tracks.csv` | Storm tracks near the Philippines, 1980 to 2025 |
| `requirements.txt` | Python packages with versions |
| `output/` | Result tables and charts |
| `report/` | Report in PDF and LaTeX |

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| Damaged homes, 2014 to 2020 | Ten typhoons, by town | [Netherlands Red Cross 510, Humanitarian Data Exchange](https://data.humdata.org/dataset/philippines-typhoon-impact-data-2014-2020) |
| Damaged homes, 2025 | Tino and Uwan, by town | NDRRMC Situational Reports No. 28 (Tino) and No. 21 (Uwan) |
| Storm tracks | Position, wind and pressure | IBTrACS version 4, wind estimates of the Joint Typhoon Warning Center; 1980 to 2024 through `huracanpy` |
| Rain and gusts | ERA5 | [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) (CC BY 4.0) |
| Population and poverty | Census 2020, poverty estimates 2021 | Philippine Statistics Authority |
| Flood control projects | 9,855 projects, July 2022 to May 2025 | Department of Public Works and Highways |
| Cost of capital | 4.75% | Solvency II review, applies from 30 January 2027 |

The tables in `data/` are already cleaned and matched. In the original damage file the heading of Cagayan province is missing for typhoon Ompong. This is corrected here.

## Limits

- Only towns that reported damage are included, so all results refer to these towns. For Tino, only 5 of the 53 towns in Cebu are listed, although Cebu was hit hardest.
- Tino and Uwan were unseen for the first design only. Any improved contract needs new storms as a test.
- With 12 storms the averages are uncertain. The advantage of wind over rain ranges from -11 to +32 percentage points.
- For single storms, predicted damage is between 0.4 and 4 times the real damage.
- The damage reports do not separate flood from wind, so the share caused by flood is not known.
- Storm surge, terrain and building quality are left out.
- ERA5 rain can be too low. For Tino, a station in Mambusao measured 214 mm from 2 to 7 November and ERA5 gives 136 mm for the same days. This is a total over several days, not the two-day value used in the contract.
- The number of homes is estimated from population. An earthquake hit Cebu on 30 September 2025, so some damage reported after Tino may be older.
- Storm strength before about 2000 is less certain. The price contains no expenses and no profit margin beyond the cost of capital.

## Licence

The code is under the MIT licence, see [`LICENSE`](LICENSE). The data keeps the terms of its sources.
