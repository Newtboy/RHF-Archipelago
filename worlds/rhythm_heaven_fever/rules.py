import typing

from .locations import ALL_LOCATION_TABLE
from rule_builder.rules import True_, Has, HasAllCounts

from .data import levels, levels_dict, BBUTTON
from .client.RHFEnums import LevelCompletion

if (typing.TYPE_CHECKING): # {
	from . import RhythmHeavenFeverWorld

b_button_exclude_loose = [
	"Screwbot Factory",
	"Tambourine",
	"Built to Scale",
	"Remix 3",
	"Ringside",
	"Packing Pests",
	"Samurai Slice",
	"Remix 4",
	"Flipper-Flop",
	"Flock Step",
	"Remix 5",
	"Shrimp Shuffle",
	"Karate Man",
	"Remix 7",
	"Samurai Slice 2",
	"Working Dough 2",
	"Built to Scale 2",
	"Remix 8",
	"Screwbot Factory 2",
	"Remix 9",
	"Packing Pests 2",
	"Karate Man 2",
	"Remix 10",
]

b_button_exclude_strict = [
	"Remix 1",
	"Remix 2",
	"Working Dough",
	"Cheer Readers",
	"Cheer Readers 2"
]	


def set_rules(world: "RhythmHeavenFeverWorld"):
	player = world.player

	RANKS = ["OK...", "Superb!", "Perfect!"]
	ranks = RANKS[:world.options.ranksanity_max_cap.value]

	# SELECTED LEVELS
	selected_albums = list(levels_dict["core"].items())

	selected_levels = [
		level
		for remix, album_levels in selected_albums
		for level in [remix, *album_levels]
	]

	selected_levels = levels

	for i, level in enumerate(selected_levels):
		# Base checks
		is_remix = level in levels_dict["core"]

		if world.options.level_unlock_type:
			access = Has(f"{level} Unlock")
		else:
			access = Has(f"Album {i // 5 + 1}")

		if world.options.lock_b_button.value:
			if level not in b_button_exclude_loose and level not in b_button_exclude_strict:
				rule = access
			elif level in b_button_exclude_loose or not world.options.b_button_logic or world.options.required_rank == world.options.required_rank.option_superb:
				rule = access & Has(f"{BBUTTON}")
			else:
				rule = access					
		else:
			rule = access

		world.multiworld.get_location(level, player).access_rule = rule.resolve(world)

		# Ranksanity
		if world.options.ranksanity.value and (not is_remix or world.options.ranksanity_use_remixes.value):
			for rank in ranks:
				if world.options.lock_b_button.value:
					if rank != "OK...":
						if level not in b_button_exclude_loose and level not in b_button_exclude_strict:
							rule = access
						else:
							rule = access & Has(f"{BBUTTON}")						
					else:
						if level not in b_button_exclude_loose and level not in b_button_exclude_strict:
							rule = access
						elif level in b_button_exclude_loose:
							rule = access & Has(f"{BBUTTON}")
						else:
							if not world.options.b_button_logic:
								rule = access & Has(f"{BBUTTON}")
							else:
								rule = access

				world.multiworld.get_location(f"{level}: {rank}", player).access_rule = rule.resolve(world)

	# GOAL
	if world.options.goal_criteria <= 1:
		if world.options.goal_criteria == 0: # Goal criteria is levels
			goal_locations = levels.copy()
			needed = world.options.level_count.value

		else: # Goal criteria is remixes
			goal_locations = list(levels_dict["core"])
			needed = world.options.remix_count.value

		world.multiworld.completion_condition[player] = (
			lambda state: sum(
				state.can_reach_location(location_name, player)
				for location_name in goal_locations
			) >= needed
		)			

	else: # Goal criteria is albums
		goal_locations = [
			[*album_levels, remix]
			for remix, album_levels in levels_dict["core"].items()
		]
		needed = world.options.album_count.value

		world.multiworld.completion_condition[player] = (
			lambda state: sum(
				all(state.can_reach_location(location_name, player) for location_name in album)
				for album in goal_locations
			) >= needed
		)					