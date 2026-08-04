import time
import random

class Order:
    def __init__(self, order_id, is_buy, size, price):
        self.order_id = order_id
        self.is_buy = is_buy
        self.size = size
        self.price = price
        self.timestamp = time.time()
        
        self.prev_order = None
        self.next_order = None

class PriceLevel:
    def __init__(self, price):
        self.price = price
        self.head = None
        self.tail = None
        self.volume = 0

    def append_order(self, order):
        if not self.head:
            self.head = order
            self.tail = order
        else:
            self.tail.next_order = order
            order.prev_order = self.tail
            self.tail = order
        self.volume += order.size

    def remove_order(self, order):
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
    def __init__(self):
        self.order_map = {}  
        self.bids = {}
        self.asks = {}

    def process_order(self, incoming_order):
        if incoming_order.is_buy:
            self._match_against_asks(incoming_order)
        else:
            self._match_against_bids(incoming_order)

    def _match_against_asks(self, buy_order):
        while buy_order.size > 0 and self.asks:
            best_ask_price = min(self.asks.keys())
            
            if buy_order.price < best_ask_price:
                break
                
            best_ask_level = self.asks[best_ask_price]
            resting_sell = best_ask_level.head
            
            trade_qty = min(buy_order.size, resting_sell.size)
            # Muted print for benchmarking speed
            # print(f"EXECUTED: {trade_qty} shares at ${best_ask_price}")
            
            buy_order.size -= trade_qty
            resting_sell.size -= trade_qty
            
            if resting_sell.size == 0:
                self.cancel_order(resting_sell.order_id)
                
        if buy_order.size > 0:
            self._add_to_book(buy_order)

    def _match_against_bids(self, sell_order):
        while sell_order.size > 0 and self.bids:
            best_bid_price = max(self.bids.keys())
            
            if sell_order.price > best_bid_price:
                break
                
            best_bid_level = self.bids[best_bid_price]
            resting_buy = best_bid_level.head
            
            trade_qty = min(sell_order.size, resting_buy.size)
            
            sell_order.size -= trade_qty
            resting_buy.size -= trade_qty
            
            if resting_buy.size == 0:
                self.cancel_order(resting_buy.order_id)
                
        if sell_order.size > 0:
            self._add_to_book(sell_order)

    def _add_to_book(self, order):
        target_dict = self.bids if order.is_buy else self.asks
        
        if order.price not in target_dict:
            target_dict[order.price] = PriceLevel(order.price)
            
        target_dict[order.price].append_order(order)
        self.order_map[order.order_id] = order

    def cancel_order(self, order_id):
        if order_id not in self.order_map:
            return False
            
        order = self.order_map[order_id]
        target_dict = self.bids if order.is_buy else self.asks
        price_level = target_dict[order.price]
        
        price_level.remove_order(order)
        
        del self.order_map[order_id]
        if price_level.volume == 0:
            del target_dict[order.price]
            
        return True

def run_benchmark():
    print("--- Starting Algorithmic Benchmark ---")
    book = OrderBook()
    num_orders = 100000
    
    # 1. Benchmarking Insertions
    start_time = time.time()
    for i in range(num_orders):
        is_buy = random.choice([True, False])
        # Narrow price range to force collisions and trades
        price = random.randint(100, 105) if is_buy else random.randint(104, 110)
        size = random.randint(10, 100)
        
        order = Order(order_id=i, is_buy=is_buy, size=size, price=price)
        book.process_order(order)
        
    end_time = time.time()
    insertion_time = end_time - start_time
    
    print(f"Processed {num_orders} orders in {insertion_time:.4f} seconds.")
    print(f"Average time per order: {(insertion_time / num_orders) * 1000000:.2f} microseconds.")
    
    # 2. Benchmarking Cancellations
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
