import time
import random

class Order:
    """
    Represents a single buy or sell order in the market.
    
    Operates as a node in a doubly linked list to allow for O(1) removals.
    """
    def __init__(self, order_id, is_buy, size, price):
        self.order_id = order_id
        self.is_buy = is_buy
        self.size = size
        self.price = price
        self.timestamp = time.time()
        
        # Pointers for the Doubly Linked List structure
        self.prev_order = None
        self.next_order = None

class PriceLevel:
    """
    Represents a specific price point in the order book.
    
    Maintains a doubly linked list queue of orders to enforce Price-Time Priority (FIFO)
    while allowing O(1) order insertion and cancellation.
    """
    def __init__(self, price):
        self.price = price
        self.head = None  # First order in the queue
        self.tail = None  # Last order in the queue
        self.volume = 0   # Total volume of shares available at this price point

    def append_order(self, order):
        """Adds an order to the back of the queue in O(1) time."""
        if not self.head:
            self.head = order
            self.tail = order
        else:
            self.tail.next_order = order
            order.prev_order = self.tail
            self.tail = order
        self.volume += order.size

    def remove_order(self, order):
        """Removes a specific order from the queue in O(1) time using node pointers."""
        self.volume -= order.size
        
        if order.prev_order:
            order.prev_order.next_order = order.next_order
        else:
            self.head = order.next_order
        
        if order.next_order:
            order.next_order.prev_order = order.prev_order
        else:
            self.tail = order.prev_order

class OrderBook:
    """
    The Limit Order Book matching engine.
    
    Pairs Python dictionaries (Hash Maps) with Doubly Linked Lists to 
    process trades and manage state with minimal operational latency.
    """
    def __init__(self):
        # Maps order_id -> Order object for absolute O(1) cancellation lookups
        self.order_map = {}  
        
        # Maps price -> PriceLevel object to quickly locate price queues
        self.bids = {}  # Buyers
        self.asks = {}  # Sellers

    def process_order(self, incoming_order):
        """Routes the incoming order to the appropriate execution logic."""
        if incoming_order.is_buy:
            self._match_against_asks(incoming_order)
        else:
            self._match_against_bids(incoming_order)

    def _match_against_asks(self, buy_order):
        """
        Executes an incoming buy order against resting sell orders.
        
        Handles partial fills and sweeps through multiple price levels 
        if the incoming order size exceeds the available liquidity at the best ask.
        """
        while buy_order.size > 0 and self.asks:
            best_ask_price = min(self.asks.keys())
            
            # If the buyer is not willing to pay the lowest ask, stop matching
            if buy_order.price < best_ask_price:
                break
                
            best_ask_level = self.asks[best_ask_price]
            resting_sell = best_ask_level.head
            
            # Determine the execution volume (handles partial fills gracefully)
            trade_qty = min(buy_order.size, resting_sell.size)
            
            # Muted print for benchmarking speed purposes
            # print(f"EXECUTED: {trade_qty} shares at ${best_ask_price}")
            
            buy_order.size -= trade_qty
            resting_sell.size -= trade_qty
            
            # If the resting order is fully consumed, remove it from the market
            if resting_sell.size == 0:
                self.cancel_order(resting_sell.order_id)
                
        # If the incoming buy order still has volume, add it to the resting bids
        if buy_order.size > 0:
            self._add_to_book(buy_order)

    def _match_against_bids(self, sell_order):
        """
        Executes an incoming sell order against resting buy orders.
        """
        while sell_order.size > 0 and self.bids:
            best_bid_price = max(self.bids.keys())
            
            # If the seller is asking for more than the highest bid, stop matching
            if sell_order.price > best_bid_price:
                break
                
            best_bid_level = self.bids[best_bid_price]
            resting_buy = best_bid_level.head
            
            # Determine the execution volume
            trade_qty = min(sell_order.size, resting_buy.size)
            
            sell_order.size -= trade_qty
            resting_buy.size -= trade_qty
            
            # If the resting order is fully consumed, remove it from the market
            if resting_buy.size == 0:
                self.cancel_order(resting_buy.order_id)
                
        # If the incoming sell order still has volume, add it to the resting asks
        if sell_order.size > 0:
            self._add_to_book(sell_order)

    def _add_to_book(self, order):
        """Inserts an unexecuted order into the LOB and Hash Map."""
        target_dict = self.bids if order.is_buy else self.asks
        
        if order.price not in target_dict:
            target_dict[order.price] = PriceLevel(order.price)
            
        target_dict[order.price].append_order(order)
        self.order_map[order.order_id] = order

    def cancel_order(self, order_id):
        """
        Locates and removes an order from the engine in O(1) time.
        
        Returns True if successful, False if the order_id does not exist.
        """
        if order_id not in self.order_map:
            return False
            
        order = self.order_map[order_id]
        target_dict = self.bids if order.is_buy else self.asks
        price_level = target_dict[order.price]
        
        # Detach the node from the Doubly Linked List queue
        price_level.remove_order(order)
        
        # Clean up the dictionaries to prevent memory leaks
        del self.order_map[order_id]
        if price_level.volume == 0:
            del target_dict[order.price]
            
        return True

def run_benchmark():
    """
    Synthetically tests the latency and time complexity of the matching engine.
    """
    print("--- Starting Algorithmic Benchmark ---")
    book = OrderBook()
    num_orders = 100000
    
    # 1. Benchmarking Insertions and Executions
    start_time = time.time()
    for i in range(num_orders):
        is_buy = random.choice([True, False])
        # Narrow price range artificially forces collisions and spread-crossing
        price = random.randint(100, 105) if is_buy else random.randint(104, 110)
        size = random.randint(10, 100)
        
        order = Order(order_id=i, is_buy=is_buy, size=size, price=price)
        book.process_order(order)
        
    end_time = time.time()
    insertion_time = end_time - start_time
    
    print(f"Processed {num_orders} orders in {insertion_time:.4f} seconds.")
    print(f"Average time per order: {(insertion_time / num_orders) * 1000000:.2f} microseconds.")
    
    # 2. Benchmarking O(1) Cancellations
    remaining_order_ids = list(book.order_map.keys())
    cancellations_to_test = min(10000, len(remaining_order_ids))
    orders_to_cancel = random.sample(remaining_order_ids, cancellations_to_test)
    
    start_time = time.time()
    for order_id in orders_to_cancel:
        book.cancel_order(order_id)
    end_time = time.time()
    
    cancel_time = end_time - start_time
    if cancellations_to_test > 0:
        print(f"Cancelled {cancellations_to_test} orders in {cancel_time:.4f} seconds.")
        print(f"Average time per cancellation: {(cancel_time / cancellations_to_test) * 1000000:.2f} microseconds.")

if __name__ == '__main__':
    run_benchmark()
