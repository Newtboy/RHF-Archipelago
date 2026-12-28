import string
from typing import *

import worlds.rhythm_heaven_fever
from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld, World
from .items import *
from .options import *
from .regions import *
from .rules import *
from .data import BOOK, MUSIC

class RhythmHeavenFeverWeb(WebWorld):
    theme = "partyTime"

    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Rhythm Heaven Fever randomizer connected to an Archipelago Multiworld.",
        "English",
        "setup_en.md",

        "setup/en",
        ["CallMeZero", "xMcacutt", "Beble"]
    )

    tutorials = [setup_en]
    option_groups = rhythm_heaven_fever_option_groups


class RhythmHeavenFeverWorld(World):
    """
    AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
    """
    game = "Rhythm Heaven Fever"
    rhythm_heaven_fever_world_version = "v1.0.0"
    options_dataclass = RhythmHeavenFeverOptions
    options: RhythmHeavenFeverOptions
    topology_present = True
    item_name_to_id = {**ALL_ITEM_TABLE}
    ut_can_gen_without_yaml = True

    # location_name_to_id = {name: item.code for name, item in rhythm_heaven_fever_location_table.items()}
    location_name_to_id = {
        **ALL_LOCATION_TABLE
    }

    web = RhythmHeavenFeverWeb()

    def __init__(self, multiworld: MultiWorld, player: int):
        super().__init__(multiworld, player)
        self.item_pool = []


    def fill_slot_data(self) -> Mapping[str, Any]:
        #self.generate_puml()
        return {
            "Required Rank": self.options.required_rank.value,
            "Include Endless": self.options.include_endless.value,
            "Remix Count": self.options.remix_count.value,
            "Ranksanity": self.options.ranksanity.value,
            "Ranksanity Cap": self.options.ranksanity_max_cap.value,
            "Ranksanity Use Remixes": self.options.ranksanity_use_remixes.value,
            "Level Unlock Type": self.options.level_unlock_type.value,
            "Goal Criteria": self.options.goal_criteria.value,
            "Level Count": self.options.level_count.value,
            "Album Count": self.options.album_count.value,
            "Always Go for Perfect": self.options.always_perfect.value,
            "Lock B Button": self.options.lock_b_button.value,
            "B Button Logic": self.options.b_button_logic.value,
            "Starting Items": self.starting_items
        }

    def get_filler_item_name(self) -> str:
        return self.random.choice(list(JUNK_ITEM_IDS))

    def create_item(self, name: str) -> Item:
        if name in ALBUM_ITEM_IDS or name in LEVEL_ITEM_IDS or name in CONTROL_ITEM_IDS:
            classification = ItemClassification.progression
        else:
            classification = ItemClassification.filler

        return RhythmHeavenFeverItem(
            name,
            classification,
            ALL_ITEM_TABLE[name],
            self.player
        )

    def create_items(self) -> None:
        self.create_item_pool()

    def create_item_pool(self) -> None:
        item_pool = []

        # Level/Album Items
        item_ids = LEVEL_ITEM_IDS if self.options.level_unlock_type.value else ALBUM_ITEM_IDS

        for item in item_ids:
            if (item not in self.starting_items): # {
                item_pool.append(self.create_item(item))

        # Control Items
        if self.options.lock_b_button.value:
            for item in CONTROL_ITEM_IDS:
                item_pool.append(self.create_item(item))

        # Fill remaining locations with junk
        total_locations = len(self.multiworld.get_unfilled_locations(self.player))
        remaining = total_locations - len(item_pool)

        if remaining >= 62: # Put in all the books and some/all of the music, then fill any left with flow items
            cafe_items = min(remaining, 119)

            for i in range(cafe_items):
                if i <= 30:
                    item_pool.append(self.create_item(f"Random {BOOK}"))
                else:
                    item_pool.append(self.create_item(f"Random {MUSIC}"))

            remaining -= cafe_items

            if remaining > 0:
                for _ in range(remaining):
                    item_pool.append(self.create_item(self.get_filler_item_name()))

        elif remaining > 0: # Just fill what we can
            for i in range(remaining):
                if i % 2 == 0:
                    item_pool.append(self.create_item(f"Random {BOOK}"))
                else:
                    item_pool.append(self.create_item(f"Random {MUSIC}"))

        self.multiworld.itempool += item_pool

    # Stuff to do at generation
    def generate_early(self):
        passthrough = getattr(self.multiworld, "re_gen_passthrough", {})

        if self.game in passthrough: # UT stuff
            slot_data = passthrough[self.game]
            self.options.required_rank.value = slot_data["Required Rank"]
            self.options.include_endless.value = slot_data["Include Endless"]
            self.options.remix_count.value = slot_data["Remix Count"]
            self.options.ranksanity.value = slot_data["Ranksanity"]
            self.options.ranksanity_max_cap.value = slot_data["Ranksanity Cap"]
            self.options.ranksanity_use_remixes.value = slot_data["Ranksanity Use Remixes"]
            self.options.level_unlock_type.value = slot_data["Level Unlock Type"]
            self.options.goal_criteria.value = slot_data["Goal Criteria"]
            self.options.level_count.value = slot_data["Level Count"]
            self.options.album_count.value = slot_data["Album Count"]  
            self.options.lock_b_button.value = slot_data["Lock B Button"]
            self.options.b_button_logic.value = slot_data["B Button Logic"]
            self.starting_items = slot_data["Starting Items"]
        else:
            self.starting_items = self.determine_start()

        for item_name in self.starting_items:
            self.multiworld.push_precollected(self.create_item(item_name))

    def determine_start(self):
        if not self.options.level_unlock_type.value: # Level unlock is albums
            if self.options.random_starting_levels:
                return [f"Album {album_id}" for album_id in self.random.sample(range(1,11), self.options.random_album_count)]
            else:
                return ["Album 1"]
        else: # Level unlock is individual
            if self.options.random_starting_levels:
                if self.options.lock_b_button:
                    # Need to guarantee at least one starting level has checks that don't require B button
                    start = []
                    pool = levels.copy()
                    exclusions = b_button_exclude_loose.copy()

                    if self.options.required_rank == self.options.required_rank.option_superb or self.options.b_button_logic == self.options.b_button_logic.option_strict:
                        exclusions.extend(b_button_exclude_strict)

                    guaranteed_level = self.random.choice([level for level in pool if level not in exclusions])

                    start.append(f"{guaranteed_level} Unlock")
                    pool.remove(guaranteed_level)

                    if self.options.random_level_count > 1:
                        for level_id in self.random.sample(range(49), self.options.random_level_count - 1):
                            start.append(f"{pool[level_id]} Unlock")

                    print(start)

                    return start
                else:
                    return [f"{levels[level_id]} Unlock" for level_id in self.random.sample(range(50), self.options.random_level_count)]
            else:
                return [f"{levels[level_id]} Unlock" for level_id in range(5)]

    # The part that ACTUALLY creates locations
    def create_regions(self):
        create_regions(self)

    def set_rules(self):
        rules.set_rules(self)

    # Standard Universal Tracker slot data passthrough
    @staticmethod
    def interpret_slot_data(slot_data: Dict[str, Any]) -> Dict[str, Any]:
        return slot_data    

# Client launch

from worlds.LauncherComponents import Component, components, Type, launch_subprocess


def launch_rhf_client(*args):
    from .client.startup import main
    launch_subprocess(main, name="Rhythm Heaven Fever Client", args=args)


components.append(
    Component(
        display_name="Rhythm Heaven Fever Client",
        func=launch_rhf_client,
        component_type=Type.CLIENT,
        game_name="Rhythm Heaven Fever",
        description="Archipelago client for Rhythm Heaven Fever.",
    )
)