# 7-Day Pop-Up Store Sales Strategy Simulator

## Description

A Python application for exploring inventory allocation and sales strategy in a seven-day fashion pop-up store. Users manage six products with different prices and demand patterns, decide how much stock to bring from the warehouse, and choose which products receive the most prominent display positions each day.

The simulator connects those decisions to measurable outcomes: daily demand, units sold, revenue, stockouts, and unsold inventory. Weather, temperature, and weekday conditions follow the same fixed schedule in every challenge, so users can compare strategies under consistent conditions.

Developed as a Computer Programming term project, the application combines an object-oriented simulation model with a Gradio interface. Product data, inventory operations, demand calculations, and screen interactions are handled by separate classes.

## Objectives

**Simulation objective:** Maximize total sales revenue over seven days by allocating up to **1,000 units** across six products and adjusting the top three display positions each day. Stock is allocated once before opening, with no restocking during the event.

- **Explore inventory trade-offs:** Compare unmet demand caused by stockouts with the inventory left unsold at the end of the event.
- **Evaluate daily merchandising decisions:** Observe how display priority interacts with product-specific weather and temperature factors and weekday demand.
- **Practice object-oriented application design:** Separate product information, stock management, simulation rules, and the user interface into `Product`, `Inventory`, `Simulation`, and `ApplicationGUI`.

## Demo & User Interface

The screenshots below show a complete example session in the desktop interface. They are captured at a 1920-pixel browser width; select an image to view the original resolution. To try the application, follow [Run Locally](#run-locally).

### Challenge Dashboard

The home screen provides `New Challenge`, access to completed challenge records, and `Continue` when a challenge is in progress. Starting another challenge asks for confirmation before discarding unfinished progress. Completed records remain available within the same session.

![Challenge dashboard before starting a simulation](docs/screenshots/01-home.jpg)

### Initial Stock Allocation

Product cards show photos, prices, and available warehouse stock. Users enter quantities in `Allocation` or use `+50` and `+100`; the `Allocated` and `Remaining` indicators summarize capacity usage before `Start`.

Quantities must be nonnegative integers within each product's warehouse stock and the store's combined 1,000-unit capacity. Allocating exactly 1,000 units is optional. This initial allocation supplies the entire seven-day event.

![Desktop allocation screen with six product cards and capacity indicators](docs/screenshots/02-allocation.jpg)

### Daily Operations

The operating screen brings together the day's conditions, current stock, and three display selections. Users choose distinct products for `Rank 1 Product`, `Rank 2 Product`, and `Rank 3 Product`, then select `Run Day`. Sold-out products are removed from the choices; when fewer than three products remain in stock, only the required positions need to be filled. Products outside the top three still sell with a lower display factor.

![Desktop operating screen with daily conditions, stock, and display rankings](docs/screenshots/03-daily-operation.jpg)

Each run animates sales across nine hourly intervals, from 11:00-12:00 through 19:00-20:00, then advances to the next day. The results table reports demand, units sold, lost sales, revenue, and remaining stock. Display selections are cleared for the next day. `◀ Previous Day` and `Next Day ▶` browse completed results without rewinding the simulation.

<details>
<summary>Daily sales results</summary>

![First-day sales results alongside the next day's operating conditions](docs/screenshots/05-daily-results.jpg)

</details>

<details>
<summary>Temperature guide</summary>

`Hint` opens a clothing guide, and `Close` dismisses it. The guide provides clothing suggestions; demand uses the product-specific factors defined in the code.

![Temperature guide displayed over the desktop operating screen](docs/screenshots/04-temperature-hint.jpg)

</details>

### Results and Strategy Comparison

After seven days, `Final Results` displays total revenue and cumulative product results alongside the daily sales report.

| Field | Meaning |
|---|---|
| Total Sold | Cumulative units actually sold |
| Lost to Sold-Out | Cumulative units of demand that could not be fulfilled because stock was unavailable |
| Remaining (Before Return) | Units left after the final day's sales, before being returned to the warehouse |

![Desktop results screen showing total revenue and complete product tables](docs/screenshots/06-final-results.jpg)

Returning to `Home` adds the completed run to `Challenge History`. `Challenge Details` shows its revenue and product results, allowing comparison with other completed strategies in the same session.

<details>
<summary>Completed challenge history</summary>

![Challenge history with the completed run and its product results](docs/screenshots/07-challenge-history.jpg)

</details>

## Simulation Rules

Daily demand and sales are calculated for each product as follows:

```text
demand = round_half_up(base_daily_demand × weather_factor × temperature_factor × weekday_factor × display_factor)
units_sold = min(demand, remaining_pop_up_stock)
lost_sales = demand - units_sold
revenue = units_sold × unit_price
```

Factors are multiplied using `Decimal`, then rounded once to an integer with `ROUND_HALF_UP`. For example, 2.5 becomes 3. Weather and temperature factors differ by product. The weekday factor is `0.67` on weekdays and `1.00` on weekends.

| Display position | Rank 1 | Rank 2 | Rank 3 | Other products |
|---|---:|---:|---:|---:|
| Display factor | 1.00 | 0.80 | 0.60 | 0.40 |

The seven-day weather and temperature schedule is fixed. Every new challenge uses the same conditions, allowing you to compare different stock allocations and display strategies.

| Day | Weekday | Weather | Daily high temperature |
|---|---|---|---:|
| Day 1 | Fri | Cloudy | 16°C |
| Day 2 | Sat | Sunny | 21°C |
| Day 3 | Sun | Rainy | 15°C |
| Day 4 | Mon | Sunny | 8°C |
| Day 5 | Tue | Cloudy | 10°C |
| Day 6 | Wed | Rainy | 13°C |
| Day 7 | Thu | Sunny | 18°C |

At the end of the event, unsold stock is returned to the warehouse. The final results retain the quantities recorded immediately before that return.

## Code Structure

The application uses Python 3.12 and Gradio 6.33.0. Screens are built with `gr.Blocks`, and per-user session state is managed with `gr.State`.

### Class Relationships

![References between ApplicationGUI, Simulation, Product, and Inventory](docs/diagrams/class-relationships.png)

`Simulation` references six `Product` objects and one `Inventory` object. `ApplicationGUI` asks `Simulation` to run the operation and queries it for stock, capacity, daily conditions, and sales results. It reads product names, prices, and image paths directly from the getters of the `Product` objects returned by `getProducts()`.

### Detailed Class Diagrams

The `-` marker denotes internal attributes following Python's single-underscore convention; `+` marks public methods. Types describe the data and return values. Constructors and individual GUI input/button attributes are omitted.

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

![Simulation class with nine attributes and fourteen public methods](docs/diagrams/Simulation.png)

</details>

<details>
<summary>ApplicationGUI — Screens and per-session state</summary>

![ApplicationGUI class with eight key attributes and seventeen public methods](docs/diagrams/ApplicationGUI.png)

`_simulation` and `_current_screen` provide initial values. Per-user progress is managed through five `gr.State` components: `_simulation_state`, `_screen_state`, `_view_day_state`, `_history_state`, and `_progress_state`.

</details>

### Files and Responsibilities

| File | Responsibility |
|---|---|
| [main.py](main.py) | Creates product, inventory, and simulation objects, then launches the GUI |
| [data.py](data.py) | Defines products, initial warehouse stock, the seven-day schedule, and demand factors |
| [product.py](product.py) | `Product`: exposes product attributes and weather/temperature factors |
| [inventory.py](inventory.py) | `Inventory`: validates allocation and handles stock transfers, sales, and returns |
| [simulation.py](simulation.py) | `Simulation`: validates display rankings, calculates demand, runs each day, and aggregates results |
| [gui.py](gui.py) | `ApplicationGUI`: builds screens and handles input, the sales animation, and challenge history |
| [requirements.txt](requirements.txt) | Pins the Python dependency version |
| [docs/diagrams/](docs/diagrams/) | Class relationship overview and detailed class diagrams |
| [docs/screenshots/](docs/screenshots/) | Desktop screenshots of an example simulation session |

`main.py` passes the `Product` list and `Inventory` object to `Simulation`. The GUI uses `Simulation` methods to read state and advance the operation.

## Run Locally

The `develop` branch includes the product images and `.python-version` file needed for this setup, so the instructions below use that branch. The Python code and simulation logic on `main` are the same, but product images have not yet been added to `main`.

```sh
git clone --branch develop https://github.com/siiien/popup-inventory-simulator.git
cd popup-inventory-simulator
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Open the local URL printed in the terminal, normally `http://127.0.0.1:7860`. No API key or database configuration is required.

On Windows PowerShell, use these commands to create and activate the virtual environment instead:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If product images are missing, check the `images/` directory on the repository's `develop` branch. The required files are `P01.png` through `P06.png` and `temperature_guide.png`. Run the application from the project root because it uses relative image paths.

## Optional Deployment on Render

To host your own instance, select **New → Web Service** in Render and connect the GitHub repository.

| Setting | Value |
|---|---|
| Language / Runtime | Python 3 |
| Branch | develop |
| Root Directory | Leave blank |
| Build Command | `pip install -r requirements.txt` |
| Instance Type | Free |

Start Command:

```sh
GRADIO_SERVER_NAME=0.0.0.0 GRADIO_SERVER_PORT=$PORT python main.py
```

The `.python-version` file on `develop` selects Python `3.12`. Make sure the image assets are also committed to Git. Select **Deploy Web Service**, then open the public URL shown on the service page. With GitHub integration and automatic deployment enabled, pushes to the linked branch trigger a new deployment.

References: [Render Web Services](https://render.com/docs/web-services), [Free instance limits](https://render.com/docs/free), [Setting the Python version](https://render.com/docs/python-version).

## State and Limitations

- Progress and challenge history are held in server memory for the current session. They are not retained after a page refresh, tab closure, server restart, or redeployment. `Home` and `Continue` work within the same session.
- Challenge records are for comparison within the current session. The application does not provide accounts, a shared leaderboard, or database persistence.
- Product names and prices use the values defined in the code. Base demand, initial stock, and demand factors are fictional simulation settings, not a model of real sales.
- The objective is **total revenue**. Costs such as purchase prices and rent, and therefore profit, are not calculated.
- Weather and temperature follow the fixed schedule. There is no live weather API or real-time inventory integration.
- On narrow screens, scroll tables horizontally to view columns on the right.

## Example Used in the Screenshots

The desktop screenshots were captured on December 9, 2026, using the choices below for a complete seven-day session. Running the same inputs through the calculation code on `main` produced matching results. This example demonstrates the application; it is not a claim of the highest possible revenue.

<details>
<summary>Show the stock allocation, daily rankings, and results</summary>

| Product | P01 | P02 | P03 | P04 | P05 | P06 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial allocation | 200 | 250 | 150 | 150 | 50 | 200 | 1,000 |

| Day | Rank 1 | Rank 2 | Rank 3 | Daily revenue |
|---|---|---|---|---:|
| Day 1 | P01 | P04 | P05 | ₩13,618,000 |
| Day 2 | P02 | P03 | P06 | ₩17,898,000 |
| Day 3 | P06 | P04 | P01 | ₩18,174,000 |
| Day 4 | P05 | P01 | P04 | ₩12,262,000 |
| Day 5 | P05 | P01 | P04 | ₩11,470,000 |
| Day 6 | P04 | P01 | P05 | ₩8,048,000 |
| Day 7 | P02 | P04 | P01 | ₩8,242,000 |

The result was **₩89,712,000 in total revenue**, **976 units sold**, **206 units of lost sales**, and **24 units remaining before return to the warehouse**. The home screen's challenge history showed the same revenue and cumulative quantities.

</details>
