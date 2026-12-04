# Phoenix HeatSafe Transit

Phoenix HeatSafe Transit is a CSE 593 applied project (MS Computer Science,
Arizona State University, Spring 2027) that asks where Valley Metro should
spend a limited heat-mitigation budget across its bus stops, and whether an
exact, fairness-constrained optimizer answers that better than the ranking
rules agencies use today.

The full proposal is in
[docs/proposal/CSE_593_Phoenix_HeatSafe_Transit_Project_Proposal.pdf](docs/proposal/CSE_593_Phoenix_HeatSafe_Transit_Project_Proposal.pdf).

## The problem

Phoenix riders wait outdoors in summer heat that regularly exceeds 110 F.
Regional heat maps show temperature, but not where heat, long scheduled waits,
missing shade, distant cooling resources and transportation-constrained
neighborhoods overlap at one stop. When money for shelters is available, the
City of Phoenix funds unsheltered stops in order of ridership alone. That rule
ignores intervention cost, treats every improvement as equally effective, and
gives no guarantee that any benefit reaches the neighborhoods with the fewest
alternatives.

## Research questions

1. Can a classifier trained on crowd-sourced OpenStreetMap shelter tags fill
   the untagged stops and flag outdated tags with agreement high enough to use,
   and how much does its remaining error change which stops get funded?
2. Under a fixed budget, how much more modeled exposure reduction does an exact
   optimizer deliver than ridership-first practice and five other baselines?
3. What is the price of fairness, measured as the exposure reduction given up
   as the required benefit share for high-vulnerability tracts increases?

## Approach

Three layers, each kept separate so every number can be traced.

1. **Learned shade inputs.** No complete or current shelter inventory exists.
   OpenStreetMap carries a shelter tag on about 5,800 Phoenix-area bus stops
   (3,830 yes, 1,926 no), keyed by Valley Metro stop code, against 8,021 stops
   in the GTFS snapshot. A ResNet-18 fine-tuned on 64-m NAIP aerial tiles of
   the tagged stops predicts shelter at the untagged stops and flags stops
   where a confident prediction contradicts an old tag. Canopy fraction within
   20 m comes from the NAIP near-infrared band with no labels. No hand labeling
   is involved.
2. **Two scores per stop.** An exposure score combines danger-hour heat,
   scheduled waiting, the learned shade gap and cooling-access gap, each
   percentile-ranked and weighted with documented, configurable weights. A
   separate equity-priority score multiplies exposure by tract vulnerability
   from Census ACS indicators, so a stop with no exposure never gains priority
   from demographics alone.
3. **Fairness-constrained budget optimization.** A mixed-integer program
   chooses shade, cooling-access or service-frequency improvements per stop to
   maximize modeled exposure reduction under a budget, with at most one
   intervention per stop, a minimum share of benefit for high-vulnerability
   tracts, and at least one funded stop per planning region. It is solved
   exactly with HiGHS through PuLP and compared against six baselines:
   ridership-first, exposure-first, equity-first, equal-weight, greedy
   benefit-per-dollar and random selection.

Results are published through a DuckDB warehouse and a Tableau Public
dashboard that shows the components, sources and dates behind every
recommendation.

## Data sources

| Source | Content | Role |
| --- | --- | --- |
| Valley Metro static GTFS | Stops, routes, trips, stop times, service exceptions | Stop network, scheduled waiting, arrival weights |
| NOAA ISD stations | Hourly temperature and dew point | Ground truth, bias correction |
| NOAA HRRR analysis | Hourly 2-m temperature and humidity on a 3-km grid | Stop-level hourly heat index |
| Census ACS 5-year | Tract estimates with margins of error | Vulnerability index, fairness groups |
| MAG Heat Relief Network | Cooling centers, respite sites, hydration stations | Cooling access, interventions |
| OpenStreetMap | Bus stop nodes with shelter and bench tags | Shelter training labels, stale-tag audit |
| USDA NAIP | 60-cm RGB and near-infrared aerial imagery | Shelter classifier input, canopy index |
| Landsat C2 L2, NLCD (stretch) | 30-m surface temperature, canopy, impervious cover | Microscale heat downscaling |

All sources are public and none contain personal data.

## Architecture

```text
Public data sources (GTFS, NOAA, ACS, cooling map, OpenStreetMap, NAIP)
        |
Python ingestion and validation (license, schema, units, join keys)
        |
DuckDB warehouse (raw, processed, analytics-ready)
        |                       |
Shade classifier (ResNet-18)    Equity priority (ACS tract index)
        |                       |
Exposure score (heat, wait, learned shade, cooling)
        |
Fairness-constrained budget optimization (MILP) and six baselines
        |
Tableau marts and public dashboard
```

See [docs/architecture.md](docs/architecture.md) for the data layers and
design principles.

## Evaluation

Every method receives the same budget, cost table and benefit estimates. The
harness reports exposure reduction, benefit per dollar, share of benefit
reaching high-vulnerability tracts, worst-group benefit, regional coverage and
solve time, plus Jaccard stability of the funded set under 200 Monte Carlo
draws that perturb weights, costs and sampled shade labels. The classifier is
scored on a spatially held-out block as agreement with the OpenStreetMap tags.
A clean-environment reproduction run is the final acceptance test.

## Repository layout

```text
config/         Data-source and project configuration
dashboard/      Tableau design notes and publishing checklist
data/           Local raw, processed, and Tableau-ready data (ignored by Git)
docs/           Charter, architecture, source documentation, and the proposal
docs/proposal/  Proposal PDF and the script that builds it
models/         Analytical SQL and model definitions
pipelines/      Ingestion and transformation entry points
src/            Reusable Python package
tests/          Automated data and code tests
```

Large datasets and Tableau workbooks are excluded from Git. Small,
publishable samples may be added later with clear provenance.

## Local setup

Python 3.11 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
```

To rebuild the proposal PDF (needs `reportlab` and the Times New Roman fonts
that ship with macOS):

```bash
python docs/proposal/build_proposal.py --no-ids docs/proposal/CSE_593_Phoenix_HeatSafe_Transit_Project_Proposal.pdf
```

## Timeline

Sixteen weeks in dependency order: source validation and transit tables
(weeks 1 to 3), NAIP tiles and the OpenStreetMap tag join (week 4), shade
inputs and the heat model (weeks 5 to 7), the DuckDB warehouse and scores
(weeks 8 to 9, with the progress demo in week 9), the optimizer, baselines
and experiments (weeks 10 to 13), the dashboard and quality assurance
(weeks 14 to 15), and the final report and release (week 16).

## Current status

Proposal complete and submitted for faculty approval. The Valley Metro GTFS
snapshot of October 24, 2026 has been validated. Source validation and the
first stop-level pipeline are the next milestone.

## Team

Sanjay Soralamavu Dev and Vibha Govin Satish, MS Computer Science, Arizona
State University.

## Data ethics

This project uses public, non-personal data. Tract characteristics are used to
prioritize resources, never to characterize people or neighborhoods as
dangerous. Every score exposes its component measures, assumptions, data dates
and uncertainty. The dashboard is a planning tool, not medical or emergency
guidance.
