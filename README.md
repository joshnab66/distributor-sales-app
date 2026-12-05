\# Distributor Sales App



A small full-stack app for a distributorship. It stores one month of sales data in a database, calculates sales, returns and losses through a REST API, shows them on a web page with charts, and includes a notebook that tests whether returns can be predicted.



Companion project: \[SQL Sales Analysis and Power BI Dashboard](https://github.com/joshnab66/distributor-sales-analysis-sql-powerbi). The same May 2026 data is analysed in depth there.



All retailer and salesman names are anonymised (`R001` to `R261`, `SM\_01` to `SM\_03`). No personal or business-identifying information is included.



\---



\## What it does



\- \*\*Monthly summary:\*\* total sales, total returns and net revenue for any month

\- \*\*Loss insights:\*\* loss by route and by product, split into returns, scheme discounts and free goods, with loss as a percentage of gross sales

\- \*\*Web page:\*\* summary cards and four charts (loss by route, loss mix, loss percentage by route, top 10 products by loss)

\- \*\*Return prediction notebook:\*\* a classification model that tries to predict which sales lines contain returns

\- \*\*AI chat (optional):\*\* answers questions using the figures above. It needs a Gemini API key, and it isn't included in this repo



\---



\## Tech stack



| Part | Tools |

|---|---|

| Backend API | Python, FastAPI |

| Database | SQLite, SQLAlchemy |

| Data import | pandas, openpyxl |

| Web page | HTML, JavaScript, Chart.js |

| Machine learning | scikit-learn (logistic regression, random forest) |



\---



\## Project structure



```

├── main.py                       # API routes and the chat endpoint

├── database.py                   # Database connection

├── models.py                     # Table definitions

├── create\_tables.py              # Creates the database tables

├── import\_data.py                # Loads the Excel file into the database

├── index.html                    # Web page with charts

├── Untitled22.ipynb              # Return prediction notebook

├── sales\_clean\_anonymized.xlsx   # Cleaned, anonymised sales data (6,354 rows)

├── requirements.txt              # Libraries used

└── .gitignore                    # Keeps secrets and local files off GitHub

```



\---



\## How to run



1\. Clone the repo and open the folder:

&#x20;  ```

&#x20;  git clone https://github.com/joshnab66/distributor-sales-app.git

&#x20;  cd distributor-sales-app

&#x20;  ```

2\. Create and activate a virtual environment:

&#x20;  ```

&#x20;  python -m venv venv

&#x20;  venv\\Scripts\\activate

&#x20;  ```

3\. Install the libraries:

&#x20;  ```

&#x20;  pip install -r requirements.txt

&#x20;  ```

4\. Create the database and load the data:

&#x20;  ```

&#x20;  python create\_tables.py

&#x20;  python import\_data.py

&#x20;  ```

5\. Start the server:

&#x20;  ```

&#x20;  uvicorn main:app --reload

&#x20;  ```

6\. Open the web page at `http://127.0.0.1:8000/app`, or the API documentation at `http://127.0.0.1:8000/docs`.



\---



\## API endpoints



| Endpoint | What it returns |

|---|---|

| `GET /reports/monthly-summary?month=2026-05` | Total sales, total returns, net revenue |

| `GET /reports/loss-by-route?month=2026-05` | Loss by route, with its split and percentage of gross sales |

| `GET /reports/loss-by-product?month=2026-05` | Total loss by product, highest first |

| `POST /chat` | Answers a question using the figures above (needs a Gemini key) |



\---



\## Data check



The totals were checked against the source file for May 2026.



| Measure | Value |

|---|---|

| Total sales | ₹ 67,85,396.76 |

| Total returns | -₹ 52,078.30 |

| Net revenue | ₹ 67,33,318.46 |

| Total scheme discount | ₹ 1,52,856.11 |



Returns are stored as negative numbers in the source file. An early version subtracted them, which overstated net revenue by about ₹1.04 lakh. The fix was to add them, after checking the result against the source report.



\---



\## Return prediction notebook



The notebook asks: can we predict which sales lines contain a return?



\- \*\*Data:\*\* 6,354 sales lines, of which 109 (1.7%) are returns

\- \*\*Leakage removed:\*\* columns that only change for returns (quantities, gross, tax, net amount, status, bill number) were excluded, since they would reveal the answer

\- \*\*Model 1, logistic regression\*\* (seller, route, brand, channel, price): caught 11 of 27 returns in the test set, but flagged 405 normal bills

\- \*\*Model 2, random forest with route return history\*\* (learned only from training rows): caught 8 of 27 returns, flagged 92 normal bills, and raised precision from 2.6% to 8%



\*\*Conclusion:\*\* the model is useful as a screening signal, not a decision tool. Returns depend on factors not in the data, such as bill-level return history and reasons. The test set has only 27 returns, so these results are rough.



\---



\## Known limits



\- One month of data, so no trend analysis yet

\- No return reasons or damaged or expired stock records

\- The AI chat needs a Gemini API key, which is not stored in this repo. Add your own key in a `.env` file as `GEMINI\_API\_KEY=...`



\---



\## Author



\*\*Joshna Budha\*\*: Final-year B.Tech (CSE, AI/ML), aspiring data analyst and data scientist

GitHub: \[joshnab66](https://github.com/joshnab66)

