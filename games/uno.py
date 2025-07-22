def uno(user_id):
    import random
    win = random.choice([True, False])
    if win:
        return True, "🃏 You won at Uno!"
    else:
        return False, "🃏 You lost at Uno. Try again!" 