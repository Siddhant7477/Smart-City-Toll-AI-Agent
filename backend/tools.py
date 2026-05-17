def calculate_speed_fine(posted_limit:float,actual_speed:float):
    if actual_speed <= posted_limit:
        return 0.0

    excess_speed = actual_speed - posted_limit
    fine = excess_speed * 100.0
    return float(fine)

def mock_toll_wallet_deduction(vechile_id:str, total_fine_amount:float, FASTag=None):
    if total_fine_amount <= 0:
        return f"Vechile {vechile_id} cleared.No outstanding fine deductions needed."

    return f"Success:Deducted $ {total_fine_amount:.2f} from FASTag Wallet linked to Vechile {vechile_id} "
