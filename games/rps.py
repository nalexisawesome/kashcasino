import random

def rps(user_id):
    import random
    win = random.choice([True, False])
    if win:
        return True, "✊🖐✌ You won at Rock Paper Scissors!"
    else:
        return False, "✊🖐✌ You lost at Rock Paper Scissors. Try again!" 