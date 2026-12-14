import os
import random
import re

from bot import drawBotName, drawBotBehavior

deck = ["Ambassador", "Ambassador", "Ambassador", "Assassin", "Assassin"
        , "Assassin", "Contessa", "Contessa", "Contessa", "Captain"
        , "Captain", "Captain", "Duke", "Duke", "Duke"]

graveyard = []


random.shuffle(deck)
class Player():
    def __init__(self, name):
        self.name = name
        self.coins = 2
        self.influence = 2
        self.hand = drawCards([], 2)
        self.dead = False
        pass
    def loseInfluence(self):
        self.influence -= 1
        lostcard = self.hand[random.randrange(len(self.hand))]
        loseCard(self, lostcard)
        graveyard.append(lostcard)
        if self.influence == 0:
            print(f"{self.name}'s Empire Crumbled!")
            self.dead = True
    def gainCoins(self, amount):
        self.coins += amount
        return
    def loseCoins(self, amount):
        if self.coins < amount:
            self.coins = 0
        self.coins -= amount
        return


class Bot(Player):
    def __init__(self):
        super().__init__(drawBotName())
        self.behavior = drawBotBehavior()
        pass
    def selectAction(self, choices, type, card):
        if type == "defense":
            scores = self.calculateDefensiveScore(card)
        else:
            scores = self.calculateTurnScore()
        action = None
        actionScore = 0
        for score in scores:
            if score not in choices:
                # Wait. That's illegal
                scores[score] = -10000
            if scores[score] > actionScore:
                action = score
                actionScore = scores[score]
        return action
    def selectTarget(self, choices):
        return random.choice([i for i in range(len(choices)) if choices[i] != self])
    def calculateTurnScore(self):
        scores = {
            "Income": 10.0 * self.behavior["strategy"],
            "Foreign Aid": 5.0 * self.behavior["strategy"],
            "Coup": 0.0 * self.behavior["aggressiveness"],
            "Duke":40.0 * self.behavior["strategy"],
            "Assassin": -1000.0 * self.behavior["aggressiveness"],
            "Ambassador": 30.0 * self.behavior["strategy"],
            "Captain": 35.0 * self.behavior["aggressiveness"],
        }
        if(self.coins >= 7):
            scores["Coup"] += 2000

        if(self.coins >= 3):
            scores["Assassin"] = 50

        for score in scores.keys():
            if checkForCard(self, score):
                scores[score] += 25

                count = 0
                total = 0

                counters = [counter for counter in actions[score].get("Counters") if actions[counter].get("Type") == "Card"]
                total = len(counters) * 3
                for counter in counters:
                    count += graveyard.count(counter)
                if count == 0:
                    # Very Risky
                    scores[score] -= 20
                else:
                    scores[score] += 40 * (1 - (count/total))
                    
                    
            elif actions[score].get("Type") != "Card":
                scores[score] += 15
            else:
                riskScore = graveyard.count(score) * 0.15
                scores[score] *= (self.behavior["risk_taking"] - riskScore)
        return scores
    def calculateDefensiveScore(self, card):
        challengeScores = {
            "Duke": 10,
            "Captain": 20,
            "Ambassador": 5,
            "Contessa": 25,
            "Assassin": 10
        }

        scores = {
            "Duke": 40.0 * self.behavior["aggressiveness"],
            "Challenge": challengeScores[card] * self.behavior["aggressiveness"],
            "Ambassador": 25.0 * self.behavior["strategy"],
            "Captain": 35.0 * self.behavior["aggressiveness"],
            "Contessa": 80.0 * self.behavior["strategy"],
            "Nothing": 40.0
        }
        amountKnown = graveyard.count(card) + self.hand.count(card)
        if amountKnown == 3:
            # STOP RIGHT THERE CRIMINAL SCUM!!!
            scores["Challenge"] = 1000.0
        else:
            # I don't know. He might be telling the truth
            scores["Challenge"] += 15 * amountKnown
        for score in scores.keys():
            if checkForCard(self, score):
                scores[score] += 25
                if actions.get(card).get("Counters").count(score) == 0:
                    scores[score] = 0
                
            elif actions[score].get("Type") != "Card":
                scores[score] += 15               
            else:
                scores[score] *= (self.behavior["risk_taking"])
                if actions.get(card).get("Counters").count(score) == 0:
                    scores[score] = 0
                
        return scores

# DESIGN FUNCTIONS

def visual_len(text):
    # 1. Strip ANSI color escape codes (they take 0 visual space)
    plain = re.sub(r'\x1b\[[0-9;]*m', '', text)
    
    # 2. Count double-width symbols/emojis (each adds +1 visual column)
    # Emojis generally live above unicode ordinal 0x2300
    emoji_extra = sum(1 for char in plain if ord(char) > 0x2300)
    
    return len(plain) + emoji_extra

def format_row(content, inner_width=60):
    vis_width = visual_len(content)
    padding = max(0, inner_width - vis_width)
    return f"║ {content}{' ' * padding} ║"

class Colors:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    
    # Text Colors
    RED     = "\033[91m"  # Aggressive / Eliminated / Lethal
    GREEN   = "\033[92m"  # Safe / Income / Success
    YELLOW  = "\033[93m"  # Bluffs / Coins / Prompts
    BLUE    = "\033[94m"  # Info / Turns
    PURPLE  = "\033[95m"  # Roles / Cards
    CYAN    = "\033[96m"  # System / Headers
    GRAY    = "\033[90m"  # Graveyard / Inactive

def header(text):
    return f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}"

def card_str(card_name):
    return f"{Colors.PURPLE}{card_name}{Colors.RESET}"

def coin_str(amount):
    return f"{Colors.YELLOW}🪙 {amount} Coins{Colors.RESET}"

def display_table_status(players):
    print("\n" + "=" * 45)
    print("  CURRENT TABLE STATUS")
    print("=" * 45)
    for p in players:
        if not p.dead:
            # Displays player name, coins, and current influence count
            print(f"• {p.name:<20} │ 🪙  {p.coins} Coins │ 📜 {len(p.hand)} Influence")
    print("=" * 45 + "\n")

def print_player_hud(turn_name, turn_num, coins, influence, hand, graveyard):
    WIDTH = 60
    
    top =    "╔" + "═" * (WIDTH + 2) + "╗"
    middle = "╠" + "═" * (WIDTH + 2) + "╣"
    bottom = "╚" + "═" * (WIDTH + 2) + "╝"
    
    hand_str = ", ".join(hand)
    grave_str = ", ".join(graveyard) if graveyard else "Empty"
    
    print(top)
    print(format_row(f"{turn_name.upper()}'S TURN (Turn {turn_num})", WIDTH))
    print(middle)
    print(format_row(f"🪙  {coins} Coins  │  📜 Influence: {influence}", WIDTH))
    print(format_row(f"🃏 Hand: [{hand_str}]", WIDTH))
    print(format_row(f"🪦 Graveyard: [{grave_str}]", WIDTH))
    print(bottom)

def print_actions(actions):
    print(f"{Colors.BOLD}{Colors.YELLOW}Choose an Action:{Colors.RESET}")
    for idx, (action, is_bluff) in enumerate(actions):
        num = f"{Colors.BOLD}[{idx}]{Colors.RESET}"
        
        if is_bluff:
            tag = f"{Colors.RED}(BLUFF){Colors.RESET}"
            name = f"{Colors.DIM}{action}{Colors.RESET}"
        else:
            tag = f""
            name = f"{Colors.BOLD}{action}{Colors.RESET}"
            
        print(f"  {num} {name.ljust(25)} {tag}")
    print()

def turnUI(user, turnNumber):
    display_table_status(players)
    print_player_hud(user.name, turnNumber, user.coins, user.influence, user.hand, graveyard)
    return




# TODO: Create the game loop in here
def main():
    print("Welcome to Coup! The Game of Deception and Strategy! Using totally not stolen characters from other media franchises(plz don't sue)! Made by Abyssal Domino")
    for player in players:
        print(f"{player.name} has joined the game.")
    turns = 1
    while len([p for p in players if not p.dead]) != 1:
        display_table_status(players)
        wait = input("Press Enter to Continue...(Type q to Quit)")
        counter = 0
        while counter < len(players) and wait != "q":
            if not players[counter].dead:
                turn(players[counter], turns)
                wait = input("Press Enter to Continue...(Type q to Quit)")
                if wait == "q":
                    break
            counter += 1
        if wait == "q":
            break
        turns += 1
    winner = [p for p in players if not p.dead]
    if len(winner) == 1:
        print(f"{winner[0].name} Wins the Game!")
    return

# TODO: Turn loop for the game.
def turn(user, turnNumber, action=["Income", "Foreign Aid", "Coup", "Assassin", "Ambassador", "Captain", "Duke"]):
    if user.coins >= 10:
        print(f"{user.name} has 10 or more coins and must Coup!")
        action = ["Coup"]
    selection = actions.get(user.selectAction(action, "turn", None)) if isinstance(user, Bot) else selectAction(user, action, turnNumber)
    target = selection.get("Target")(user, selection.get("Fee"))
    turns = turnOrder(user, target)
    if target == False:
        print("No Action was Taken")
        return
    print(f"{user.name} used {selection.get('Name')}") if target == user else print(f"{user.name} used {selection.get('Name')} on {target.name}")
    if len(selection.get("Counters")) == 0:
        selection.get("Function")(user, target)
    # This can be Challenged or Block
    else: 
        result = counterPlay(selection, turns, user, target)
        if result != user:
            print("No Action was Taken")
            return
        selection.get("Function")(user, target)
        
    return

# HELPER FUNCTIONS 

# TODO: Check if user holds Card in hand
def checkForCard(user, card):
    if user.hand.count(card) != 0:
        return True
    return False

# TODO: On successful challenge, swap cards with Royal Deck
def swapCards(user):
    for player in players:
        if player == user:
            card = player.hand.pop(random.randrange(len(player.hand)))
            deck.append(card)
            player.hand = drawCards(player.hand, player.influence)
    return

def loseCard(user, card):
    print(f"{user.name} revealed {card}")
    user.hand.remove(card)
    return

# TODO: Draw Two Random Cards from the Deck
def drawCards(hand, amount):
    if not deck:
        print("The Royal Deck is Empty! Reshuffling the Graveyard into the Deck.")
        deck.extend(graveyard)
        graveyard.clear()
        random.shuffle(deck) 
    while len(hand) < amount:
        hand.append(deck.pop(random.randrange(len(deck))))
    return hand

# TODO: Asks for player to insert name.
def playerName():
    return input("Please Enter a Player Name: ")

# TURN FUNCTIONS

def counterPlay(selection, turns, user, target=None):
    winner = None
    for player in turns:
        if player == target:
            winner = challengeOrBlock(player, user, selection.get("Counters"), selection.get("Name"))
        elif user == target:
            winner = challengeOrBlock(player, user, selection.get("Counters"), selection.get("Name"))
        else:
            winner = challengeSelection(player, user, selection.get("Name"))
        if winner != None:
            break
    if winner == None:
        winner = user
        return winner
    return winner

# TODO: Challenger Challenges the User's claim
def challenge(user, challenged, card):
    print(f"{user.name} challenged {challenged.name}")
    if checkForCard(challenged, card):
        print(f"{challenged.name} told the Truth. Challenge Failed")
        loseCard(challenged, card)
        challenged.hand = drawCards(challenged.hand, challenged.influence)
        user.loseInfluence()
        return challenged
    print(f"{challenged.name} Bluffed! Challenge Succeeded")
    challenged.loseInfluence()
    return user

def challengeSelection(user, target, card):
    if not isinstance(user, Bot):
        print(f"🃏Hand: {user.hand}")
    selection = input(f"{user.name}, do you want to challenge {target.name}'s {card} Claim? (y/n): ") if not isinstance(user, Bot) else user.selectAction(["challenge", "nothing"], "defensive", card)
    if selection == "y":
        return challenge(user, target, card)
    else:
        return target

# TODO: Used on a targeted card(Assassin Claim on Target)
def challengeOrBlock(user, target, choices, card):
    if not isinstance(user, Bot):
        print(f"{user.name}, do you want to Challenge or Block {target.name}'s {card} Claim?")
        print(f"🃏Hand: {user.hand}")
        print_actions([(choice, actions.get(choice).get("Type") == "Card" and not checkForCard(user, choice)) for choice in choices])
    selected = choices[int(input(f"{user.name}, choose an option: "))] if not isinstance(user, Bot) else user.selectAction(choices, "defense", card)
    if selected == "Challenge":
        return challenge(user, target, card)
    elif selected == "Nothing":
        return None
    else:
        print(f"{user.name} blocked with {selected}")
        counterCounter = challengeSelection(target, user, selected)
        if counterCounter == None:
            return target
        return counterCounter

# TODO: User Selects Action
def selectAction(user, choices, turnNumber=0):
    turnUI(user, turnNumber)
    print_actions([(choice, actions.get(choice).get("Type") == "Card" and not checkForCard(user, choice)) for choice in choices])
    selection = int(input(f"{user.name}, choose an action: "))
    action = actions.get(choices[selection])
    return action

def turnOrder(user, target):
    turns = [p for p in players if not p.dead]
    turns.remove(user)
    random.shuffle(turns)
    for player in turns:
        if player == target:
            turns.remove(player)
            turns.insert(0, player)
    return turns

# ACTION FUNCTIONS

def nothing(user, target):
    print(f"{user.name} did nothing")
    return False

def income(user, target):
    print(f"{user.name} took 1 coin in Income")
    user.gainCoins(1)
    return True

def foreign_aid(user, target):
    print(f"{user.name} took 2 coins in Foreign Aid")
    user.gainCoins(2)
    return True

def coup(user, target):
    print(f"{user.name} Couped {target.name}")
    target.loseInfluence()
    return True

def assassin(user, target):
    print(f"{user.name} Assassinated {target.name}")
    if target.influence == 0:
        print(f"{target.name} has no influence left to lose! Assassination failed.")
    target.loseInfluence()
    return True

def ambassador(user, target):
    print(f"{user.name} used Ambassador to swap cards with the Royal Deck")
    swapCards(user)
    return True

def contessa(user, target):
    print(f"{user.name} blocked {target.name}'s Assassination")
    return True

def captain(user, target):
    if target.coins < 2:
        amount = target.coins
        print(f"{user.name} stole {amount} coins from {target.name}")
        return True
    print(f"{user.name} stole 2 coins from {target.name}")
    user.gainCoins(2)
    target.loseCoins(2)
    return True

def duke(user, target):
    user.gainCoins(3)
    print(f"{user.name} took 3 coins in Tax")
    return True

# TARGET FUNCTIONS

def selfTarget(user, fee=0):
    return user

def targetPlayer(user, fee = 0):
    options = [p for p in players if not p.dead]
    options.pop(options.index(user))
    if not(isinstance(user, Bot)):
        print("Players:")
        print_actions([(player.name, False) for player in options if not player.dead])
        target = int(input(f"{user.name}, choose a target player: "))
    else:
        target = user.selectTarget(options)
    return options[target]

# Function to have player pay fee before taking action. Then select Target.
def payFee(user, fee):
    if user.coins < fee:
        print(f"{user.name} does not have enough coins to pay the fee of {fee}. Action failed.")
        return False
    user.loseCoins(fee)
    target = targetPlayer(user, fee)
    return target

actions = {
    "Challenge":{
        "Name": "Challenge",
        "Type": "Player",
        "Function": nothing,
        "Counters": [],
        "Target": selfTarget,
        "Fee": 0
    },
    "Nothing": {
        "Name": "Nothing",
        "Type": "Player",
        "Function": nothing,
        "Counters": [],
        "Target": selfTarget,
        "Fee": 0
    },
    "Income":{
        "Name": "Income",
        "Type": "Player",
        "Function": income,
        "Counters": [],
        "Target": selfTarget,
        "Fee": 0
    },
    "Foreign Aid":{
        "Name": "Foreign Aid",
        "Type": "Player",
        "Function": foreign_aid,
        "Counters": ["Duke", "Nothing"],
        "Target": selfTarget,
        "Fee": 0
    },
    "Duke":{
        "Name": "Duke",
        "Type": "Card",
        "Function": duke,
        "Counters": ["Challenge", "Nothing"],
        "Target": selfTarget,
        "Fee": 0
    },
    "Coup":{
        "Name": "Coup",
        "Type": "Player",
        "Function": coup,
        "Counters": [],
        "Target": payFee,
        "Fee": 7
    },
    "Captain": {
        "Name": "Captain",
        "Type": "Card",
        "Function": captain,
        "Counters": ["Ambassador", "Captain", "Nothing", "Challenge"],
        "Target": targetPlayer,
        "Fee": 0
    },
    "Ambassador": {
        "Name": "Ambassador",
        "Type": "Card",
        "Function": ambassador,
        "Counters": ["Challenge", "Nothing"],
        "Target": selfTarget,
        "Fee": 0
    },
    "Assassin": {
        "Name": "Assassin",
        "Type": "Card",
        "Function": assassin,
        "Counters": ["Contessa", "Nothing", "Challenge"],
        "Target": payFee,
        "Fee": 3
    },
    "Contessa": {
        "Name": "Contessa",
        "Type": "Card",
        "Function": contessa,
        "Counters": ["Challenge", "Nothing"],
        "Target": selfTarget,
        "Fee": 0
    }
}
players = [Player(input("Enter a Name for your Character: ")), Bot(), Bot(), Bot(), Bot(), Bot()]
main()
