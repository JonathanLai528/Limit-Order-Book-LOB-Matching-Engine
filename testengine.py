import unittest
from Limit_Order_Book_Engine import Order, OrderBook

class TestLimitOrderBook(unittest.TestCase):

    def setUp(self):
        """Creates a fresh order book before every test."""
        self.book = OrderBook()

    def test_order_insertion(self):
        """Tests that resting orders are correctly added to the book."""
        order1 = Order(order_id=1, is_buy=True, size=100, price=105)
        self.book.process_order(order1)
        
        # Check that the order is in the map and the bids dictionary
        self.assertIn(1, self.book.order_map)
        self.assertIn(105, self.book.bids)
        self.assertEqual(self.book.bids[105].volume, 100)

    def test_price_time_priority(self):
        """Tests that orders at the same price are executed in FIFO order."""
        # Two sellers at the same price
        sell_order_1 = Order(order_id=1, is_buy=False, size=50, price=110)
        sell_order_2 = Order(order_id=2, is_buy=False, size=50, price=110)
        self.book.process_order(sell_order_1)
        self.book.process_order(sell_order_2)
        
        # A buyer comes in for 50 shares at 110
        buy_order = Order(order_id=3, is_buy=True, size=50, price=110)
        self.book.process_order(buy_order)
        
        # sell_order_1 should be executed (removed) because it arrived first
        self.assertNotIn(1, self.book.order_map)
        # sell_order_2 should still be resting in the book
        self.assertIn(2, self.book.order_map)
        self.assertEqual(self.book.asks[110].volume, 50)

    def test_partial_fill_and_sweep(self):
        """Tests that a large order sweeps multiple price levels."""
        # Sellers at different price levels
        self.book.process_order(Order(order_id=1, is_buy=False, size=10, price=101))
        self.book.process_order(Order(order_id=2, is_buy=False, size=20, price=102))
        self.book.process_order(Order(order_id=3, is_buy=False, size=50, price=103))
        
        # Massive buy order willing to pay up to 103
        large_buy = Order(order_id=4, is_buy=True, size=40, price=103)
        self.book.process_order(large_buy)
        
        # Order 1 (10 shares) and Order 2 (20 shares) should be fully consumed
        self.assertNotIn(1, self.book.order_map)
        self.assertNotIn(2, self.book.order_map)
        
        # Order 3 should have 40 shares remaining (50 - 10 remainder from the buy)
        self.assertIn(3, self.book.order_map)
        self.assertEqual(self.book.asks[103].volume, 40)
        
        # The large buy order should be completely filled and not in the resting book
        self.assertNotIn(4, self.book.order_map)

    def test_o1_cancellation(self):
        """Tests that an order is successfully removed and memory is cleaned up."""
        order1 = Order(order_id=1, is_buy=True, size=100, price=105)
        self.book.process_order(order1)
        
        # Cancel the order
        success = self.book.cancel_order(1)
        
        self.assertTrue(success)
        self.assertNotIn(1, self.book.order_map)
        # The price level should be deleted since volume is 0 to prevent memory leaks
        self.assertNotIn(105, self.book.bids)

if __name__ == '__main__':
    unittest.main()
