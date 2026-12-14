import random



BOT_NAMES = [
    # --- The Original Squad & Lore ---
    "Amber", "Tom", "Rose", "Diamond", "Nega Dom", "Regular Guy", "Jax", "Elena", "Vance", 
    "Soren", "Kira", "Milo", "Nadia", "Gideon", "Lyra", "Finn", "Isla", "Ronan", "Selene", "Dax", "Liora",
    "Cyrus", "Eira", "Jasper", "Kael", "Luna", "Orin", "Rhea", "Talon", "Vera", "Zane",
    
    # --- Video Game Icons ---
    "Captain Price", "Master Chief", "Lara Croft", "Geralt of Rivia", "Kratos", "Aloy", "Ellie", "Joel", 
    "Nathan Drake", "Samus Aran", "Link", "Mario", "Luigi", "Sonic the Hedgehog", "Pikachu", "Kirby", "Donkey Kong",
    
    # --- Bikini Bottom Crew ---
    "Spongebob Squarepants", "Patrick Star", "Squidward Tentacles", "Mr. Krabs", "Plankton", "Sandy Cheeks", 
    "Gary the Snail", "Karen Plankton", "Larry the Lobster", "Pearl Krabs", "Mrs. Puff", "Bubble Bass", "Flying Dutchman",
    
    # --- Classic Cartoons & Mystery Inc. ---
    "Scooby-Doo", "Shaggy Rogers", "Velma Dinkley", "Daphne Blake", "Fred Jones", "Scrappy-Doo", 
    "Marvin the Martian", "Bugs Bunny", "Daffy Duck", "Porky Pig", "Elmer Fudd", "Tweety Bird", "Sylvester the Cat", "Yosemite Sam", "Foghorn Leghorn",
    
    # --- Rick and Morty ---
    "Rick Sanchez", "Morty Smith", "Summer Smith", "Beth Smith", "Jerry Smith", "Birdperson", "Squanchy", 
    "Mr. Meeseeks", "Mr. Poopybutthole", "Tammy Guetermann", "Abradolf Lincler", "Krombopulos Michael", "Unity", "Evil Morty", 
    
    # --- Scott Pilgrim vs. The World ---
    "Scott Pilgrim", "Ramona Flowers", "Knives Chau", "Stephen Stills", "Gideon Graves", "Envy Adams", 
    "Wallace Wells", "Todd Ingram", "Roxy Richter", "Lucas Lee", "Matthew Patel", "The Katayanagi Twins", 
    
    # --- US Presidents (The Founding Bluffers) ---
    "George Washington", "Abraham Lincoln", "Thomas Jefferson", "Benjamin Franklin", "Alexander Hamilton", 
    "John Adams", "James Madison", "James Monroe", "Andrew Jackson", "Martin Van Buren", "William Henry Harrison", "John Tyler", "James K. Polk", "Zachary Taylor", "Millard Fillmore",
    
    # --- Supernatural ---
    "Sam Winchester", "Dean Winchester", "Castiel", "Crowley", "Bobby Singer", "Lucifer Morningstar", 
    "Rowena MacLeod", "Jack Kline", "Charlie Bradbury", "Kevin Tran", "Gabriel", "Metatron", "Amara", "Abaddon",
    
    # --- Marvel Multiverse & Rivals Roster ---
    "Luna Snow", "Emma Frost", "Bucky Barnes", "Thor", "Tony Stark", "Steve Rogers", "Natasha Romanoff", 
    "Bruce Banner", "Clint Barton", "Wanda Maximoff", "Vision", "Peter Parker", "Stephen Strange", "T'Challa", 
    "Carol Danvers", "Scott Lang", "Sam Wilson", "Nick Fury", "Loki", "Thanos", "Jeff the Land Shark", "Magik", "Galacta",

    # --- Culinary Legends & Fast-Food Royalty ---
    "Gordon Ramsay", "Guy Fieri", "Bobby Flay", "Julia Child", "Chef Boyardee", 
    "Ronald McDonald", "The Burger King", "Wendy", "Colonel Sanders", "Grimace", 
    "The Noid", "Swedish Chef", "Remy the Rat", "Sanji", "Salt Bae"
]


def drawBotName():
    random.shuffle(BOT_NAMES)
    return BOT_NAMES.pop(random.randint(0, len(BOT_NAMES) - 1))

def drawBotBehavior():
    beh = ["normal", "aggressive", "defensive", "bluff_master", "random"]
    return bot_behaviors[beh[random.randrange(len(beh))]]

bot_behaviors = {
    # Baseline behavior for a bot, can be adjusted to create different personalities and strategies.
    "normal": {
        # How likely the bot is to take risks in the game, such as bluffing or making bold moves.
        "risk_taking": 1,
        # How aggressive the bot is in its actions, such as challenging other players or taking coins from them.
        "aggressiveness": 1,
        # How often the bot will prioritize income-generating actions, such as Foreign Aid or using the Income action.
        "strategy": 1
    },
    # Adjusting the bot's behavior to be more aggressive, taking more risks and bluffing more often.
    "aggressive": {
        "risk_taking": 1.25,
        "aggressiveness": 1.25,
        "strategy": 1
    },
    # Adjusting the bot's behavior to be more defensive, focusing on income generation.
    "defensive": {
        "risk_taking": 1,
        "aggressiveness": 1,
        "strategy": 1.25
    },
    # Adjusting the bot's behavior to be a master of bluffing, taking calculated risks and bluffing frequently.
    "bluff_master": {
        "risk_taking": 1.5,
        "aggressiveness": 1,
        "strategy": 1
    },
    # Randomly generated behavior for a bot, creating unpredictable and varied strategies.
    "random": {
        "risk_taking": random.randint(100, 150) / 100,
        "aggressiveness": random.randint(100, 150) / 100,
        "strategy": random.randint(100, 150) / 100
    }
}

# Starting Scores for each action, which can be modified based on the bot's behavior and game state. 
# Higher scores indicate that choice is more favorable for the bot to take. 
# These scores can be adjusted based on the bot's behavior and the current game state.