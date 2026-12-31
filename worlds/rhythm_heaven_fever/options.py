from dataclasses import dataclass

from Options import Choice, Range, Toggle, DeathLink, DefaultOnToggle, OptionGroup, PerGameCommonOptions, OptionSet


class RequiredRank(Choice):
    """
    The rank required to receive a level's check.

    OK: Any passing rank will reward a check

    Superb: Better than OK, while still allowing a few misses
    """
    display_name = "Required Rank"
    option_ok = 0
    option_superb = 1
    default = 1

class Ranksanity(Toggle): # {
    """
    Enable or Disable Ranksanity.
    
    With Ranksanity enabled each completion rank will have its own check, adding up to 3 checks per level
    """
    display_name = "Ranksanity"
    default = Toggle.option_false

class RanksanityUseRemixes(Toggle): # {
    """
    Enable or Disable Ranksanity for Remix levels.

    If disabled, Remix levels will only have their base check added to the pool.
    """
    display_name = "Remixes in ranksanity?"
    default = Toggle.option_false

class RanksanityMaxCap(Choice): # {
    """
    The highest level to add Ranksanity checks for. All ranks below this value are also included.
    """
    display_name = "Ranksanity Cap"
    option_perfect = 3
    option_superb = 2
    option_ok = 1
    default = 2

class LevelUnlockType(Choice): # {
    """
    Choose method of unlocking levels.

    album: 10 Album items will be added to the pool that each unlock one full column of five levels.
    individual: 50 level items will be added to the pool that each unlock one individual level.
    """
    display_name="Level Unlock Type"
    option_album = 0
    option_individual = 1
    default = 0

class IncludeEndless(Toggle):
    """
    Adds endless games to the pool.
    Each endless game has a high score that must be reached to send a check.
    ***** NOT CURRENTLY IMPLEMENTED *****
    """
    display_name = "Include Endless"

class GoalCriteria(Choice):
    """
    Determines how to achieve the goal.

    levels: Require a certain number of any levels completed at the required rank.
    remixes: Require a certain number of remix levels completed at the required rank.
    albums: Require a certain number of full albums (columns) completed at the required rank. Minimum of 5, maximum of 10 (at 10 this is equivalent to 50 levels)
    """
    display_name = "Goal Criteria"
    option_levels = 0
    option_remixes = 1
    option_albums = 2
    default = 0

class LevelCount(Range):
    """
    Number of levels that must be cleared to goal. Minimum of 25, maximum of 50 (every level in the game)
    This option is ignored if Goal Criteria is set to anything other than levels.
    """
    display_name = "Level Count"
    range_start = 25
    range_end = 50
    default = 25 

class RemixCount(Range):
    """
    Number of remixes that must be cleared to goal. Minimum of 5, maximum of 10 (every remix in the game)
    This option is ignored if Goal Criteria is set to anything other than remixes.
    """
    display_name = "Remix Count"
    range_start = 5
    range_end = 10
    default = 5

class AlbumCount(Range):
    """
    Number of albums that must be cleared to goal. Minimum of 5, maximum of 10 (at 10 this is equivalent to 50 levels)
    This option is ignored if Goal Criteria is set to anything other than albums.
    """
    display_name = "Album Count"
    range_start = 5
    range_end = 10
    default = 5

class AlwaysPerfect(Toggle):
    """
    Makes 'Go for Perfect' campaign always active if you have set the Ranksanity cap to Perfect. This is HIGHLY RECOMMENDED if you have included Perfects.
    This option is ignored unless Ranksanity is ON with the cap set to Perfect.
    """  
    display_name = "Always Go for Perfect"
    default = Toggle.option_true  

class RandomStartingLevels(Toggle):
    """
    Determines levels that are available for free.

    True: You will start with a random album (if Level Unlock Type is album) or random levels (if Level Unlock Type is individual)
    False: You will start with the first 5 levels unlocked (Hole in One to Remix 1)
    """
    display_name = "Random Starting Levels"
    default = Toggle.option_false 

class RandomAlbumCount(Range):
    """
    If Random Starting Level is enabled, the number of random albums to start with.
    This setting is ignored if Random Starting Levels is off or if Level Unlock Mode is individual.
    """       
    display_name = "Random Album Count"
    range_start = 1
    range_end = 4
    default = 1

class RandomLevelCount(Range):
    """
    If Random Starting Level is enabled, the number of random levels to start with.
    This setting is ignored if Random Starting Levels is off or if Level Unlock Mode is albums.
    """    
    display_name = "Random Level Count"
    range_start = 2
    range_end = 20
    default = 5

class LockBButton(Toggle):
    """
    Determines whether or not to lock the B Button and add it as an item in the muiltiworld

    True: B Button is locked during levels and unlocked with the B Button multiworld item
    False: The B Button is always usable
    """
    display_name = "Lock B Button"
    default = Toggle.option_false

class BButtonLogic(Choice):
    display_name = "B Button Logic"
    """
    Deteermins logic with regards to locking the B button. This option is ignored if Lock B Button is off.
    
    Strict: Any level that uses the B button for any inputs will not be in logic if the B button has not been received
    Loose: Levels that us the B button that can achieve OKs have that rank included in logic.
    """
    display_name = "B Button Logic"
    option_strict = 0
    option_loose = 1
    default = 0    

rhythm_heaven_fever_option_groups = [
    OptionGroup("Core", [
        RequiredRank, GoalCriteria, LevelCount, RemixCount, AlbumCount, IncludeEndless, LockBButton, BButtonLogic
    ]),
    OptionGroup("Levels", [
        LevelUnlockType, RandomStartingLevels, RandomAlbumCount, RandomLevelCount
    ]),
    OptionGroup("Sanities", [
        Ranksanity, RanksanityMaxCap, RanksanityUseRemixes, AlwaysPerfect
    ])
]

@dataclass
class RhythmHeavenFeverOptions(PerGameCommonOptions):
    required_rank: RequiredRank
    goal_criteria: GoalCriteria
    level_count: LevelCount
    remix_count: RemixCount
    album_count: AlbumCount 
    include_endless: IncludeEndless 
    lock_b_button: LockBButton
    b_button_logic: BButtonLogic
    level_unlock_type: LevelUnlockType  
    random_starting_levels: RandomStartingLevels
    random_album_count: RandomAlbumCount
    random_level_count: RandomLevelCount
    ranksanity: Ranksanity
    ranksanity_max_cap: RanksanityMaxCap
    ranksanity_use_remixes: RanksanityUseRemixes
    always_perfect: AlwaysPerfect
