from ..data import levels_dict

class Address: # {
	slot_starts = [
		0x906692FC,
		0x9066957C,
		0x906697FC,
		0x90669A7C
	]

	def __init__(self, slotNum=-1):
		self.slot = slotNum
		self.levels = []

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

		self.activeSlot = 0x9066a73c
		self.perfectCampaignActive = 0x803201B8
		self.currentPerfectLevel = startAddr + 0xA7
		self.resultsScreenRankAwarded = 0x9060a1d5
		self.sceneTitlePointer = 0x90000864
		self.sceneTitlePointerOffsets = [0x00, 0x00, 0x00, 0x06]

	def set_slot(self, slotNum):
		self.__init__(slotNum)