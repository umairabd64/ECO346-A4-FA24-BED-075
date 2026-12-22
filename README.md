# ECO346 Assignment 4: Food insecurity across Pakistan's districts
**Umair Abdullah, FA24-BED-075** | Language: Python | Run: `python code/assignment4.py`

Food insecure = `fies_raw >= 4`; households with missing `fies_raw` (617) are left out of shares. Maps use an Albers equal-area conic projection.

## 1. District shares and the join
- Shares and household counts for all 126 districts: `district_results.csv`
- Map units receiving a value: **126 of 133** (the other 7 were not surveyed)
- Districts with fewer than 50 households: **7** (Awaran, Duki, Gwadar, Kohlu, Lasbela, Shaheed Sikandar Abad, Sherani)

## 2. Two classifications
![maps](figures/q2_quantile_vs_jenks.svg)

| Scheme | Min | Break 1 | Break 2 | Break 3 | Break 4 | Max |
|---|---|---|---|---|---|---|
| Quantile | 0.66 | 6.37 | 9.72 | 14.33 | 21.06 | 58.78 |
| Fisher-Jenks | 0.66 | 7.49 | 14.80 | 23.03 | 31.97 | 58.78 |

Quantiles put about 25 districts in every class, so the top class starts at 21.1% and looks widespread. Fisher-Jenks groups similar values together, leaving only 5 districts above 32.0%. For a reader asking where food insecurity is severe, I would publish Fisher-Jenks, with small samples marked, because its darkest colour really means unusually high.

## 3. Province against district
| Province | Food-insecure households |
|---|---|
| Khyber Pakhtunkhwa | 9.0% |
| Punjab (incl. Islamabad) | 12.7% |
| Sindh | 13.8% |
| Balochistan | 20.9% |

![province](figures/q3_province_vs_district.svg)

The province map hides large gaps inside each province. Punjab averages 12.7%, yet Layyah is 41.0% while Gujrat is 2.0%. Balochistan averages 20.9%, but Awaran (58.8%, only 46 households) and Sherani (1.9%, only 26) are nothing like that average. Layyah is the clearest case: a Punjab reader would never guess its severity.

## 4. Focus district: Jamshoro (code 306)
- Share: **28.1%**
- Households in file: **85** (82 with a FIES value)
- Class: **5 under quantile**, **4 under Fisher-Jenks** (1 = lowest)

Jamshoro can be coloured, since it has more than 50 households, but the estimate is imprecise. Its approximate 95% interval is 11.9% to 44.2%, clustering households by sampling unit. Readers should be told it is probably above many districts, but its exact class is uncertain: it already changes between the two schemes.

## 5. Critique and redesign
Three weaknesses of the quantile map:
1. **Classification:** the top class runs from 21.1% to 58.8%, so very different districts share a colour, while close values either side of a break differ.
2. **Sample size and uncertainty:** colours look equally certain although samples range from 26 to over 700 households.
3. **Area dominance:** large districts catch the eye, while small urban districts such as those in Karachi are barely visible.

![redesign](figures/q5_redesign.svg)

I fix the most serious weakness, hidden uncertainty. The ranked dot plot shows every district's estimate, household count and 95% interval. For 111 of 126 districts the interval spans more than one quantile class, which the map completely hides. It also shows exact gaps between districts and gives small urban districts the same space as large ones. What it gives up is geography: readers can no longer see that high values cluster in particular regions or which districts are neighbours. It also needs more reading time. The intervals are approximate, using sampling-unit clusters without survey strata.
