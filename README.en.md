# Churn prediction with a cost-based decision · NovaTech

[![CI](https://github.com/amaral-code/churn-prediction/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/churn-prediction/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/churn-prediction)](https://github.com/amaral-code/churn-prediction/releases)

[Português](README.md)

Which customer cancels in the next 3 months, and **is it worth calling them?** This project builds a churn model on imbalanced classes, decides with costs and benefits, and delivers a list for the retention team. The data is synthetic, from the [generator](https://github.com/amaral-code/novatech-data-generator) (01), and NovaTech is fictional. This is project 15 of the series.

## Explain it in 1 minute

1. **Problem:** about 5% of customers cancel per quarter. A model that says "nobody leaves" is 95% right and useless, and calling everyone is expensive.
2. **Decision:**
   - average precision to choose the model;
   - weighted logistic regression, with the probability corrected afterwards;
   - contact by expected value per customer;
   - the gain reported with an interval.

   Alternatives and their costs are in [docs/decisoes.md](docs/decisoes.md).
3. **Engineering:**
   - quarterly snapshots that use only what was known that day; erasing the future does not change any input, and a test checks it;
   - the protocol and its assumptions committed before any model;
   - a customer-level bootstrap.
4. **Proof:** on the test set, the list makes 489 contacts and finds 33 of the 56 cancellations. It gains R$ 212k, with a 95% CI of R$ 65k to R$ 370k.
5. **What went wrong:**
   - The value assumed a saved customer pays for 12 months. Under the generator's rules, they stay 43.7 months.
   - Measured on training data alone, the figure is 28 months, which is conservative.
   - With 12 months, the list "might be profitable" and calling everyone "lost R$ 261k". Both conclusions were wrong.

## Where it fits

```mermaid
flowchart LR
    G["01 generator<br/>customers, tickets,<br/>invoices, reviews"] --> F["quarterly snapshots<br/>past only"]
    F --> M["weighted logistic<br/>corrected probability"]
    M --> V["expected value<br/>p × 20% × 70% × 28 × MRR"]
    V --> L["retention list<br/>165 to contact"]
```

## What ran where

| Piece | Tool | Where | Why |
| --- | --- | --- | --- |
| Snapshots | pandas on the generator | local and CI | past-only inputs |
| Models | scikit-learn, imbalanced-learn | local and CI | 5 candidates for imbalance |
| Decision | expected value, customer bootstrap | local and CI | gain in reais with an interval |
| Saved-customer months | `experimentos/meses_salvos.py` | local, about 2 min | assumption vs generator truth |
| CI/CD | GitHub Actions | GitHub | selection redone on training, tests, release |

## Results

Test AUC is 0.685 (0.615 to 0.752): the signal is weak. Balancing did not help, and it inflated predicted churn to 34.5–42.2% against an actual 4.7%.

| Rule on the test set | Contacts | Churners found | Gain | 95% CI |
| --- | ---: | ---: | ---: | ---: |
| everyone | 1,196 | 56 | R$ 29,248 | -126,804 to 202,952 |
| project 12 rule | 435 | 27 | R$ 30,497 | -61,273 to 134,729 |
| single threshold | 699 | 45 | R$ 143,399 | 1,371 to 302,897 |
| **expected value** | 489 | 33 | **R$ 211,796** | **64,820 to 369,904** |

| Months of a saved customer | Months | Error vs truth | List gain | 95% CI |
| --- | ---: | ---: | ---: | ---: |
| assumption (before) | 12 | -73% | R$ 31k | -20k to 91k |
| top-20% risk who stayed (now) | 28.2 | -35% | R$ 213k | 65k to 373k |
| generator truth | 43.7 | — | R$ 411k | 178k to 668k |

The list breaks even if contact saves 9.6% of leavers; the assumption is 20%, and nobody has measured it.

## Failures and findings

| What happened | How it showed | What changed |
| --- | --- | --- |
| A saved customer was worth 12 months; the generator says 43.7 | experiment against the generator's rule; xfail test before the fix | 28 months measured on training data |
| The stored threshold (0.1143) did not reproduce from code (0.1052) | redoing the selection | `validar` recomputes the threshold and gains and checks `escolha.json` |
| Balancing inflated the probability | validation | probability corrected for the weights |

## Limits

- **Cost, effect and margin are assumptions.** The months of a saved customer are now measured, assuming a saved customer behaves like a high-risk customer who stayed.
- **The test period was not blind.** Project 12 had already looked at it.
- **There are only 56 cancellations in the test set,** so every interval is wide.
- **Measuring the 20% effect would take about 3,500 customers per arm.** The list has 165, so it takes randomized contact over many quarters.

## How to use

```bash
pip install -r requirements.txt
pytest -q                              # 11 tests
python -m churn validar
python -m churn relatorio
python experimentos/meses_salvos.py
```

Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT
