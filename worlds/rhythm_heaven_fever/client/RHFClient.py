import sys

import CommonClient
import dolphin_memory_engine as dme

import worlds.rhythm_heaven_fever
from worlds.rhythm_heaven_fever.client.RHFEnums import LevelCompletion, LevelState
from worlds.rhythm_heaven_fever.client.RHFMemory import (
	RHFMemoryEditor,
	RHFMemory,
)
from worlds.rhythm_heaven_fever.locations import (
	BASE_LEVEL_IDS,
	RANKSANITY_LOCATION_IDS
)
from worlds.rhythm_heaven_fever.items import (
	CONTROL_ITEM_IDS
)
from worlds.rhythm_heaven_fever.data import (
	BBUTTON
)


class RHFClient(CommonClient.CommonContext):
	game = "Rhythm Heaven Fever"
	items_handling = 0b111

	def __init__(self, server_address, password):
		super().__init__(server_address, password)

		self.memory_editor = None
		self.game_memory = None
		self.game_watcher_task = None

		self.goal_sent = False
		self.current_scene = None
		self.prior_scene = None
		self.awaiting_result = True
		self.active_slot = None		

		self.sent_locations = set()

	def make_gui(self):
		ui = super().make_gui()
		ui.base_title = "Archipelago Rhythm Heaven Fever Client"
		return ui		

	async def server_auth(self, password_requested=False):
		await super().server_auth(password_requested)

		if not self.hook():
			raise ConnectionResetError(
				"Make sure Dolphin is running with Rhythm Heaven Fever loaded."
			)

		await self.get_username()
		await self.send_connect()

	async def connection_closed(self):
		if self.game_watcher_task is not None:
			self.game_watcher_task.cancel()
			self.game_watcher_task = None
		dme.un_hook()
		self.reset_session()
		await super().connection_closed()		

	def hook(self):
		dme.un_hook()
		dme.hook()

		if dme.is_hooked():
			try:
				if dme.read_bytes(0x80000000, 3) == b"SOM":
					return True
			except RuntimeError:
				pass

		dme.un_hook()
		return False		

	def reset_session(self):
		self.active_slot = None
		self.slot_watcher_set = False
		self.memory_editor = None
		self.game_memory = RHFMemory(self)
		self.current_scene = None
		self.prior_scene = None
		self.awaiting_result = True		

	def initialize_level_access(self):
		reached_start = False

		received = {
			self.item_names.lookup_in_game(network_item.item)
			for network_item in self.items_received
		}

		states = self.get_storage()		

		for i, level in enumerate(worlds.rhythm_heaven_fever.levels):
			if self.memory_editor.getLevelState(level) == 0x00:
				self.memory_editor.lockLevel(level)

			if self.levelUnlockType:
				check = f"{level} Unlock"
			else:
				check = f"Album {i // 5 + 1}"
				
			if check in received:
				current_state = self.memory_editor.getLevelState(level)

				if current_state < LevelState.UNCLEARED:
					self.memory_editor.unlockLevel(level)
					current_state = LevelState.UNCLEARED

				self.game_memory.level_state[level]["ap_received"] = True

				if states[level]  >= current_state:
					self.memory_editor.setLevelState(level, states[level])				

				# Set last played level, otherwise cursor gets loud and angry trying to hover a locked level when loading in from title screen
				if not reached_start:
					self.memory_editor.setLastPlayedLevel(i)
					reached_start = True
			else:
				self.memory_editor.setLevelState(level, LevelCompletion.NOTRECEIVED)

		print("[RHF] Level access initialized.")

	def get_storage(self):
		return self.stored_data.get(f"rhf_{self.team}_{self.slot}")

	async def update_storage(self, states: dict[str, LevelCompletion] = {}, init = False):
		if init:
			for level in worlds.rhythm_heaven_fever.levels:
				states[level] = LevelCompletion.NOTRECEIVED

		await self.send_msgs([{
			"cmd": "Set",
			"key": f"rhf_{self.team}_{self.slot}",
			"default": {},
			"want_reply": False,
			"operations": [{
				"operation": "update",
           		"value": {level: int(state) for level, state in states.items()}
			}]
		}])

	async def force_disconnect(self, message, color="orange", infoMessage=None):
			self.ui.print_json([{"type": "color", "color": color, "text": message}])
			if infoMessage != None:
				CommonClient.logger.info(infoMessage)
			dme.un_hook()
			self.game_watcher_task = None
			await self.disconnect()
			return		

	async def game_watcher(self):					
		print("[RHF Watcher] Started.")

		if self.game_memory == None:
			self.game_memory = RHFMemory(self)

		if self.memory_editor == None:
			self.memory_editor = RHFMemoryEditor()

		# Check that the patch was applied
		if not self.memory_editor.checkPatchApplied():
			message = "Archipelago patch not applied. Fully stop emulation and reload the game to continue."
			infoMessage = "Disconnecting due to missing patch..."
			await self.force_disconnect(message, infoMessage=infoMessage)

		self.setup_perfects = True if self.alwaysPerfect == True and self.ranksanityCap == 3 else False
		self.current_perfect = None

		while True:
			try: # {
				if not dme.is_hooked() or dme.read_bytes(0x80000000, 3) != b"SOM":
					raise ConnectionResetError("Dolphin disconnected.")

				# Set up storage
				if f"rhf_{self.team}_{self.slot}" not in self.stored_data:
					await asyncio.sleep(0.1)
					continue

				if self.get_storage() == None:
					await self.update_storage(init = True)	

				# Scene data
				scene = self.memory_editor.getCurrentScene()

				if self.current_scene != scene: self.prior_scene = self.current_scene
				self.current_scene = scene

				# Listen for active slot
				await self.listen_for_slot()

				if self.active_slot == None:
					await asyncio.sleep(0.01)
					continue

				# Set up Perfect campaign if required
				await self.perfect_campaign()

				# Set B Button Flag
				await self.b_button_flag()

				# Handle results screen
				await self.results_screen()

				if self.current_scene == "Grad" and self.awaiting_result == True:
					await asyncio.sleep(0.1)
					continue

				# General checks
				await self.check_levels()
				await self.check_winCon()
				await self.lock_levels()
				# await self.check_other()
				await asyncio.sleep(1)
			# }
			except (ConnectionResetError, RuntimeError):
				CommonClient.logger.error(
					"Lost connection to the game."
				)
				dme.un_hook()
				self.game_watcher_task = None
				await self.disconnect(allow_autoreconnect=True)
				return
			except Exception: # {
				import traceback
				traceback.print_exc()
				sys.exit()

	async def listen_for_slot(self):
		if self.current_scene == None:
			return
		
		if self.active_slot == None:						
			if self.current_scene not in ["Titl", "Stra"]: # Connected after loading in
				message = "Connect the client at the title screen BEFORE you have loaded into a file."
				infoMessage = "Disconnecting due to mid-game load..."
				await self.force_disconnect(message, infoMessage=infoMessage)

				# memory_slot = self.memory_editor.getActiveSlot()			
				# self.memory_editor = RHFMemoryEditor(memory_slot)
				# self.active_slot = memory_slot
				# self.slot_watcher_set = True
				# self.memory_editor.show_all_cols()
				# self.initialize_level_access()

			else:
				if not self.slot_watcher_set:
					if self.memory_editor.getActiveSlot() != 4:
						self.memory_editor.setActiveSlot(0x04) # Set to unreachable slot so we always know when one is selected

					else:
						self.slot_watcher_set = True

				memory_slot = self.memory_editor.getActiveSlot()

				if memory_slot < 4:
					self.memory_editor = RHFMemoryEditor(memory_slot)					
					self.active_slot = memory_slot
					self.memory_editor.setProfileType(1) # Skip rhythm test
					self.memory_editor.show_all_cols()
					self.initialize_level_access()

		elif self.current_scene == "Titl" and self.prior_scene != "Stra": # Returned to title from game
			self.active_slot = None
			self.slot_watcher_set = False
			self.prior_scene = "Stra" # This is a bit hacky but it keeps a slightly longer load time from crashing, i.e. switching languages on EU

	async def perfect_campaign(self):
		if self.setup_perfects == True:
			if self.current_scene == "Prol":
				current_level = self.memory_editor.getLastPlayedLevel()

				is_remix = True if (current_level + 1) % 5 == 0 else False

				if current_level != self.current_perfect and ((is_remix and self.ranksanityRemixes) or not is_remix):
					previous_rank = self.game_memory.level_state[worlds.rhythm_heaven_fever.levels[current_level]]["highest_rank"]

					if previous_rank < LevelCompletion.PERFECT:
						self.memory_editor.activatePerfectCampaign()
						self.memory_editor.setCurrentPerfect(current_level + 5)

					self.current_perfect = current_level
			elif self.current_scene == "Game":
				self.current_perfect = None	

	async def results_screen(self):
		if self.current_scene == "Perf":
			await self.send_perfect()
		elif self.current_scene == "Grad" and self.awaiting_result == True:
			await self.handle_result()
		elif self.current_scene != "Grad":
			self.awaiting_result = True
			
	async def b_button_flag(self):
		if self.lockBButton:
			if not self.memory_editor.getMinigameActive():
				self.memory_editor.setBButtonFlag(0)
			elif not any(item.item == CONTROL_ITEM_IDS[BBUTTON] for item in self.items_received):
				self.memory_editor.setBButtonFlag(1)						

	async def check_winCon(self):
		if self.goal_sent:
			return

		required_rank = (LevelCompletion.OK if self.requiredRank == 0 else LevelCompletion.SUPERB)		

		if self.goalCriteria <= 1:
			if self.goalCriteria == 0: # Goal criteria is levels
				goal_checks = worlds.rhythm_heaven_fever.levels
				needed = self.levelCount

			else: # Goal criteria is remixes
				goal_checks = worlds.rhythm_heaven_fever.levels_dict["core"]
				needed = self.remixCount

			if sum(self.game_memory.level_state[name]["highest_rank"] >= required_rank for name in goal_checks) >= needed:
				self.goal_sent = True
								

		else: # Goal criteria is albums
			goal_checks = [
				[*album_levels, remix]
				for remix, album_levels in worlds.rhythm_heaven_fever.levels_dict["core"].items()
			]
			needed = self.albumCount

			if sum(all(self.game_memory.level_state[name]["highest_rank"] >= required_rank for name in album) for album in goal_checks) >= needed:
				self.goal_sent = True

		if self.goal_sent:
			await self.send_msgs([{"cmd": "StatusUpdate", "status": 30}])


	async def check_other(self):
		gameState = self.memory_editor.getLevelStatesFromGame()
		# TODO: Add checks/locations for rhythm games, endless, etc

	async def lock_levels(self):
		for level in worlds.rhythm_heaven_fever.levels: # {
			if (self.game_memory.level_state[level]["ap_received"] == False): # {
				self.memory_editor.lockLevel(level)

	async def send_perfect(self):
		current_level = self.memory_editor.getLastPlayedLevel()

		if self.game_memory.level_state[worlds.rhythm_heaven_fever.levels[current_level]]["highest_rank"] < LevelCompletion.PERFECT:
			self.memory_editor.setLevelState(worlds.rhythm_heaven_fever.levels[current_level], LevelCompletion.PERFECT)

	async def handle_result(self):
		current_level_id = self.memory_editor.getLastPlayedLevel()
		
		if self.current_perfect == current_level_id: # Failed perfect, reset current perfect
			self.current_perfect = None
			self.memory_editor.setCurrentPerfect(0xFF)

		result = self.memory_editor.getLevelResult()

		if 0x7b <= result <= 0x7d:
			current_level = worlds.rhythm_heaven_fever.levels[current_level_id]
			previous_rank = self.game_memory.level_state[current_level]["highest_rank"]

			match result:
				case 0x7b:
					status = LevelCompletion.SUPERB
				case 0x7c:
					status = LevelCompletion.OK
				case _:
					status = LevelCompletion.TRYAGAIN

			if status > previous_rank:
				self.memory_editor.setLevelState(current_level, status)

			self.awaiting_result = False

	async def check_levels(self):
		gameState = self.memory_editor.getLevelStatesFromGame()

		for i, level in enumerate(worlds.rhythm_heaven_fever.levels): # {
			if (level not in gameState or self.game_memory.level_state[level]["ap_received"] == False):
				continue

			achieved_rank = gameState[level]
			previous_rank = self.game_memory.level_state[level]["highest_rank"]

			if achieved_rank > previous_rank:
				self.game_memory.level_state[level]["highest_rank"] = achieved_rank
			else:
				achieved_rank = previous_rank

			if achieved_rank > self.get_storage()[level]:
				await self.update_storage({level: achieved_rank})

			required_rank = (
				LevelCompletion.OK
				if self.requiredRank == 0
				else LevelCompletion.SUPERB
			)

			if achieved_rank >= required_rank:
				await self.sendLevelCheck(level)

			if self.ranksanity:
				await self.check_ranksanity(level, achieved_rank)

	async def check_ranksanity(self, level: str, achieved_rank):
		for rank_name in self.ranks:

			rank_value = {
				"OK...": LevelCompletion.OK,
				"Superb!": LevelCompletion.SUPERB,
				"Perfect!": LevelCompletion.PERFECT,
			}[rank_name]

			if achieved_rank >= rank_value:
				await self.sendRanksanityCheck(
					level,
					rank_name
				)

	async def sendLevelCheck(self, name: str):
		location_id = BASE_LEVEL_IDS[name]

		if location_id in self.sent_locations:
			return

		await self.send_msgs([{
			"cmd": "LocationChecks",
			"locations": [location_id],
		}])

		self.sent_locations.add(location_id)

	async def sendRanksanityCheck(self, name: str, rank: str):
		location_name = f"{name}: {rank}"

		location_id = RANKSANITY_LOCATION_IDS[
			location_name
		]

		if location_id in self.sent_locations:
			return

		await self.send_msgs([{
			"cmd": "LocationChecks",
			"locations": [location_id],
		}])

		self.sent_locations.add(location_id)

	def on_package(self, cmd: str, args: dict):
		if not dme.is_hooked():
			raise ConnectionResetError(
				"Dolphin disconnected."
			)

		if cmd == "Connected":
			self.ranksanity = args["slot_data"]["Ranksanity"]
			self.ranksanityCap = args["slot_data"]["Ranksanity Cap"]
			self.ranksanityRemixes = args["slot_data"]["Ranksanity Use Remixes"]
			self.levelUnlockType = args["slot_data"]["Level Unlock Type"]
			self.requiredRank = args["slot_data"]["Required Rank"]
			self.useEndless = args["slot_data"]["Include Endless"]
			self.remixCount = args["slot_data"]["Remix Count"]
			self.goalCriteria = args["slot_data"]["Goal Criteria"]
			self.levelCount = args["slot_data"]["Level Count"]
			self.albumCount = args["slot_data"]["Album Count"]
			self.alwaysPerfect = args["slot_data"]["Always Go for Perfect"]
			self.lockBButton = args["slot_data"]["Lock B Button"]
			self.bButtonLogic = args["slot_data"]["B Button Logic"]

			self.sent_locations.clear()
			self.goal_sent = False				

			if self.game_watcher_task is not None:
				self.game_watcher_task.cancel()

			self.reset_session()
			self.game_watcher_task = asyncio.create_task(
				self.game_watcher()
			)

			self.set_notify(f"rhf_{self.team}_{self.slot}")

			RANKS = ["OK...", "Superb!", "Perfect!"]
			self.ranks = RANKS[:self.ranksanityCap]

		elif cmd == "ReceivedItems":
			for item in args["items"]:
				asyncio.create_task(
					self.handle_received_item(item)
				)

		super().on_package(cmd, args)

	async def handle_received_item(self, item):
		if self.game_memory is None:
			return

		if not self.levelUnlockType:
			for name, item_id in worlds.rhythm_heaven_fever.ALBUM_ITEM_IDS.items():
				if item.item == item_id:
					album = int(name.removeprefix("Album "))
					
					if self.active_slot == None: # For album precollects and albums received before loading a slot, we want to mark as received but not edit slot memory
						album_start = 5 * (album - 1)

						for level_name in worlds.rhythm_heaven_fever.levels[album_start:album_start + 5]:
							self.game_memory.level_state[level_name]["ap_received"] = True					

					else:
						self.memory_editor.unlockAlbum(album, self.game_memory)
						
						if self.current_scene == "Game":
							await self.memory_editor.requestRefresh()
					
					return
		else:
			for name, item_id in worlds.rhythm_heaven_fever.LEVEL_ITEM_IDS.items():
				if item.item == item_id:
					level_name = name.removesuffix(" Unlock")

					self.game_memory.level_state[level_name]["ap_received"] = True

					if self.active_slot != None:
						self.memory_editor.unlockLevel(level_name)

					return
				# }
		if (item in worlds.rhythm_heaven_fever.JUNK_ITEM_IDS): # {
			pass
		# }

# Client shit
import asyncio
from CommonClient import get_base_parser, server_loop, gui_enabled

def run_client(*launcher_args):
	parser = get_base_parser(
		description="Rhythm Heaven Fever Archipelago Client."
	)

	args = parser.parse_args(launcher_args)

	async def _run():
		ctx = RHFClient(
			args.connect,
			args.password
		)

		# Start the server loop in the background.
		ctx.server_task = asyncio.create_task(
			server_loop(ctx),
			name="ServerLoop"
		)

		# Start the Archipelago GUI.
		if gui_enabled:
			ctx.run_gui()

		# Start terminal input where available.
		ctx.run_cli()

		# Keep the event loop alive until the client exits.
		await ctx.exit_event.wait()

		await ctx.shutdown()

	asyncio.run(_run())


def main():
	run_client()


if __name__ == "__main__":
	main()