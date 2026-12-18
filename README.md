# 7-Day Pop-Up Store Sales Strategy Simulator

[Run locally](#run-locally) · [See the demo](#demo-and-user-interface) · [Replay the example](#example-used-in-the-screenshots) · [Run tests](#testing)

## Description

You have space for **1,000 units**, six fashion products and seven days to sell them. How much stock should you bring to the pop-up store? Which three products should get the best display positions each day?

This Python and Gradio application was developed as a Computer Programming term project. Each challenge follows the same Friday-to-Thursday weather and temperature schedule, so you can change one decision at a time and measure the effect on sales.

In the [example below](#example-used-in-the-screenshots), shifting 19 units of capacity from T-shirts to caps raised revenue by **₩1,292,000** with the same daily display rankings.

## Objectives

- **Maximize seven-day revenue.** Allocate stock once before opening. There is no restocking during the event.
- **Balance stockouts and unsold inventory.** Identify products that ran out while others still occupied space.
- **Evaluate daily merchandising decisions.** See how display priority interacts with weather, temperature and weekday demand.
- **Practice object-oriented design.** Separate product information, stock management, simulation rules and screen interactions into four core classes.

## Key Features

| Stage | What you can do |
|---|---|
| Before opening | Allocate stock by product, use quick-add buttons and check warehouse and store limits. |
| Each day | Choose display rankings, watch hourly sales and review earlier days without changing the simulation. |
| After Day 7 | Review sales by product, compare revenue with your personal best and try a suggested allocation change. |
| Across challenges | Inspect a single day or a full week, compare two runs, export CSV files and manage saved records. |

## Demo and User Interface

The screenshots follow two challenges in the desktop interface. Open any image at full resolution to inspect the numbers.

### Challenge Dashboard

Select **New Challenge** to begin. During allocation or daily operations, you can return **Home** and use **Continue Challenge** in the same session. Starting a new challenge asks for confirmation if you have unfinished progress.

**Completed challenges are saved in this browser.** Reloading resets an unfinished challenge. Clearing site data removes saved records, so download the CSV files you want to keep.

![Home dashboard before the first challenge](docs/screenshots/01-home.png)

### Initial Stock Allocation

Enter a whole number for each product or use `+50` and `+100`. A blank field counts as zero. Each quantity must fit the available warehouse stock. The capacity bar shows how many of the 1,000 spaces you have used. You can leave space unused.

Select **Start** to use this allocation for all seven days.

![Six product cards with the example allocation and a full 1,000-unit capacity bar](docs/screenshots/02-allocation.png)

### Daily Operations

Check the day's conditions, revenue so far and opening stock. Choose a different in-stock product for each available display rank, then select **Run Day**. Rank 1 gets the most exposure. Unranked products can still sell.

Sold-out products disappear from the choices. If fewer than three products remain, fill only the enabled ranks. If all stock is gone, leave every rank empty and continue through Day 7.

![Day 1 with the hoodie, hood jacket and fur jacket in the top three positions](docs/screenshots/03-daily-operation.png)

Sales play out across nine hourly intervals from 11:00 to 20:00. The results show demand, units sold, lost sales, revenue and remaining stock. Use **Previous Day** and **Next Day** to browse completed days. The next day's rankings start empty.

<details>
<summary>Day 1 results and Day 2 opening stock</summary>

![Day 1 revenue of ₩13,618,000 and 863 units left for Saturday](docs/screenshots/05-daily-results.png)

</details>

<details>
<summary>Temperature guide</summary>

Select **Hint** to open the clothing guide and **Close** to return to the rankings. Product-specific factors in [app/data.py](app/data.py) determine demand.

![Dress by Temperature guide over the daily operation screen](docs/screenshots/04-temperature-hint.png)

</details>

### Final Results

After Day 7, **Final Results** shows total units sold, revenue and the number of units returned to the warehouse. The report compares revenue with the previous best when one exists. It also suggests a change to try in the next challenge.

| Field | Meaning |
|---|---|
| Total Sold | Cumulative units actually sold |
| Lost to Sold-Out | Cumulative units of demand that could not be fulfilled because stock was unavailable |
| Remaining (Before Return) | Units left after the final day's sales, before being returned to the warehouse |

![Challenge 1 results with ₩89,712,000 in revenue, a daily chart and a recommendation to add 19 caps](docs/screenshots/06-final-results.png)

### Challenge History

Return **Home** and select a run under **Challenge Details**. Switch **View Results** from **All 7 Days** to a specific day to see its conditions, daily and cumulative revenue, display rankings and product results.

<details>
<summary>Full week and product totals</summary>

![Challenge 1 weekly summary, strategy metrics and product totals](docs/screenshots/07-challenge-history.png)

</details>

<details>
<summary>Day 3 on a rainy Sunday</summary>

P06 had demand for 168 umbrellas and only 137 in stock. The store missed 31 sales worth ₩1,798,000 at the listed price.

![Day 3 history showing ₩18,174,000 in daily revenue and a stockout for P06](docs/screenshots/08-daily-history.png)

</details>

**Delete Selected** removes the run in **Challenge Details**. **Delete All History** clears all completed runs. Both actions ask for confirmation and preserve the challenge in progress. Remaining records are renumbered from 1 in completion order, and the dashboard recalculates its totals.

### Challenge Comparison

After completing two runs, use **Compare with** to select a second challenge. Both runs use the same date range. The difference column subtracts the comparison run from the selected run. The chart uses a common scale, and the table pairs rows by product.

![Challenge 2 versus Challenge 1 showing 19 more sales and ₩1,292,000 more revenue](docs/screenshots/09-challenge-comparison.png)

Each CSV download includes all seven days, even when viewing a single day. Each file has 42 data rows (six products × seven days) and 17 columns covering conditions, prices, stock, rankings, demand, sales and revenue. In comparison mode, each challenge has its own download.

## Simulation Rules

Product names and prices are based on public catalog information. Base demand and warehouse quantities are fictional inputs for this simulation.

```text
demand = round_half_up(base_daily_demand × weather_factor × temperature_factor × weekday_factor × display_factor)
units_sold = min(demand, remaining_pop_up_stock)
lost_sales = demand - units_sold
revenue = units_sold × unit_price
```

The simulator multiplies all factors using `Decimal` and rounds the final demand once with `ROUND_HALF_UP` (2.5 becomes 3). Weather and temperature factors differ by product. The weekday factor is `0.67` on weekdays and `1.00` on weekends.

| Display position | Rank 1 | Rank 2 | Rank 3 | Other products |
|---|---:|---:|---:|---:|
| Display factor | 1.00 | 0.80 | 0.60 | 0.40 |

Every challenge uses the same seven-day schedule.

| Day | Weekday | Weather | Daily high temperature |
|---|---|---|---:|
| Day 1 | Fri | Cloudy | 16°C |
| Day 2 | Sat | Sunny | 21°C |
| Day 3 | Sun | Rainy | 15°C |
| Day 4 | Mon | Sunny | 8°C |
| Day 5 | Tue | Cloudy | 10°C |
| Day 6 | Wed | Rainy | 13°C |
| Day 7 | Thu | Sunny | 18°C |

For example, P01 in first place on Day 1 has demand of `98 × 0.83 × 1.00 × 0.67 × 1.00 = 54.4978`, rounded to **54 units**. At ₩62,000 each, those sales generate **₩3,348,000** if enough stock is available.

The hourly animation distributes the calculated daily demand across nine intervals. Its final step matches the day's recorded sales, revenue and stock.

## Performance Analysis

The strategy panel uses the selected day or the full week. Opening stock on Day 1 and for the full week equals the initial allocation. Each later day opens with the stock left at the previous close.

| Metric | Calculation | Challenge 1, all 7 days |
|---|---|---:|
| Demand Fulfilled | Units sold ÷ (units sold + lost sales) | 976 ÷ 1,182 = 82.6% |
| Sell-through | Units sold ÷ opening stock | 976 ÷ 1,000 = 97.6% |
| Est. Lost Revenue | Sum of each product's lost units × its price | ₩13,004,000 |
| Highest Revenue | Maximum revenue among saved challenges | ₩89,712,000 |
| Average Revenue | Sum of saved revenues ÷ number of saved challenges | ₩89,712,000 |

The last two rows show the dashboard after the first run. All runs tied for the highest revenue receive a trophy. A rate with a zero denominator appears as `—`.

### How the allocation recommendation works

The simulator assumes the same demand in the next challenge. It first uses any free capacity, then considers reducing the product with the most unsold units. For each product with unmet demand, the possible increase is capped by lost units, unused warehouse stock and the space available. The suggestion picks the single increase with the highest estimated additional revenue.

In Challenge 1, umbrellas (P06) had the largest total shortfall. But only 19 spaces could be freed by reducing the T-shirt allocation (P02). With those spaces, 19 caps (P03) at ₩68,000 each would earn more than 19 umbrellas at ₩58,000 each. The [second run](#example-used-in-the-screenshots) tests that suggestion.

## Code Structure

The application uses Python 3.12 and Gradio 6.33.0. `main.py` builds the model with `createSimulation()` and imports the GUI only when launching the app.

### Class Relationships

![ApplicationGUI calls Simulation and reporting helpers. Simulation manages six products and one inventory.](docs/diagrams/class-relationships.png)

`ApplicationGUI` asks `Simulation` for stock, capacity and sales results. It reads product names, prices and images from the objects returned by `getProducts()`. The functions in `app/reporting.py` read simulation results without changing stock. A recommended change is represented by the frozen `AllocationChange` dataclass.

### Detailed Class Diagrams

The diagrams use `−` for internal members and `+` for public methods. They omit constructors and individual GUI widgets.

<details>
<summary>Product — Product information and demand factors</summary>

![Product class with eight attributes and seven public methods](docs/diagrams/Product.png)

</details>

<details>
<summary>Inventory — Warehouse and pop-up stock management</summary>

![Inventory class with four attributes and eight public methods](docs/diagrams/Inventory.png)

</details>

<details>
<summary>Simulation — Demand calculation and seven-day operation</summary>

![Simulation attributes, shared demand calculation, daily operations and queries](docs/diagrams/Simulation.png)

`generateDemand()` and `simulateDay()` share `_calculateDemand()`. The number of completed daily records determines the next day.

</details>

<details>
<summary>ApplicationGUI — Screens, session state and saved history</summary>

![ApplicationGUI screen builders, event handlers and browser history controls](docs/diagrams/ApplicationGUI.png)

Four `gr.State` components track the simulation, current screen, day being reviewed and progress. A separate `gr.BrowserState` holds completed challenges.

</details>

### Project Structure

Run the app from `main.py` at the repository root. The `app/` package contains the simulation and Gradio interface. The interface loads its stylesheet and images from `assets/`. Automated tests live in `tests/` and the diagrams and screenshots are in `docs/`.

| File | Responsibility |
|---|---|
| [main.py](main.py) | Creates product, inventory, and simulation objects, then launches the GUI |
| [app/data.py](app/data.py) | Defines products, initial warehouse stock, the seven-day schedule, and demand factors |
| [app/product.py](app/product.py) | `Product` — exposes product attributes and weather/temperature factors |
| [app/inventory.py](app/inventory.py) | `Inventory` — validates allocation and handles stock transfers, sales, and returns |
| [app/simulation.py](app/simulation.py) | `Simulation` — validates display rankings, calculates demand, runs each day, and aggregates results |
| [app/reporting.py](app/reporting.py) | Builds hourly sales steps, allocation suggestions and CSV reports |
| [app/gui.py](app/gui.py) | Builds Gradio screens and handles navigation, comparisons and history |
| [assets/styles.css](assets/styles.css) | Styles the dashboard, product cards, charts and responsive layouts |
| [assets/images/](assets/images/) | Product photos and the temperature guide |
| [tests/test_simulation.py](tests/test_simulation.py) | Tests simulation rules and reports with Python's `unittest` |
| [requirements.txt](requirements.txt) | Pins the Gradio version |
| [docs/diagrams/](docs/diagrams/) | Class relationships and detailed class diagrams |
| [docs/screenshots/](docs/screenshots/) | Desktop screenshots from the two example runs |

## Run Locally

Use **Python 3.12** and the **develop** branch for the version shown here. Clone the repository, then run the commands from its root.

```sh
git clone --branch develop https://github.com/siiien/popup-inventory-simulator.git
cd popup-inventory-simulator
```

**macOS or Linux**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Install and start the app** with the environment active on either platform.

```sh
python -m pip install -r requirements.txt
python main.py
```

Open the local URL printed in the terminal, normally `http://127.0.0.1:7860`. No API key or database setup is required.

## Testing

Run the 14 tests from the repository root with Python 3.12. The suite uses the standard library and can run without Gradio.

```sh
python -m unittest -v
```

- **Allocation and rankings** cover capacity, invalid inputs, duplicate rankings and days with fewer than three products in stock.
- **Simulation** covers demand factors, rounding, stockouts, lost sales, weekly totals, returns and repeatable restarts.
- **Reporting** covers hourly totals, feasible allocation changes, CSV values and safe handling of formula-like text.

## Example Used in the Screenshots

Both challenges used the same display rankings. Challenge 2 moved 19 spaces from P02 to P03 before opening. The first five days produced identical revenue. On Days 6 and 7, the extra stock allowed the store to sell 8 and 11 more caps respectively.

| Result | Challenge 1 | Challenge 2 | Change |
|---|---:|---:|---:|
| Revenue | ₩89,712,000 | ₩91,004,000 | +₩1,292,000 |
| Units sold | 976 | 995 | +19 |
| Lost sales | 206 | 187 | −19 |
| Units returned | 24 | 5 | −19 |

<details>
<summary>Reproduce both runs with the initial allocations and daily display rankings</summary>

| Product | P01 | P02 | P03 | P04 | P05 | P06 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Challenge 1 | 200 | 250 | 150 | 150 | 50 | 200 | 1,000 |
| Challenge 2 | 200 | 231 | 169 | 150 | 50 | 200 | 1,000 |

| Day | Rank 1 | Rank 2 | Rank 3 | Challenge 1 revenue | Challenge 2 revenue |
|---|---|---|---|---:|---:|
| Day 1 | P01 | P04 | P05 | ₩13,618,000 | ₩13,618,000 |
| Day 2 | P02 | P03 | P06 | ₩17,898,000 | ₩17,898,000 |
| Day 3 | P06 | P04 | P01 | ₩18,174,000 | ₩18,174,000 |
| Day 4 | P05 | P01 | P04 | ₩12,262,000 | ₩12,262,000 |
| Day 5 | P05 | P01 | P04 | ₩11,470,000 | ₩11,470,000 |
| Day 6 | P04 | P01 | P05 | ₩8,048,000 | ₩8,592,000 |
| Day 7 | P02 | P04 | P01 | ₩8,242,000 | ₩8,990,000 |

</details>
