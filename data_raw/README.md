Rationale: Document available datasets and data collection plan for investigating self-balancing monetary models.
Summary: Inventory of macroeconomic, wealth distribution, and experimental datasets with quality assessment and access plans.

metadata:
  author_agent_id: autonomous_research_agent_v1
  timestamp_utc: 2025-11-09T11:00:00Z
  git_commit_hash: initial_commit
  input_datasets: [OECD_wealth_data, FRED_monetary_data, basic_income_pilots]
  random_seed: 42
  tags: [monetary, data, wealth, redistribution, cycle1]

# Data Collection Plan and Quality Report

## Available Datasets

### 1. Wealth and Income Inequality Data
**Source**: OECD Income Distribution Database
- **Coverage**: 38 OECD countries, 1974-2021
- **Key Metrics**: Gini coefficients, top income shares, wealth distribution
- **Quality**: High - official government statistics, standardized methodology
- **Access**: Public via OECD website
- **Relevance**: Essential for baseline inequality modeling

**Source**: World Income Inequality Database (WIID)
- **Coverage**: 200 countries, 1950-2021
- **Key Metrics**: Gini coefficients, income quintiles, poverty rates
- **Quality**: Medium - compiled from various sources, some gaps
- **Access**: Public via UNU-WIDER
- **Relevance**: Global comparison data

### 2. Monetary Data
**Source**: Federal Reserve Economic Data (FRED)
- **Coverage**: US data, 1959-2025
- **Key Metrics**: M1/M2 velocity, money supply, interest rates
- **Quality**: High - official central bank data
- **Access**: Public API access
- **Relevance**: Critical for monetary model calibration

**Source**: Bank for International Settlements (BIS)
- **Coverage**: 35 countries, 1970-2025
- **Key Metrics**: Credit aggregates, debt-to-GDP ratios
- **Quality**: High - international banking statistics
- **Access**: Public database
- **Relevance**: Credit market dynamics

### 3. Basic Income Pilot Data
**Source**: Finnish Basic Income Experiment (2017-2018)
- **Coverage**: 2,000 participants + 173,222 control group
- **Key Metrics**: Employment days, income, well-being scores
- **Quality**: High - randomized controlled trial
- **Access**: Public reports, limited microdata
- **Relevance**: Direct evidence of unconditional transfers

**Source**: German Basic Income Pilot (2020-2023)
- **Coverage**: 122 participants, 3-year duration
- **Key Metrics**: Employment, self-determination, well-being
- **Quality**: Medium - smaller sample, shorter duration
- **Access**: Public summary reports
- **Relevance**: Behavioral response data

**Source**: Irish Basic Income for Arts (2021-2025)
- **Coverage**: 2,000+ artists and creatives
- **Key Metrics**: Income changes, social welfare reductions
- **Quality**: High - government-backed pilot
- **Access**: Public cost-benefit analysis
- **Relevance**: Sector-specific basic income effects

### 4. Historical Demurrage Currency Data
**Source**: Wörgl Experiment (1932-1933)
- **Coverage**: 4,216 population town, 13.5 months
- **Key Metrics**: Employment, project spending, circulation velocity
- **Quality**: Medium - historical records, some estimates
- **Access**: Historical archives, research papers
- **Relevance**: Direct evidence of demurrage effects

**Source**: US Stamp Scrip Experiments (1930s)
- **Coverage**: Multiple cities, various durations
- **Key Metrics**: Local economic activity, employment
- **Quality**: Low - scattered historical records
- **Access**: Historical research, limited quantitative data
- **Relevance**: Supporting evidence for demurrage

### 5. Charitable Giving Data
**Source**: Giving USA Foundation
- **Coverage**: US charitable giving, 1955-2024
- **Key Metrics**: Total giving, donor demographics, causes
- **Quality**: High - comprehensive annual reports
- **Access**: Public summaries, detailed reports for purchase
- **Relevance**: Voluntary redistribution patterns

**Source**: International Survey of Giving
- **Coverage**: 24 countries, various years
- **Key Metrics**: Giving incidence, amounts, motivations
- **Quality**: Medium - survey data, self-reported
- **Access**: Academic access through research institutions
- **Relevance**: Cross-cultural giving behavior

## Data Quality Assessment

### Strengths
1. **Comprehensive Coverage**: Multiple data sources spanning decades and countries
2. **High-Quality Sources**: Official statistics from OECD, central banks, government agencies
3. **Experimental Evidence**: Multiple basic income pilots with control groups
4. **Historical Precedents**: Detailed records of demurrage currency experiments
5. **Behavioral Data**: Charitable giving patterns and motivations

### Limitations
1. **Temporal Gaps**: Some historical data missing, especially for demurrage experiments
2. **Geographic Bias**: Heavy focus on developed countries, limited Global South data
3. **Measurement Issues**: Different methodologies across countries and time periods
4. **Privacy Constraints**: Limited access to individual-level transaction data
5. **Short Time Horizons**: Most basic income pilots < 3 years duration

### Data Gaps Identified
1. **Real-time Redistribution Data**: No continuous monitoring of voluntary transfers
2. **Individual Sufficiency Thresholds**: Limited data on personal financial security levels
3. **Network Transaction Data**: Minimal data on peer-to-peer economic interactions
4. **Synthetic Currency Experiments**: Lack of controlled digital currency studies
5. **Long-term Behavioral Adaptation**: Insufficient data on sustained monetary system changes

## Proposed Data Collection Strategy

### Phase 1: Baseline Data Assembly
1. Download OECD wealth distribution data for 38 countries
2. Collect FRED monetary velocity and supply data
3. Compile basic income pilot results from published reports
4. Digitize historical demurrage experiment data

### Phase 2: Synthetic Dataset Development
1. Create agent-based simulation parameters from real data
2. Generate synthetic transaction networks matching observed patterns
3. Model individual sufficiency thresholds based on income distribution data
4. Design voluntary redistribution patterns from charitable giving data

### Phase 3: Validation and Calibration
1. Calibrate simulation outputs against historical data
2. Validate model predictions with basic income pilot results
3. Cross-check demurrage currency effects with Wörgl data
4. Compare inequality dynamics with OECD trends

## Ethical and Legal Considerations

### Privacy Protection
- All individual-level data will be anonymized
- Synthetic datasets will be created for sensitive information
- No personally identifiable information will be stored

### Data Access Compliance
- Public datasets will be used where possible
- Academic access will be obtained for restricted datasets
- All data sources will be properly attributed

### Reproducibility
- All data processing steps will be documented
- Raw data will be archived with version control
- Analysis code will be open-sourced
- Random seeds will be set for all simulations