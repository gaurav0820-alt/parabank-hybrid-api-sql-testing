# ParaBank – Hybrid UI + API + SQL Test Framework

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-4-43B02A?logo=selenium&logoColor=white)
![PyTest](https://img.shields.io/badge/PyTest-8-0A9EDC?logo=pytest&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-collection-FF6C37?logo=postman&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-test%20data%20%26%20results-4479A1?logo=mysql&logoColor=white)

Test framework for **[ParaBank](https://parabank.parasoft.com)**, a demo online banking application.
It tests the same banking features in three ways – through the **browser (Selenium)**, through the **REST API (requests / Postman)** and with **hybrid checks** that act in one layer and verify in the other – and keeps test data and run results in **MySQL**.

📑 **Project slides:** [docs/Project_Slides.pdf](docs/Project_Slides.pdf)

---

## Highlights

| | |
|---|---|
| **38 automated test cases** | 18 UI · 17 API · 3 hybrid |
| **Banking flows** | registration, login, open account, transfer funds, bill pay, loan request |
| **API testing** | status codes, JSON fields and types, business values, response time |
| **Hybrid checks** | transfer in the UI → balances checked through the API; UI and API balances compared for every account |
| **Data-driven** | transfer amounts from MySQL (or Excel when MySQL is off), loan cases from JSON |
| **MySQL** | test data table, run results, balance snapshots and SQL reports |
| **Postman** | 8-request collection with `pm.test` assertions and an environment |

## Architecture

```mermaid
flowchart TB
    subgraph Tests
      UI["tests/ui"]
      API["tests/api"]
      E2E["tests/e2e"]
    end
    UI --> PO["Page Objects<br/>pages/*.py"] --> SW["Selenium WebDriver"] --> APP["ParaBank web app"]
    API --> CL["ParaBankAPI client<br/>api/parabank_api.py"] --> REST["ParaBank REST API"]
    E2E --> PO
    E2E --> CL
    TD["test data<br/>MySQL · Excel · JSON"] -.-> Tests
    Tests -.-> RS["ResultsStore (PyMySQL)"] --> DB[("MySQL<br/>runs · results · balances")]
```

A session fixture registers **one new customer per run** through the UI (ParaBank has no sign-up API), reads the customer id through the API and deposits funds so later tests never run out of money.

## Test coverage

| | |
|---|---|
| ![Tests by layer](docs/charts/tests_by_layer.png) | ![Tests by banking feature](docs/charts/tests_by_area.png) |

| Layer | Tests |
|---|---|
| **UI** | register, password mismatch, 3 required-field errors, duplicate username, valid/invalid login, logout, open CHECKING/SAVINGS account, 3 data-driven transfers, bill pay, account-number mismatch, 2 loan decisions |
| **API** | login (200 and 400), customer details, default account, account schema, create CHECKING/SAVINGS, 3 response-time checks, 3 data-driven transfers with balance math, transaction record, bill pay, 2 loan decisions |
| **Hybrid** | UI transfer → API balances · every UI balance = API balance (saved to MySQL) · UI bill pay → API Debit transaction |

## REST endpoints covered

| Method | Endpoint | Used for |
|---|---|---|
| GET | `/login/{username}/{password}` | login, customer id |
| GET | `/customers/{id}` | customer details |
| GET | `/customers/{id}/accounts` | account list |
| GET | `/accounts/{id}` | balance, schema check |
| GET | `/accounts/{id}/transactions` | transaction checks |
| POST | `/createAccount` | open CHECKING / SAVINGS |
| POST | `/transfer` | move money |
| POST | `/billpay` | pay a payee (JSON body) |
| POST | `/requestLoan` | loan decision |
| POST | `/deposit` | top up test customer |

## MySQL: test data, results and reports

Tables (`db/schema.sql`): `test_data_transfers`, `test_runs`, `test_results`, `balance_snapshots`.
When `[database] enabled = true`, a PyTest hook saves every result, and the hybrid test saves UI and API balances.

Reports in [`db/reports.sql`](db/reports.sql):

* pass rate of every run
* pass / fail / average time per suite for the latest run (`GROUP BY`, subquery)
* failed tests with their error
* flaky tests – passed in some runs and failed in others (`HAVING`)
* ten slowest tests
* balance mismatches between UI and API (self-`JOIN`)

## How to run

```bash
git clone https://github.com/gaurav0820-alt/parabank-hybrid-api-sql-testing.git
cd parabank-hybrid-api-sql-testing
python -m venv venv
venv\Scripts\activate          # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt

pytest -m api                  # API tests (no browser)
pytest -m ui --headless        # browser tests
pytest -m e2e                  # hybrid checks
pytest -m smoke                # one quick pass over every layer
```

### Optional: store data and results in MySQL

```bash
mysql -u root -p < db/schema.sql
mysql -u root -p < db/seed_test_data.sql
```

Set `[database] enabled = true` (and your credentials) in `config/config.ini`, run the tests, then run the queries in `db/reports.sql`.

### Postman

Import `postman/ParaBank.postman_collection.json` and `postman/ParaBank.postman_environment.json`, register a user on the ParaBank website, put its username and password in the environment and run the collection in order.

### Reports and CI

* `reports/report.html` and Allure results (`allure serve reports/allure-results`); screenshots of UI failures in `reports/screenshots/`
* **Jenkins** – `Jenkinsfile` runs on every push with `SUITE` and `STORE_RESULTS` parameters
* **GitHub Actions** – *Actions* tab → *Tests* → *Run workflow* → choose a suite

## Project structure

```
parabank-hybrid-api-sql-testing/
├── api/parabank_api.py          # REST client
├── pages/                       # base_page, auth_pages, banking_pages
├── tests/
│   ├── ui/                      # Selenium tests
│   ├── api/                     # requests tests
│   └── e2e/                     # hybrid UI + API checks
├── db/                          # schema.sql, seed_test_data.sql, reports.sql, results_store.py
├── testdata/                    # transfer_data.xlsx, loan_data.json
├── postman/                     # collection + environment
├── utilities/                   # config, logger, data readers, Faker data, MySQL/Excel loader
├── config/config.ini
├── tools/generate_charts.py
├── docs/                        # Project_Slides.pdf + charts
├── conftest.py   pytest.ini   requirements.txt   Jenkinsfile
└── .github/workflows/tests.yml
```

> ParaBank is a shared public demo; its data is reset from time to time and it can be slow. Each run registers its own customer, so tests do not depend on existing data.

---

**Author:** Gaurav Bharate · [Portfolio](https://gauravbharate.netlify.app) · [GitHub](https://github.com/gaurav0820-alt)
