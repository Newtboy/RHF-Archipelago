import typing

from .locations import ALL_LOCATION_TABLE
from rule_builder.rules import True_, Has, HasAllCounts

from . import data
if (typing.TYPE_CHECKING): # {
	from . import RhythmHeavenFeverWorld


def set_rules(world: "RhythmHeavenFeverWorld"):
	player = world.player

	RANKS = ["OK...", "Superb!", "Perfect!"]
	ranks = RANKS[:world.options.ranksanity_max_cap.value]

	# SELECTED LEVELS
	selected_albums = list(data.levels_dict["core"].items())

	selected_levels = [
		level
		for remix, album_levels in selected_albums
		for level in [remix, *album_levels]
	]

	# LEVELSANITY
	if world.options.level_unlock_type.value:
		selected_levels = data.levels

		for index, level in enumerate(selected_levels):
			is_remix = level in data.levels_dict["core"]

			if index < 5:
				rule = True_()
			else:
				rule = Has(f"{level} Unlock")

			world.multiworld.get_location(
				level, player
			).access_rule = rule.resolve(world)

			if world.options.ranksanity.value and (not is_remix or world.options.ranksanity_use_remixes.value):
				for rank in ranks:
					world.multiworld.get_location(f"{level}: {rank}", player).access_rule = rule.resolve(world)

	# ALBUM PROGRESSION
	else:
		for album_index, (remix, album_levels) in enumerate(selected_albums):
			if album_index == 0:
				continue

			rule = HasAllCounts(
				{f"Album {album_index + 1}": 1}
			).resolve(world)

			for level in [remix, *album_levels]:
				world.multiworld.get_location(
					level, player
			).access_rule = rule

	# GOAL
	if world.options.goal_criteria <= 1:
		if world.options.goal_criteria == 0: # Goal criteria is levels
			goal_locations = data.levels.copy()
			needed = world.options.level_count.value

		else: # Goal criteria is remixes
			goal_locations = list(data.levels_dict["core"])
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
			for remix, album_levels in data.levels_dict["core"].items()
		]
		needed = world.options.album_count.value

		world.multiworld.completion_condition[player] = (
			lambda state: sum(
				all(state.can_reach_location(location_name, player) for location_name in album)
				for album in goal_locations
			) >= needed
		)					