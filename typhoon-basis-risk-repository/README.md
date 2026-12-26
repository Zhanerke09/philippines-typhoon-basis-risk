# When the Trigger Misses

Basis risk in parametric typhoon insurance in the Philippines.

Parametric insurance pays when a measured value, such as wind, passes a limit. It pays quickly, but it can miss real damage. This project measures how often that happens, using damage to homes in 12 typhoons. The contracts are hypothetical, but the storms and the damage are real.

The full text is in [`report/typhoon_basis_risk_report.pdf`](report/typhoon_basis_risk_report.pdf).

## Main result

Two contracts, one on wind and one on rain, were designed on ten typhoons from 2014 to 2020. They were then tested on two typhoons of November 2025 that were not used in the design.

| Damage left without payout | Older storms | Tino 2025 | Uwan 2025 |
| --- | --- | --- | --- |
| Rain contract | 68% | 58% | 33% |
| Wind contract | **47%** | **98%** | **83%** |

![Damage left without payout by storm](output/unpaid_by_storm.png)

- **Wind looked best on past storms and failed on the new ones.**
- **Tino brought severe floods.** Wind does not measure that.
- **Uwan was unusually wide.** Its strongest wind was 56 km from the centre near landfall. The standard formula gives 26 km. With the recorded size, the share without payout falls from 83% to 43%. This was checked after the contract had failed, so it is a promising idea and not a tested design.
- **Price.** The wind contract costs about 4.0% of the insured amount a year. The average payout is 3.0%, and the 1-in-100-year payout is 20%.
- **Flood projects.** Towns with suspicious flood control contracts did not have clearly more damage, but only large differences could be detected.

## How it works

1. **Hazard.** Wind in each town is calculated from the storm track with the Holland (1980) wind profile.
2. **Damage.** The share of damaged homes is linked to wind with a logistic curve.
3. **Contract.** Payout starts at one value and is complete at a higher one. Both values are chosen to leave as little damage as possible without payout.
4. **Price.** 294 storms from 1980 to 2024 are moved and made weaker or stronger to build 100,000 simulated years. Premium = average payout + 4.75% x (1-in-200-year payout - average payout).
5. **Test.** Each older storm is tested with a contract designed on the other nine. Tino and Uwan are tested with the contract designed on all ten.

## Run it

Needs Python 3.12 or later. All input files are included.

```
pip install -r requirements.txt
python typhoon_model.py
```

It takes about 5 minutes. All result tables and charts are written to `output/`. For a quick run, use `python typhoon_model.py --years 20000 --copies 10`.

## Files

| File | Content |
| --- | --- |
| `typhoon_model.py` | The whole model |
| `requirements.txt` | Python packages with versions |
| `data/town_storm.csv` | Damaged homes, rain and gusts for each town and storm |
| `data/towns.csv` | Towns with coordinates, population and poverty |
| `data/tracks.csv` | Storm tracks near the Philippines, 1980 to 2025 |
| `output/results.md` | All result tables |
| `report/` | Report in PDF and LaTeX |

## Sources

| Data | Source |
| --- | --- |
| Damaged homes 2014 to 2020 | [Netherlands Red Cross 510, Humanitarian Data Exchange](https://data.humdata.org/dataset/philippines-typhoon-impact-data-2014-2020) |
| Damaged homes 2025 | NDRRMC Situational Reports No. 28 (Tino) and No. 21 (Uwan) |
| Storm tracks | IBTrACS version 4, wind estimates of the Joint Typhoon Warning Center; 1980 to 2024 through `huracanpy` |
| Rain and gusts | ERA5 from [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) |
| Population and poverty | Philippine Statistics Authority, census 2020 and poverty estimates 2021 |
| Flood control projects | Department of Public Works and Highways, 9,855 projects, July 2022 to May 2025 |

The tables in `data/` are already cleaned and matched. In the original damage file the heading of Cagayan province is missing for typhoon Ompong, and this is corrected here.

## Limits

- Only towns that reported damage are included, so all results refer to these towns. For Tino, only 5 of the 53 towns in Cebu are listed.
- Tino and Uwan were unseen for the first design only. Any improved contract needs new storms as a test.
- For single storms, predicted damage is between 0.4 and 4 times the real damage.
- Storm surge, terrain and building quality are left out.
- With 12 storms the averages are uncertain. The advantage of wind over rain ranges from -11 to +32 percentage points.

## Licence

The code is under the MIT licence, see [`LICENSE`](LICENSE). The data keeps the terms of its sources.
