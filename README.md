# 7-Day Pop-Up Store Sales Strategy Simulator

Run a pop-up store for seven days by choosing the initial stock allocation and daily display rankings for six products. Allocate stock within the store's capacity, adjust your display strategy to the weather, temperature, and day of the week, and compare total revenue and lost sales due to stockouts.

**[Try the live simulator](https://popup-inventory-simulator.onrender.com)**

<a href="https://popup-inventory-simulator.onrender.com">
  <img src="docs/assets/demo-qr.svg" width="160" alt="QR code linking to the live pop-up store simulator">
</a>

Scan the QR code or open the link to use the simulator without installing anything. If the free Render instance is asleep, the first page load may take about a minute.

## Features

- **Initial stock allocation**: Check warehouse stock and choose how many units of each product to bring to the pop-up store, up to a combined total of 1,000 units.
- **Daily display strategy**: Choose the first, second, and third display positions from products in stock, taking the day's weather and temperature into account.
- **Sales animation and results**: Follow the hourly sales animation and review demand, units sold, lost sales, revenue, and remaining stock for each product.
- **Challenge comparison**: Compare completed challenges on the home screen and use `Continue` to resume a challenge in progress.
- **Temperature guide**: Open the clothing guide with the `Hint` button.

## How to Play

The controls and table headings use English. The screenshots below were captured while using the deployed application.

### 1. Start a New Challenge

Select `New Challenge` on the home screen. If a challenge is already in progress, a confirmation dialog asks whether to discard its progress. Completed challenge records remain available within the same session.

![Home screen before starting a challenge](docs/screenshots/01-home.jpg)

### 2. Allocate Initial Stock

Enter quantities in each product's `Allocation` field or use the `+50` and `+100` buttons. Quantities must be nonnegative integers, must not exceed the product's warehouse stock, and must fit within the pop-up store's total capacity. You do not have to allocate exactly 1,000 units.

Check the allocation total and available space under `Allocated` and `Remaining`, then select `Start`. Stock is allocated once at the beginning; there is no restocking during the seven-day operation.

<details>
<summary>View the initial stock allocation screen</summary>

![Product photos, warehouse stock, and allocation inputs for all six products](docs/screenshots/02-allocation.jpg)

</details>

### 3. Run Each Day

Review the day's conditions, choose `Rank 1 Product`, `Rank 2 Product`, and `Rank 3 Product`, and select `Run Day`.

- Each display position must contain a different product.
- Sold-out products are removed from the choices. If only one or two products remain in stock, fill only the required positions.
- Products outside the top three can still sell, using a lower display factor.
- Display selections are cleared after each day, so choose them again for the next day.

![Daily operation screen with weather, current stock, and display selections](docs/screenshots/03-daily-operation.jpg)

`Run Day` displays sales across nine hourly intervals, from 11:00-12:00 through 19:00-20:00. The application advances to the next day after the animation finishes. Use `◀ Previous Day` and `Next Day ▶` to review completed days; these buttons do not rewind or recalculate the simulation.

<details>
<summary>View daily sales results</summary>

![First-day sales results and the remaining stock for the second day](docs/screenshots/05-daily-results.jpg)

</details>

<details>
<summary>View the temperature guide</summary>

Select `Hint` to open the guide and `Close` to dismiss it. The image provides clothing suggestions; demand is calculated using the product-specific factors defined in the code.

![Clothing guide organized by temperature](docs/screenshots/04-temperature-hint.jpg)

</details>

### 4. Review Results and Compare Challenges

After seven days, `Final Results` shows total revenue and cumulative results for each product.

| Field | Meaning |
|---|---|
| Total Sold | Cumulative units actually sold |
| Lost to Sold-Out | Cumulative units of demand that could not be fulfilled because stock was unavailable |
| Remaining (Before Return) | Units left after the final day's sales, before being returned to the warehouse |

![Final results after completing all seven days](docs/screenshots/06-final-results.jpg)

Return to `Home` to see completed challenges in `Challenge History`. Select a challenge under `Challenge Details` to compare its total revenue and product results. If you return home during a challenge, use `Continue` to resume it.

<details>
<summary>View completed challenge history</summary>

![Home screen showing a completed challenge and its product results](docs/screenshots/07-challenge-history.jpg)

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
| [docs/screenshots/](docs/screenshots/) | Screenshots captured from the deployed application |

`main.py` passes the `Product` list and `Inventory` object to `Simulation`. The GUI uses `Simulation` methods to read state and advance the operation.

## Run Locally

The product images and `.python-version` file used for deployment are currently included on the `develop` branch, so the instructions below use that branch. The Python code and simulation logic on `main` are the same, but product images have not yet been added to `main`.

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

## Deploy on Render

In Render, select **New → Web Service** and connect the GitHub repository.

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

Redeploying the same Render service keeps its public URL, so the QR code above can continue to be used. A free instance sleeps after 15 minutes without incoming traffic and restarts on the next visit. Before presenting, open the live link and scan the QR code on a phone to confirm access.

References: [Render Web Services](https://render.com/docs/web-services), [Free instance limits](https://render.com/docs/free), [Setting the Python version](https://render.com/docs/python-version).

## State and Limitations

- Progress and challenge history are held in server memory for the current session. They are not retained after a page refresh, tab closure, server restart, or redeployment. `Home` and `Continue` work within the same session.
- Challenge records are for comparison within the current session. The application does not provide accounts, a shared leaderboard, or database persistence.
- Product names and prices use the values defined in the code. Base demand, initial stock, and demand factors are fictional simulation settings, not a model of real sales.
- The objective is **total revenue**. Costs such as purchase prices and rent, and therefore profit, are not calculated.
- Weather and temperature follow the fixed schedule. There is no live weather API or real-time inventory integration.
- On narrow screens, scroll tables horizontally to view columns on the right.

## Example Used in the Screenshots

The screenshots were captured on December 9, 2026, after completing all seven days with the choices below. Running the same inputs through the calculation code on `main` produced matching results. This example demonstrates the application; it is not a claim of the highest possible revenue.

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
