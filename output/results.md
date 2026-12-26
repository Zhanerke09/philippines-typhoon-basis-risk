# Results

2028 town records and 3,318,572 damaged homes in 10 older storms; 569 records and 571,618 in ['Tino', 'Uwan']. Records with damage above the number of homes: 29

## Which trigger finds the worst-hit towns

|         |   rain |   gust |   wind |
|:--------|-------:|-------:|-------:|
| Glenda  |  0.213 |  0.309 |  0.574 |
| Ruby    |  0.585 |  0.717 |  0.698 |
| Ompong  |  0.247 |  0.740 |  0.685 |
| Rosita  |  0.174 |  0.435 |  0.522 |
| Tisoy   |  0.515 |  0.426 |  0.559 |
| Ursula  |  0.167 |  0.194 |  0.333 |
| Ambo    |  0.333 |  0.222 |  0.667 |
| Quinta  |  0.400 |  0.314 |  0.486 |
| Rolly   |  0.150 |  0.225 |  0.775 |
| Ulysses |  0.329 |  0.329 |  0.481 |
| Tino    |  0.490 |  0.245 |  0.571 |
| Uwan    |  0.543 |  0.543 |  0.277 |

All older storms ranked together: {'rain': 0.329, 'gust': 0.448, 'wind': 0.576}
Wind better than rain in 11 of 12 storms, sign test p = 0.0063; mean over storms {'rain': 0.345, 'gust': 0.392, 'wind': 0.552}
Uwan with its real size: 0.415
Highest ERA5 gust and highest track wind: {'Glenda': {'gust': 140.0, 'wind': 206.0}, 'Ruby': {'gust': 148.0, 'wind': 191.0}, 'Ompong': {'gust': 187.0, 'wind': 237.0}, 'Rosita': {'gust': 155.0, 'wind': 178.0}, 'Tisoy': {'gust': 179.0, 'wind': 213.0}, 'Ursula': {'gust': 95.0, 'wind': 193.0}, 'Ambo': {'gust': 79.0, 'wind': 181.0}, 'Quinta': {'gust': 149.0, 'wind': 143.0}, 'Rolly': {'gust': 127.0, 'wind': 278.0}, 'Ulysses': {'gust': 148.0, 'wind': 167.0}, 'Tino': {'gust': 105.0, 'wind': 152.0}, 'Uwan': {'gust': 178.0, 'wind': 208.0}}

## Damage model (each storm predicted from the other older storms; new storms from all ten)

|                  |   ERA5 gust |   track wind |
|:-----------------|------------:|-------------:|
| Glenda           |       2.638 |        4.062 |
| Ruby             |       1.324 |        0.765 |
| Ompong           |       1.724 |        1.089 |
| Rosita           |       2.523 |        2.481 |
| Tisoy            |       1.014 |        0.885 |
| Ursula           |       0.117 |        0.421 |
| Ambo             |       0.618 |        0.927 |
| Quinta           |       3.318 |        1.772 |
| Rolly            |       1.023 |        1.735 |
| Ulysses          |       4.973 |        3.881 |
| Tino             |       0.951 |        0.662 |
| Uwan             |       3.178 |        1.501 |
| skill, older     |      -0.008 |        0.269 |
| skill, new       |       0.031 |        0.040 |
| rank corr, older |       0.225 |        0.542 |

Coefficients {'const': -5.281, 'wind': 1.304}

| wind       |    size |   mean |   median |
|:-----------|--------:|-------:|---------:|
| (0, 60]    | 120.000 |  0.008 |    0.001 |
| (60, 90]   | 277.000 |  0.026 |    0.004 |
| (90, 120]  | 421.000 |  0.065 |    0.010 |
| (120, 150] | 566.000 |  0.162 |    0.051 |
| (150, 180] | 409.000 |  0.304 |    0.185 |
| (180, 210] | 169.000 |  0.394 |    0.391 |
| (210, 400] |  61.000 |  0.586 |    0.547 |

## Contracts designed on the ten older storms

|               |   start |     end |   top |   older_left_out |   older_same_budget |   Tino |   Uwan |   both |   paid_to_damage_older |   paid_to_damage_new |
|:--------------|--------:|--------:|------:|-----------------:|--------------------:|-------:|-------:|-------:|-----------------------:|---------------------:|
| rain          |  40.000 | 220.000 | 0.194 |            0.684 |               0.689 |  0.585 |  0.333 |  0.468 |                  1.023 |                1.170 |
| gust          | 100.000 | 190.000 | 0.714 |            0.589 |               0.594 |  0.999 |  0.110 |  0.585 |                  1.022 |                1.357 |
| wind          | 130.000 | 290.000 | 0.996 |            0.472 |               0.525 |  0.976 |  0.827 |  0.906 |                  1.205 |                0.307 |
| wind and rain | 140.000 | 250.000 | 0.873 |            0.481 |               0.531 |  0.892 |  0.698 |  0.801 |                  1.192 |                0.423 |

Two-trigger terms (wind start, wind end, rain start, rain end, rain share, top): [140.0, 250.0, 80.0, 380.0, 0.1, 0.873]
Wind contract on the new storms, % of the damage: paid 30.7, of which matches damage 9.4 and exceeds the damage of the town 21.4; 122 of 569 towns paid, 92 of them more than their damage; paid in Uwan 94% of the money
Tino, wind contract with the real storm size: unpaid 0.976, paid/damage 0.03, highest wind 152 / 151 km/h
Uwan, wind contract with the real storm size: unpaid 0.429, paid/damage 1.53, highest wind 208 / 209 km/h
Uwan near landfall: radius of strongest wind 56 km recorded, 26 km from the formula
Tino over Cebu: 28 km recorded, 32 km from the formula

## Every storm left out in turn, all 12 storms

|                  |   rain |   gust |   wind |   wind and rain |
|:-----------------|-------:|-------:|-------:|----------------:|
| Glenda           |  0.526 |  0.499 |  0.130 |           0.141 |
| Ruby             |  0.610 |  0.564 |  0.706 |           0.665 |
| Ompong           |  0.522 |  0.304 |  0.425 |           0.231 |
| Rosita           |  0.447 |  0.272 |  0.203 |           0.479 |
| Tisoy            |  0.634 |  0.241 |  0.507 |           0.500 |
| Ursula           |  0.993 |  1.000 |  0.737 |           0.878 |
| Ambo             |  0.903 |  1.000 |  0.545 |           0.709 |
| Quinta           |  0.660 |  0.911 |  0.930 |           0.890 |
| Rolly            |  0.944 |  0.937 |  0.141 |           0.135 |
| Ulysses          |  0.184 |  0.713 |  0.472 |           0.343 |
| Tino             |  0.599 |  0.999 |  0.975 |           0.857 |
| Uwan             |  0.338 |  0.119 |  0.823 |           0.669 |
| All              |  0.646 |  0.603 |  0.515 |           0.496 |
| All, same budget |  0.654 |  0.606 |  0.556 |           0.556 |
| paid/damage      |  1.034 |  1.013 |  1.175 |           1.245 |

Rain minus wind, 95% range over storms: [-0.108  0.321] | wind minus both triggers: [-0.04   0.082]

Unpaid share shown in the chart

|         |   rain |   wind |
|:--------|-------:|-------:|
| Glenda  |  0.500 |  0.134 |
| Ruby    |  0.615 |  0.738 |
| Ompong  |  0.559 |  0.414 |
| Rosita  |  0.434 |  0.270 |
| Tisoy   |  0.699 |  0.546 |
| Ursula  |  0.993 |  0.783 |
| Ambo    |  0.871 |  0.568 |
| Quinta  |  0.567 |  0.937 |
| Rolly   |  0.944 |  0.124 |
| Ulysses |  0.187 |  0.570 |
| Tino    |  0.585 |  0.976 |
| Uwan    |  0.333 |  0.827 |

## Price of the wind contract, % of the insured amount
294 storms 1980-2024, 6.53 a year, 11760 simulated storms, 100,000 years
{'average': 2.98, 'one_in_100': 20.4, 'one_in_200': 23.46, 'premium': 3.95}
Real storms 1980-2024: average 2.7 95% range [1.48 4.25] largest years {1995: 23.6, 2006: 21.4, 1987: 8.9, 2014: 8.1}
Times a year a town has wind of 120 km/h or more: real 0.1978, simulated 0.2022
Times a year a town has wind of 160 km/h or more: real 0.0611, simulated 0.0669
Times a year a town has wind of 200 km/h or more: real 0.0148, simulated 0.0175
Average payout by province, highest: {'Batanes': 10.2, 'Catanduanes': 9.4, 'Cagayan': 8.9, 'Albay': 8.0, 'Isabela': 7.8, 'Camarines Sur': 7.7} lowest: {'South Cotabato': 0.005, 'Sarangani': 0.002, 'Basilan': 0.0, 'Sulu': 0.0}
Rank correlation of risk and poverty, by town: all -0.38, north of 10 degrees N -0.09

### Sensitivity
Storm size 25% smaller: contract designed again, start 120, end 250 km/h, top 0.76; same terms as the main contract would cost 2.20% a year on average
Storm size 50% larger: contract designed again, start 140, end 290 km/h, top 0.96; same terms as the main contract would cost 4.13% a year on average

|                          |   average |   one_in_100 |   one_in_200 |   premium |   unpaid_older |   unpaid_new |
|:-------------------------|----------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Base                     |     2.979 |       20.400 |       23.458 |     3.951 |        nan     |      nan     |
| Storm size 25% smaller   |     2.821 |       17.382 |       19.499 |     3.613 |         49.200 |       89.298 |
| Storm size 50% larger    |     3.002 |       20.417 |       23.531 |     3.977 |         45.083 |       88.703 |
| Storms since 2000 only   |     2.631 |       17.391 |       19.592 |     3.436 |        nan     |      nan     |
| No change to past storms |     2.702 |       21.331 |       23.520 |     3.691 |        nan     |      nan     |

## Red flags in flood projects and damage (Tino and Uwan)

| sample                    |   towns | variable               |   effect |    low |   high |     p |   detectable |
|:--------------------------|--------:|:-----------------------|---------:|-------:|-------:|------:|-------------:|
| Provinces with full lists |     190 | Has a project          |   -0.124 | -0.513 |  0.576 | 0.658 |        2.315 |
| Provinces with full lists |     190 | Red flags, none to all |    0.105 | -0.371 |  0.941 | 0.729 |        2.236 |
| All listed towns          |     559 | Has a project          |   -0.128 | -0.403 |  0.275 | 0.480 |        1.720 |
| All listed towns          |     559 | Red flags, none to all |    0.051 | -0.260 |  0.493 | 0.783 |        1.651 |
