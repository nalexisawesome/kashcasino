import random

def eight_ball(user_id):
    import random
    win = random.choice([True, False])
    if win:
        return True, "🎱 You won at 8 Ball!"
    else:
        return False, "🎱 You lost at 8 Ball. Try again!" 