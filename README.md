# 🔍 AML Detection System with Specialized Agents

A sophisticated Anti-Money Laundering detection system using 8 specialized agents powered by OpenAI GPT-4 and LangGraph.

## 🏗️ Architecture

The system implements a sequential agent workflow where each agent contributes specialized expertise:

```
Perception → Context → News → Reasoning → Risk → Action → Audit → Learning
```

### 🤖 Specialized Agents

| Agent | Purpose | Key Functions |
|-------|---------|---------------|
| **Perception** 📊 | Data extraction | Pattern recognition, threshold detection |
| **Context** 🌍 | Jurisdictional analysis | High-risk countries, tax havens |
| **News** 📰 | Current events | Sanctions screening, geopolitical risks |
| **Reasoning** 🧠 | Pattern analysis | Structuring, PEP detection, layering |
| **Risk** ⚖️ | Risk scoring | Weighted calculations, risk levels |
| **Action** 🎯 | Decision making | SAR filing, monitoring levels |
| **Audit** 📋 | Compliance | Documentation, audit trails |
| **Learning** 🎓 | Improvement | Pattern insights, feedback loops |

## 🚀 Quick Start

1. **Set OpenAI API Key:**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

2. **Install Dependencies:**
```bash
pip install -r requirements_agents.txt
```

3. **Run Analysis:**
```bash
python aml_agents_sync.py
```

4. **Use Jupyter Notebook:**
```bash
jupyter notebook AML_Detection_System.ipynb
```

## 📊 Risk Scoring

The system uses weighted risk scoring (0-100 scale):

- **Sanctions Hit**: +50 points (Critical)
- **PEP Status**: +30 points (High)
- **High-Risk Jurisdiction**: +25 points (High)
- **Structuring Pattern**: +20 points (Medium)
- **Tax Haven Route**: +15 points (Medium)
- **New Account + Large TX**: +15 points (Medium)
- **Complex Routing**: +10 points (Low)

### Risk Levels & Actions

- **HIGH (60-100)**: SAR filing required, enhanced monitoring
- **MEDIUM (30-59)**: Enhanced due diligence, increased monitoring
- **LOW (0-29)**: Standard monitoring

## 📁 Files

- `AML_Detection_System.ipynb` - Complete unified notebook with Mermaid flow
- `aml_agents_sync.py` - Main system implementation
- `sample_cases_agents.json` - Test cases with synthetic data
- `requirements_agents.txt` - Python dependencies

## 🔧 Configuration

Key parameters in `aml_agents_sync.py`:

```python
high_risk_countries = ["IR", "KP", "SY", "CU", "MM", "RU", "AF"]
tax_havens = ["KY", "VG", "BM", "PA", "MT", "AE", "LU", "CH"]
sanctioned_entities = ["sanctioned_russian_bank", "narcotics_cartel_xyz", "terror_group_abc"]
```

## 📈 Sample Output

```
============================================================
AML ANALYSIS REPORT - Case ID: AML-20250927-231035
============================================================
Final Risk Score: 90/100 (HIGH)
Processing Path: perception → context → news → reasoning → risk → action → audit → learning

Risk Factors Identified:
  • SANCTIONS_HIT
  • HIGH_RISK_JURISDICTION
  • TAX_HAVEN_ROUTE

Required Actions:
  • FILE_SAR
  • FREEZE_ACCOUNT
  • NOTIFY_AUTHORITIES

🚨 SAR FILING REQUIRED - Priority: URGENT

Compliance Status: COMPLIANT
```

## 🤝 Key Features

- **OpenAI GPT-4 Integration** for advanced pattern recognition
- **Sequential Agent Processing** with clear decision paths
- **Comprehensive Risk Scoring** with multiple factors
- **Automated SAR Filing** decisions
- **Complete Audit Trails** for compliance
- **Jupyter Notebook Compatible** with Mermaid flow diagrams

## 📄 License

MIT License
