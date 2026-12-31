import dolphin_memory_engine as dme

from ..data import levels_dict
from .RHFEnums import Region

"""
For more information about addresses I've found this as a good resource:

https://retroachievements.org/codenotes.php?g=34615

You need to be logged in or else it shows nothing.
"""

class Address: # {
	slot_starts_us = [
		0x906692FC,
		0x9066957C,
		0x906697FC,
		0x90669A7C
	]

	slot_starts_jp = [
		0x9066A79C,
		0x9066AA1C,
		0x9066AC9C,
		0x9066AF1C
	]

	slot_starts_eu = [
		0x9066936C,
		0x906695EC,
		0x9066986C,
		0x90669AEC
	]

	slot_starts_kr = [
		0x9066119C,
		0x9066141C,
		0x9066169C,
		0x9066191C
	]

	def __init__(self, slotNum=-1):
		self.slot = slotNum
		self.slot_starts = []
		self.levels = []

		self.regionIndicator = 0x80000003

		self.region = int.from_bytes(dme.read_bytes(self.regionIndicator, 1), byteorder="big", signed=False)

		match self.region:
			case Region.US:
				self.slot_starts = self.slot_starts_us
				print("[RHF Memory] Detected US region")
			case Region.JP:
				self.slot_starts = self.slot_starts_jp
				print("[RHF Memory] Detected JP region")
			case Region.EU:
				self.slot_starts = self.slot_starts_eu
				print("[RHF Memory] Detected EU region")
			case Region.KR:
				self.slot_starts = self.slot_starts_kr
				print("[RHF Memory] Detected KR region")				

		for remix in levels_dict["core"]: # {
			for level in levels_dict["core"][remix]: # {
				self.levels.append(level)
			# }
			self.levels.append(remix)

		startAddr = self.slot_starts[self.slot]

		self.colCountAddr = startAddr + 0x09
		self.extraRowAddr = startAddr + 0x3d
		self.lastPlayedLevelAddr = startAddr + 0x0a

		self.levelStatusDictToAddri: dict[str,int] = {
			levelName: startAddr + i
			for levelName, i in zip(self.levels, range(0x0b, 0x3d)) #3d not 3c because it's [,) FUCKING PIECE OF SHIT
		}

		self.loadLeftmostColAddr = startAddr + 0x3d
		self.levelPointsAddri = [startAddr + i for i in range(0x3e, 0xa1)]

		self.gameRecalculateTellerAddr = startAddr + 0xa2
		self.mayBeStatusOfPreviousLevelAddr = startAddr + 0xa3
		self.pointsMultAddr = startAddr + 0xa4

		self.wakeupCallerPointsAddr = startAddr + 0xec
		self.muchMonkPointsAddr = startAddr + 0xf0
		self.ladyCupidPointsAddr = startAddr + 0xf4
		self.mrUpbeatPointsAddr = startAddr + 0xf8
		self.endlessRemixPointsAddr = startAddr + 0xfc

		self.profileTypeAddr = startAddr + 0x250
		self.firstTimeInCafeAddr = startAddr + 0x251
		self.baristaCongratulatesPerfectCampaignDoneAddr = startAddr + 0x252
		self.firstTimeInDualPlayAddr = startAddr + 0x253
		self.englishOrSpanishVoiceAddr = startAddr + 0x254

		self.activeSlot = self.slot_starts[0] + 0x1440

		self.currentPerfectLevel = startAddr + 0xA7	

		match self.region:
			case Region.US:		
				self.perfectCampaignActive = 0x803201B8
				self.resultsScreenRankAwarded = 0x9060a1d5
			case Region.JP:
				self.perfectCampaignActive = 0x803276f8
				self.resultsScreenRankAwarded = 0x9060b775
			case Region.EU:
				self.perfectCampaignActive = 0x80321858
				self.resultsScreenRankAwarded = 0x9060a235
			case _:
				self.perfectCampaignActive = 0x8031C018
				self.resultsScreenRankAwarded = 0x90602075

		self.minigameActive = self.resultsScreenRankAwarded + 0x5EAD8
		
		self.sceneTitlePointer = 0x90000864
		self.sceneTitlePointerOffsets = [0x00, 0x00, 0x00, 0x06]

		self.patchStart = 0x80002F3C
		self.bButtonFlag = 0x80002FFF
		self.refreshFlag = 0x80002FFE

	def set_slot(self, slotNum):
		self.__init__(slotNum)