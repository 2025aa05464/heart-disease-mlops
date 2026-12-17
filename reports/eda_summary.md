# EDA summary

- Raw shape: (303, 14), cleaned shape: (303, 14)
- Missing (raw): {'ca': 4, 'thal': 2}
- Class balance: {0: 164, 1: 139} (45.9% positive)

## Descriptive stats (numeric)

|       |    age |   trestbps |   chol |   thalach |   oldpeak |
|:------|-------:|-----------:|-------:|----------:|----------:|
| count | 303    |     303    | 303    |    303    |    303    |
| mean  |  54.44 |     131.69 | 246.69 |    149.61 |      1.04 |
| std   |   9.04 |      17.6  |  51.78 |     22.88 |      1.16 |
| min   |  29    |      94    | 126    |     71    |      0    |
| 25%   |  48    |     120    | 211    |    133.5  |      0    |
| 50%   |  56    |     130    | 241    |    153    |      0.8  |
| 75%   |  61    |     140    | 275    |    166    |      1.6  |
| max   |  77    |     200    | 564    |    202    |      6.2  |

## Correlation with target

|          |      r |
|:---------|-------:|
| thalach  | -0.417 |
| fbs      |  0.025 |
| chol     |  0.085 |
| trestbps |  0.151 |
| restecg  |  0.169 |
| age      |  0.223 |
| sex      |  0.277 |
| slope    |  0.339 |
| cp       |  0.414 |
| oldpeak  |  0.425 |
| exang    |  0.432 |
| ca       |  0.46  |
| thal     |  0.522 |