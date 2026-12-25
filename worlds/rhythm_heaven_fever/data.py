CAFE = "Cafe"
MUSIC = "Music"
BOOK = "Book"
FILLER1 = "Pose for the Fans"
FILLER2 = "Spider-free Candy"
FILLER3 = "Just a Man"
FILLER4 = "Random Monkey"
FILLER5 = "Tiny Hamburger"
FILLER6 = "High-speed Widget"
FILLER7 = "Library Book"
FILLER8 = "Pinwheel"
FILLER9 = "Migrating Bird"
FILLER0 = "Football"
TOYS = "Rhythm Toys"
CAR_TOY = "Toy Car"
POLICE_TOY = "Police Call"
CYMBAL_TOY = "Hi-Hat"
FIGHTER_TOY = "Rhythm Fighter"
ENDLESS = "Endless Games"
UPBEAT = "Mr. Upbeat"
WAKE = "Wake-Up Caller"
MONK = "Munchy Monk"
CUPID = "Lady Cupid"
TRIO = "The Clappy Trio"
SPIRITS = "Sneaky Spirits"
CALLIGRAPHY = "Power Calligraphy"
TRIAL = "Tap Trial"
NIGHT = "Night Walk"
GOLF = "Hole in One"
SCREWBOT = "Screwbot Factory"
SEESAW = "See-Saw"
DATE = "Double Date"
REMIX1 = "Remix 1"
FORK = "Fork Lifter"
TAMBOURINE = "Tambourine"
MEETING = "Board Meeting"
MONKEY_WATCH = "Monkey Watch"
REMIX2 = "Remix 2"
DOUGH = "Working Dough"
BUILT = "Built to Scale"
RALLY = "Air Rally"
FIGHTER = "Figure Fighter"
REMIX3 = "Remix 3"
RINGSIDE = "Ringside"
PACKING = "Packing Pests"
MICRO = "Micro-Row"
SAMURAI = "Samurai Slice"
REMIX4 = "Remix 4"
CATCH = "Catch of the Day"
FLIPPER = "Flipper-Flop"
EXHIBITION = "Exhibition Match"
FLOCKSTEP = "Flock Step"
REMIX5 = "Remix 5"
LAUNCH = "Launch Party"
DONK = "Donk-Donk"
BOSSA = "Bossa Nova"
RAP = "Love Rap"
REMIX6 = "Remix 6"
TAP = "Tap Troupe"
SHRIMP = "Shrimp Shuffle"
CHEER = "Cheer Readers"
KARATE = "Karate Man"
REMIX7 = "Remix 7"
SAMURAI2 = "Samurai Slice 2"
DOUGH2 = "Working Dough 2"
BUILT2 = "Built to Scale 2"
DATE2 = "Double Date 2"
REMIX8 = "Remix 8"
RAP2 = "Love Rap 2"
CHEER2 = "Cheer Readers 2"
GOLF2 = "Hole in One 2"
SCREWBOT2 = "Screwbot Factory 2"
REMIX9 = "Remix 9"
FIGHTER2 = "Figure Fighter 2"
MICRO2 = "Micro-Row 2"
PACKING2 = "Packing Pests 2"
KARATE2 = "Karate Man 2"
REMIX10 = "Remix 10"

levels_dict = {
    "toys": [
        CAR_TOY,
        POLICE_TOY,
        CYMBAL_TOY,
        FIGHTER_TOY
    ],
    "endless": [
        UPBEAT,
        WAKE,
        MONK,
        CUPID
    ],
    "extra": [
        TRIO,
        SPIRITS,
        CALLIGRAPHY,
        TRIAL,
        NIGHT
    ],
    "core": {
        REMIX1: [
            GOLF,
            SCREWBOT,
            SEESAW,
            DATE
        ],
        REMIX2: [
            FORK,
            TAMBOURINE,
            MEETING,
            MONKEY_WATCH
        ],
        REMIX3: [
            DOUGH,
            BUILT,
            RALLY,
            FIGHTER
        ],
        REMIX4: [
            RINGSIDE,
            PACKING,
            MICRO,
            SAMURAI
        ],
        REMIX5: [
            CATCH,
            FLIPPER,
            EXHIBITION,
            FLOCKSTEP
        ],
        REMIX6: [
            LAUNCH,
            DONK,
            BOSSA,
            RAP
        ],
        REMIX7: [
            TAP,
            SHRIMP,
            CHEER,
            KARATE
        ],
        REMIX8: [
            SAMURAI2,
            DOUGH2,
            BUILT2,
            DATE2
        ],
        REMIX9: [
            RAP2,
            CHEER2,
            GOLF2,
            SCREWBOT2
        ],
        REMIX10: [
            FIGHTER2,
            MICRO2,
            PACKING2,
            KARATE2
        ],
    }
}

levels = []
levelsNoRemixes = []
for remix in levels_dict["core"]:  # {
    for level in levels_dict["core"][remix]:  # {
        levels.append(level)
        levelsNoRemixes.append(level)
    # }
    levels.append(remix)
# }





