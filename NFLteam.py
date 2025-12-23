class NFLteam:
    def __init__(self, name):
        self.name = name
        self.gamesPlayed = 0
        self.winPercent = 0
        self.winPercentDiv = 0
        self.record = '0-0'
        self.recordDiv = 0
        self.wins = 0
        self.losses = 0
        self.ties = 0

        self.currentRank = 32
        self.prevRank = 32
        self.sumRanks = 0
        self.currentRankHistory = []
        #########################################
        self.offenseRank = 32
        self.prevOffense = 32
        self.sumOffenseRanks = 0
        self.offenseRankHistory = []

        self.passingRank = 32
        self.prevPassing = 32
        self.sumPassingRanks = 0
        self.passingRankHistory = []

        self.rushingRank = 32
        self.prevRushing = 32
        self.sumRushingRanks = 0
        self.rushingRankHistory = []

        self.specialRank = 32
        self.prevSpecial = 32
        self.sumSpecialRanks = 0
        self.specialRankHistory = []
        #########################################
        self.defenseRank = 32
        self.prevDefense = 32
        self.sumDefenseRanks = 0
        self.defenseRankHistory = []

        self.passingDefenseRank = 32
        self.prevPassingDefense = 32
        self.sumPassingDefenseRanks = 0
        self.passingDefenseRankHistory = []

        self.rushingDefenseRank = 32
        self.prevRushingDefense = 32
        self.sumRushingDefenseRanks = 0
        self.rushingDefenseRankHistory = []

        self.specialDefenseRank = 32
        self.prevSpecialDefense = 32
        self.sumSpecialDefenseRanks = 0
        self.specialDefenseRankHistory = []
        #########################################
        self.opponents = list()
        self.oppoWinsPast = 0
        self.oppoLossesPast = 0
        self.oppoTiesPast = 0
        self.oppoWinPercentPast = 0
        self.oppoWinsFuture = 0
        self.oppoLossesFuture = 0
        self.oppoTiesFuture = 0
        self.oppoWinPercentFuture = 0
        self.oppoWinPercentTotal = 0

        # Not currently used
        #self.oppoRankPast = 0
        #self.oppoRankFuture = 0
        #self.oppoTotalRank = 0


    def __str__(self):
        return 'Record: ' + str(self.wins) + '-' + str(self.losses) + '-' + str(self.ties)
