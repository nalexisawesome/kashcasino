def chess(user_id):
    import random
    win = random.choice([True, False])
    if win:
        return True, "♟️ You won at Chess!"
    else:
        return False, "♟️ You lost at Chess. Try again!" 