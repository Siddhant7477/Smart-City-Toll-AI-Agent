# test_tools.py
from backend.tools import calculate_speed_fine, mock_toll_wallet_deduction

# Test 1 — No violation
result1 = calculate_speed_fine(posted_limit=60.0, actual_speed=55.0)
print("Test 1:", result1)

# Test 2 — Minor speeding
result2 = calculate_speed_fine(posted_limit=60.0, actual_speed=75.0)
print("Test 2:", result2)

# Test 3 — Heavy speeding
result3 = calculate_speed_fine(posted_limit=60.0, actual_speed=110.0)
print("Test 3:", result3)

# Test 4 — Wallet deduction
result4 = mock_toll_wallet_deduction(vechile_id="MH12AB1234", total_fine_amount=150.0)
print("Test 4:", result4)

# Test 5 — Zero fine (cleared)
result5 = mock_toll_wallet_deduction(vechile_id="MH12AB1234", total_fine_amount=0)
print("Test 5:", result5)