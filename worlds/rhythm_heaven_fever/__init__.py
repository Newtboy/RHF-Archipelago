import string
from typing import *

import worlds.rhythm_heaven_fever
from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld, World
from .items import *
from .options import *
from .regions import *
from .rules import *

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
            "Always Go for Perfect": self.options.always_perfect.value
        }

    def get_filler_item_name(self) -> str:
        return self.random.choice(list(JUNK_ITEM_IDS))

    def create_item(self, name: str) -> Item:
        if name in ALBUM_ITEM_IDS or name in LEVEL_ITEM_IDS:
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
        starting_album = 1
        album = f"Remix {starting_album}"
        ignored_levels = [album + " Unlock"] + [str + " Unlock" for str in worlds.rhythm_heaven_fever.levels_dict["core"][album]]
        # Albums
        if (not self.options.level_unlock_type.value): # {
            for item in ALBUM_ITEM_IDS:
                if (item != f"Album {starting_album}"): # {
                    item_pool.append(self.create_item(item))
        else:
            for item in LEVEL_ITEM_IDS:
                if (item not in ignored_levels): # {
                    item_pool.append(self.create_item(item))

        # Fill remaining locations with junk
        total_locations = len(self.multiworld.get_unfilled_locations(self.player))
        remaining = total_locations - len(item_pool)

        for _ in range(remaining):
            item_pool.append(self.create_item(self.get_filler_item_name()))

        self.multiworld.itempool += item_pool

    # Populates logic-based options for Universal Tracker
    def generate_early(self):
        if hasattr(self.multiworld, "re_gen_passthrough") and self.game in self.multiworld.re_gen_passthrough:
            slot_data = self.multiworld.re_gen_passthrough[self.game]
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