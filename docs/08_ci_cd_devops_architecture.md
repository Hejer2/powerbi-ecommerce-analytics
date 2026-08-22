# Enterprise CI/CD & DevOps Architecture Guide
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.0 (DevOps & GitHub Actions Implementation)  
**Workflow File:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)  

---

## 1. CI/CD Paradigm in Modern Business Intelligence & PBIP

Traditional Business Intelligence relied heavily on opaque binary files (`.pbix`), making automated Continuous Integration (CI), automated testing, and code reviews virtually impossible.

With the advent of the **Power BI Project (`.pbip`) format**, business intelligence artifacts (semantic models in `model.bim` and report canvases in `report.json`) are represented as clean, human-readable, version-controllable JSON/TMSL text files. This unlocks true **Analytics DevOps (DataOps/BIE-Ops)**:

```
[ Developer Branch ] --> git commit --> git push --> [ GitHub Pull Request ]
                                                             |
                                           +-----------------+-----------------+
                                           | GitHub Actions CI Pipeline        |
                                           | - Python Syntax & Compilation     |
                                           | - Raw/Processed CSV Validation    |
                                           | - ETL Logic Assertions            |
                                           | - TMSL Model & Star Schema Checks |
                                           | - DAX Reconciliation Math Tests   |
                                           | - Report AST Expression Linter    |
                                           | - Dashboard KPI Dimension QA      |
                                           +-----------------+-----------------+
                                                             |
                                                     [ PASS / MERGE ]
```

---

## 2. Automated Pipeline Execution Steps

Every push or pull request to the `main` branch triggers `.github/workflows/ci.yml` on an automated Ubuntu runner, executing 8 sequential verification steps:

| Step | Validation Target | Execution Command | Criteria for Pass |
| :--- | :--- | :--- | :--- |
| **1. Syntax Check** | Python Scripts | `python -m compileall -q scripts` | 0 syntax or compilation errors across all scripts. |
| **2. Data Integrity** | Raw & Processed CSVs | `python scripts/validate_data.py` | 0 missing primary keys, 0 schema mismatches, 0 orphan FKs. |
| **3. ETL Logic** | Transformation Math | `python scripts/validate_etl.py` | 100% row count, filter, and discount calculation parity. |
| **4. TMSL Schema** | `model.bim` Structure | `python scripts/validate_tmsl_model.py` | Compatibility Level 1567, 32 measures, 11 relationships. |
| **5. DAX Reconciliation**| Financial Formulas | `python scripts/validate_dax_logic.py` | Gross Revenue - Discount Amount = Net Revenue ($0.00 variance). |
| **6. Report AST** | `report.json` Objects | `python scripts/diagnose_visual_expressions.py`| 0 invalid formatting expression ASTs. |
| **7. Dashboard QA** | 5 Pages & KPIs | `python scripts/validate_dashboard_qa.py` | 70 visual containers, 6 search slicers, 2 drill-downs verified. |
| **8. Master Suite** | Full System Sanity | `python scripts/run_all_ci_checks.py` | 100% aggregate pass status across all suites. |

---

## 3. Real-World Cloud Runner Constraints (Honest Architectural Note)

> [!NOTE]
> **Why Power BI Desktop GUI Rendering is not run in GitHub Actions:**  
> Microsoft Power BI Desktop is a Windows GUI desktop application that requires user interactive session licensing and a display manager. It cannot run headless on headless Linux or standard headless cloud runners.  
> **Our DevOps Solution:**  
> 1. **Automated in CI:** 100% of the underlying semantic data model (`model.bim`), star schema, DAX logic, report structure (`report.json`), and datasets are validated headlessly in GitHub Actions.  
> 2. **Verified Locally:** Visual rendering, theme inheritance, and interactive UI verification are validated in Power BI Desktop locally via [`scripts/runtime_pbi_verifier.py`](../scripts/runtime_pbi_verifier.py).

---

## 4. How Contributors Can Run CI Checks Locally

Before committing changes, contributors can execute the entire automated CI test suite locally with a single command:

```bash
# Run the complete test suite locally
python scripts/run_all_ci_checks.py
```
If the suite returns `ALL CI/CD AUTOMATED CHECKS PASSED SUCCESSFULLY (100%)!`, the commit is safe to push.
