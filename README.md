# Online Retail Analysis (2010-2011): SQL + Python

A small end-to-end analysis of one year of transactions from a UK online gift shop: clean the data, load it into SQLite, answer six questions in SQL, and put the answers on one dashboard.

The question behind it: **where does the money in this shop actually come from, and what would a manager do differently because of it?**

![Dashboard](images/dashboard.png)

## Three findings

### 1. Sales are strongly seasonal, and the fourth quarter carries the year

| | Revenue | Orders |
|---|---|---|
| **November 2011** (best month) | £1,503,867 | 2,769 |
| **February 2011** (weakest month) | £522,546 | 1,100 |
| Average full month | £833,693 | 1,559 |

November sold 2.9x what February sold and 80% more than the average month. September to November together made £3.71M, **35% of the whole year's £10.64M** in three months out of twelve.

*Why it matters:* this shop lives or dies in Q4. Stock, staff and marketing for November have to be decided by August, and a bad November cannot be recovered in January. It also means a single month's sales number is meaningless without the same month last year next to it.

→ `sql/01_monthly_revenue.sql`

### 2. A small group of repeat customers pays for everything

Of the 4,338 customers with an ID, **337 customers (7.8%) ordered 11 or more times and produced 49.3% of the identified revenue** (£4.38M). One-time buyers were the biggest group by headcount (1,493 customers, 34.4%) but brought in only 6.9% of the revenue.

| Segment | Customers | % of customers | Revenue | % of revenue |
|---|---|---|---|---|
| 11+ orders | 337 | 7.8% | £4,383,966 | 49.3% |
| 5-10 orders | 777 | 17.9% | £1,948,503 | 21.9% |
| 2-4 orders | 1,731 | 39.9% | £1,940,750 | 21.8% |
| 1 order | 1,493 | 34.4% | £613,990 | 6.9% |

*Why it matters:* money spent keeping the top ~340 accounts buying is worth far more than money spent chasing new one-off buyers. Those accounts are few enough to be managed by name.

→ `sql/04_customer_segments.sql`

### 3. One big order can distort a month, so cancellations must be checked before reading a trend

The largest invoice in the dataset is 80,995 units of one product, £168,470, on 9 December 2011. **It was cancelled 12 minutes later** (invoice `C581484`, same morning). It is 1.6% of the year's gross sales, and it is the second-biggest "product" by revenue in the ranking.

Cancelled value over the year is £894k, **8.4% of gross sales**. In December 2011 cancellations reach 32% of that month's sales, almost entirely because of that one order.

The same concentration shows up at invoice level: the top 1% of invoices (200 of 19,960) hold **19.3%** of the revenue, and the top 10% hold **49.5%**.

*Why it matters:* report net revenue, not gross, and look at the cancellations before drawing any conclusion from a spike. This is also why the dashboard marks December 2011 as partial and flags the cancelled order.

→ `sql/05_cancellations.sql`, `sql/06_order_size_concentration.sql`

## The data

- **Source:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5BW33>
- **Download:** <https://archive.ics.uci.edu/dataset/352/online+retail> (free, no account; the script fetches it for you)
- **Licence:** CC BY 4.0
- **What it is:** every transaction from 1 Dec 2010 to 9 Dec 2011 for a UK-registered online gift shop. 541,909 rows, 8 columns: invoice number, product code, description, quantity, invoice date, unit price (GBP), customer ID, country.
- The dataset description says many of its customers are **wholesalers**, which is why single orders can be very large and quantities are in the tens of thousands.

## Cleaning decisions

The raw file has real-world mess. What the pipeline does, and why:

| Step | Rows | Reason |
|---|---|---|
| Raw rows | 541,909 | |
| Drop exact duplicates | -5,268 | Same line recorded twice |
| Split off cancellations (invoice starts with `C`) | 9,251 | Cancellations are not sales; they get their own table so they can be measured instead of hidden |
| Drop non-sale lines (quantity <= 0 or price <= 0) | -2,512 | Stock adjustments, damaged stock, zero-price samples |
| **Sales lines used for analysis** | **524,878** | Gross revenue £10,642,111 |

Two more choices:

- **Guest orders** (no customer ID) are 16.5% of revenue. They are kept in the revenue totals but left out of the customer analysis, because they cannot be grouped into a customer.
- **December 2011 is partial** (data stops on the 9th), so it is never compared as if it were a full month.
- **Product ranking** excludes postage, manual adjustments and bank charges, which are stock codes in the file but not products.

## Project layout

```
retail-project/
├── scripts/
│   ├── 01_load_data.py      # download, clean, write data/retail.db
│   ├── 02_run_queries.py    # run every file in sql/, print it, save results/*.csv
│   └── 03_dashboard.py      # read results/*.csv, draw images/dashboard.png
├── sql/
│   ├── 01_monthly_revenue.sql
│   ├── 02_top_products.sql
│   ├── 03_country_mix.sql
│   ├── 04_customer_segments.sql
│   ├── 05_cancellations.sql
│   └── 06_order_size_concentration.sql
├── results/                 # one CSV per query (the answers, already run)
├── images/dashboard.png
└── requirements.txt
```

## Run it

```bash
pip install -r requirements.txt

python scripts/01_load_data.py     # first run downloads ~23 MB, then loads SQLite
python scripts/02_run_queries.py   # prints each answer and saves results/*.csv
python scripts/03_dashboard.py     # writes images/dashboard.png
```

The database is a single file, `data/retail.db`, with two tables: `sales` and `cancellations`. You can open it with any SQL tool and run the queries in `sql/` yourself.

## What I would do next

- **RFM segmentation** (recency, frequency, monetary) on the top accounts, to decide who to call first before November.
- **Product-level return rate**: which products get cancelled most, not just how much value.
- **Country mix**: the UK is 84.6% of revenue; the Netherlands and Ireland are 2.7% each from a handful of accounts, which looks like wholesale, not retail demand.
- **A November forecast** built on the Sep-Nov ramp, to set a stock budget.

---

Mahmoud Mostafa — Business Information Systems graduate, working with Excel, Power BI, SQL and Python. [LinkedIn](https://www.linkedin.com/in/mahmoud-mostafa-data)
