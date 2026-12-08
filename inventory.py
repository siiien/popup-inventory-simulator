"""Inventory class

- Manages online warehouse and pop-up store stock by product ID
- Handles initial allocation, stock deduction on sales, and return of remaining stock after the event
- GUI stock queries go through Simulation
"""


class Inventory:
    def __init__(self, initial_stock, capacity=1000):
        self._initial_stock = dict(initial_stock)  # Initial warehouse stock per product, used on restart
        self._warehouse_stock = {}                 # Stock per product left in the online warehouse after allocation
        self._popup_stock = {}                     # Stock per product currently in the pop-up store
        self._capacity = capacity                  # Total pop-up store capacity (default 1,000 units)
        self.reset()

    def validateAllocation(self, allocation):
        """Validates the allocation quantity per product

        - All 6 registered product IDs present
        - Quantity is an integer of 0 or more
        - Not more than the warehouse stock of each product
        - Total not more than the capacity
        - Returns True if valid, raises ValueError otherwise
        """
        for product_id in allocation:
            if product_id not in self._initial_stock:
                raise ValueError(f"Unregistered product ID ({product_id})")

        for product_id in self._initial_stock:
            if product_id not in allocation:
                raise ValueError(f"{product_id}: allocation quantity missing")

            quantity = allocation[product_id]
            if isinstance(quantity, bool) or not isinstance(quantity, int):
                raise ValueError(f"{product_id}: allocation quantity must be an integer ({quantity})")
            if quantity < 0:
                raise ValueError(f"{product_id}: allocation quantity must be 0 or more ({quantity})")
            if quantity > self._warehouse_stock[product_id]:
                raise ValueError(
                    f"{product_id}: exceeds warehouse stock "
                    f"(allocated {quantity} / warehouse {self._warehouse_stock[product_id]})"
                )

        total = sum(allocation.values())
        if total > self._capacity:
            raise ValueError(f"Exceeds pop-up store capacity (allocated total {total} / capacity {self._capacity})")

        return True

    def allocateStock(self, allocation):
        """Moves the validated quantity per product from warehouse stock to pop-up store stock

        - Re-validates with validateAllocation before processing
        """
        self.validateAllocation(allocation)
        for product_id, quantity in allocation.items():
            self._warehouse_stock[product_id] -= quantity
            self._popup_stock[product_id] += quantity

    def getStock(self, product_id):
        """Returns the current pop-up store stock of the product

        - Unregistered product ID: raises ValueError
        """
        if product_id not in self._popup_stock:
            raise ValueError(f"Unregistered product ID ({product_id})")
        return self._popup_stock[product_id]

    def getWarehouseStock(self, product_id):
        """Returns the warehouse stock of the product

        - Unregistered product ID: raises ValueError
        """
        if product_id not in self._warehouse_stock:
            raise ValueError(f"Unregistered product ID ({product_id})")
        return self._warehouse_stock[product_id]

    def getCapacity(self):
        """Returns the total pop-up store capacity"""
        return self._capacity

    def sell(self, product_id, demand):
        """Returns the smaller of demand and remaining stock as units sold, and deducts it from pop-up store stock

        - Unregistered product ID: raises ValueError
        """
        if product_id not in self._popup_stock:
            raise ValueError(f"Unregistered product ID ({product_id})")
        sold = min(demand, self._popup_stock[product_id])
        self._popup_stock[product_id] -= sold
        return sold

    def returnStock(self):
        """Returns remaining pop-up store stock to the warehouse after the event and sets pop-up store stock to 0"""
        for product_id in self._popup_stock:
            self._warehouse_stock[product_id] += self._popup_stock[product_id]
            self._popup_stock[product_id] = 0

    def reset(self):
        """Restores warehouse stock to the initial state and resets pop-up store stock to 0"""
        self._warehouse_stock = dict(self._initial_stock)
        self._popup_stock = {product_id: 0 for product_id in self._initial_stock}
