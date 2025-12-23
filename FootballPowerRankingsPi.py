import os
import re
import time
import random
import requests
import platform
import matplotlib.pyplot as plt
from datetime import datetime
from timeit import default_timer as timer
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont
from Utils import *

YEAR = 2025
WEEK_ONE = datetime(YEAR, 9, 7) # Modify this date to when the Week 1 Sunday games start (Y/M/D)
RECORD_BIAS = 20
FOOTBALL_DIR = os.path.dirname(os.path.abspath(__file__))
WEEKS_IN_SEASON = 18


def main():
    recordKeeper = {} # Dict of all stats and team info indexed using the team's city/state

    currentWeek = getWeek(datetime.now(), weekOne=WEEK_ONE) # This week should always be the completion of the week on that Tuesday

    startTime = timer() # Start a timer for fun

    # Initialize the names of teams in the recordKeeper
    initTeams(recordKeeper)

    # Initialize the list of urls to use for stats
    statURLs, lenStatURLs = initStatURLs()
    #statURLs, lenStatURLs = initTestingURLS()

    print('NUMBER OF LENSTAT ', lenStatURLs)
    getStatRankings(recordKeeper, statURLs)

    # Add the opponents a team has played against to the NFLteam in order to determine opponents win%
    addOpponentsPlayed(recordKeeper)

    # Get rankings based on record and TODO division(?)record
    getTeamRecords(recordKeeper)

    # Add the opponents winning percentage to the team's info
    getOpponentRecords(recordKeeper)

    # Get a new value for the bias where the recordBias is a percent
    newBias = includeRecordBias(recordKeeper, lenStatURLs, currentWeek)

    # Sort amd set the overall team, offense, and defense ranks.  Get the sorted team ranks
    #sortedRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumRanks)
    sortedRanks = sortAllRanks(recordKeeper)

    # Read the previous week's rankings to determine ranking movement
    getPrevRankings(recordKeeper, currentWeek)

    # Display power rankings
    displayRankings(recordKeeper, lenStatURLs, newBias, currentWeek, sortedRanks)

    # Plot and save a graph of the team power rankings over the year
    plotRankings(recordKeeper, currentWeek)

    endTime = timer()
    print('{:.2f} {}'.format(endTime - startTime, 'seconds'))



    '''
    # Code block to get opponent rankings played
    
    #TODO make a function
    # Set the current ranks for all teams
    for i, team in enumerate(sortedRanks):
        recordKeeper[team].currentRank = i + 1


        # TODO new function
        # Get the ranks of the teams that a team has played, and the teams that they will play.
        # This is similar to the SOS

    for team in recordKeeper:
        #print(team)
        pastOppoRanks = 0
        futureOppoRanks = 0
        totalOppoRanks = 0
        ownGamesPlayed = recordKeeper[team].gamesPlayed

        for i, oppo in enumerate(recordKeeper[team].opponents):
            #print('\t', recordKeeper[oppo].currentRank, oppo)
            if i < ownGamesPlayed:
                pastOppoRanks += recordKeeper[oppo].currentRank
            else:
                futureOppoRanks += recordKeeper[oppo].currentRank

            totalOppoRanks = pastOppoRanks + futureOppoRanks

        #print('\tAVG past:', pastOppoRanks / ownGamesPlayed)
        #print('\tAVG future:', futureOppoRanks / (16 - ownGamesPlayed))
        #print('\tAVG total:', totalOppoRanks / 16)
        recordKeeper[team].oppoRankPast = pastOppoRanks / ownGamesPlayed
        # Prevent divide by 0 errors here at the end of the season (when games played = 16)
        if(ownGamesPlayed == 16):
            recordKeeper[team].oppoRankFuture = 0
        else:
            recordKeeper[team].oppoRankFuture = futureOppoRanks / (16 - ownGamesPlayed)
        recordKeeper[team].oppoRankTotal = totalOppoRanks / 16
    '''


    # TODO also try to do a matchup predicter where each stat ranking is stored, and then compared between next weeks matchup
    # EX Vikings vs Chiefs - do the Vikings rush for more yards (150?) than the Chiefs allow (100)?  Vikes 1 pt
    # Do the Chiefs pass for more yards (300?) than the Vikings allow (350)?  Chiefs 1 pt
    # This idea might not work to the fullest


def getStatRankings(recordKeeper, statURLs):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Getting Stat Rankings -------\n')

    valueList = []  # List used for adding values for rankings
    teamOrder = []  # List used for adding teams for rankings

    for specialtyStat in statURLs:

        for statURL in specialtyStat[0]:
            specialty = specialtyStat[1]

            url = 'https://www.teamrankings.com/nfl/stat/' + statURL
            page = requests.get(url)
            soup = BeautifulSoup(page.text, 'html.parser')

            # Print what stat is being collected
            print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t', statURL)

            ranks = soup.find_all('tr')
            ranks = ranks[1:]   # Remove the first <tr> since it is only info

            for entry in ranks:
                team = entry.find('td', {'class': 'text-left nowrap'}).text
                value = entry.find('td', {'class': 'text-right'}).text

                valueList.append(value)
                teamOrder.append(team)

            # If two or more teams have the same value for a stat, give both of them the higher rank instead of in order
            # If the current team's value is the same as the previous team's value, then use the rank of the first occurance
            #TODO turn valueList and teamOrder into a tuple?
            normalizeRanks(valueList, teamOrder, recordKeeper, specialty)
            valueList.clear()
            teamOrder.clear()

        print()

def normalizeRanks(valueList, teamOrder, recordKeeper, specialty=None):
    tempval = valueList[0]
    newRanks = list()
    newRanks.append(1)

    for r in range(1, 32):
        if valueList[r] == tempval:
            newRanks.append(newRanks[r - 1])
        else:
            newRanks.append(r + 1)
            tempval = valueList[r]

    for j, team in enumerate(teamOrder):
        if specialty == 'offense':
            recordKeeper[team].sumOffenseRanks += newRanks[j]           # 37 stats (70 total)
        elif specialty == 'rushing-offense':
            recordKeeper[team].sumRushingRanks += newRanks[j]           # 5 stats
            recordKeeper[team].sumOffenseRanks += (14/5) * newRanks[j]  # Make rushing stats equivalent to passing
        elif specialty == 'passing-offense':
            recordKeeper[team].sumPassingRanks += newRanks[j]           # 14 stats
            recordKeeper[team].sumOffenseRanks += newRanks[j]
        elif specialty == 'special-offense':
            recordKeeper[team].sumSpecialRanks += newRanks[j]           # 14 stats
            recordKeeper[team].sumOffenseRanks += (1/2) * newRanks[j]   # Make special stats half as valuable as pass/rush
        elif specialty == 'defense':
            recordKeeper[team].sumDefenseRanks += newRanks[j]           # 31 stats
        elif specialty == 'rushing-defense':
            recordKeeper[team].sumRushingDefenseRanks += newRanks[j]    # 5 stats
            recordKeeper[team].sumDefenseRanks += (14/5) * newRanks[j]  # Make rushing stats equivalent to passing
        elif specialty == 'passing-defense':
            recordKeeper[team].sumPassingDefenseRanks += newRanks[j]    # 14 stats
            recordKeeper[team].sumDefenseRanks += newRanks[j]
        elif specialty == 'special-defense':
            recordKeeper[team].sumSpecialDefenseRanks += newRanks[j]    # 14 stats
            recordKeeper[team].sumDefenseRanks += (1/2) * newRanks[j]   # Make special stats half as valuable as pass/rush

        if specialty == 'rushing-offense':
            recordKeeper[team].sumRanks += (14/5) * newRanks[j]         # Include the bias from above
        elif specialty == 'special-offense':
            recordKeeper[team].sumRanks += (1/2) * newRanks[j]          # Include the bias from above
        elif specialty == 'rushing-defense':
            recordKeeper[team].sumRanks += (14/5) * newRanks[j]         # Include the bias from above
        elif specialty == 'special-defense':
            recordKeeper[team].sumRanks += (1/2) * newRanks[j]          # Include the bias from above
        else:
            recordKeeper[team].sumRanks += newRanks[j]                  # All other stats will end up here including other stats like penalties

def addOpponentsPlayed(recordKeeper):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Adding Opponents Played -------\n')

    teamAlias = getTeamAlias() # Get aliases so Cardinals translates to Arizona to work with the recordKeeper


    # Grab the games for weeks 1-18 even if they haven't been played yet
    for week in range(1, WEEKS_IN_SEASON+1):
        url = 'https://www.cbssports.com/nfl/scoreboard/' + str(YEAR) + '/regular/' + str(week)
        page = requests.get(url)
        soup = BeautifulSoup(page.text, 'html.parser')

        games = soup.find_all('div', attrs={'id': re.compile('game')})
        print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\tWeek', week, 'games retrieved')

        for game in games:
            # Find any postponed games and if a game is postponed, don't add it
            # This hasn't been tested for football, but they shouldn't be postponed
            if game.find('div', attrs={'class': 'game-status postgame alert'}):
                print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\tPOSTPONED')
            else:
                #teams = game.find_all('a', attrs={'class': 'team'}) # Old version (2020 - 2021)
                teams = game.find_all('td', attrs={'class': 'team'})
                #scores = game.find_all('td', attrs={'class': 'total-score'})
                #records = game.find_all('span', attrs={'class': 'record'})
                #print(teams)
                # For whatever reason in 2022, the team's records were getting added to the .text get below.
                # So remove the record span for games that have occurred.
                try:
                    teams[0].span.extract()
                    teams[1].span.extract()
                except:
                    pass
                    
                #print(teams[0].text, '@', teams[1].text)
                #print(teams[0].text, scores[0].text, '@', teams[1].text, scores[1].text)

                # Translate Texans to Houston for example to work with the recordKeeper
                # Add opponents to the opponents list
                team0 = teamAlias[teams[0].text]
                team1 = teamAlias[teams[1].text]
                recordKeeper[team0].opponents.append(team1)
                recordKeeper[team1].opponents.append(team0)

#TODO split this function up a bit
def recordToPercent(teamDict, record):
    print(teamDict.name, record)
    winloss = record.split('-')
    win = int(float(winloss[0]))
    loss = int(float(winloss[1]))
    tie = 0

    if len(winloss) == 3:
        tie = int(winloss[2])

    total = win + loss + tie

    teamDict.wins = win
    teamDict.losses = loss
    teamDict.ties = tie

    teamDict.gamesPlayed = total

    if total == 0:
        return 0
    else:
        return (win + (0.5 * tie)) / total

def getTeamRecords(recordKeeper):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Getting Team Records -------\n')

    url = 'https://www.teamrankings.com/nfl/standings/'
    page = requests.get(url)
    soup = BeautifulSoup(page.text, 'html.parser')

    records = soup.find_all('tr')

    # Retrieve team records from the standings
    for i, entry in enumerate(records):
        # Every 5th entry with a <tr> tag only contains division info like 'NFC East', so ignore them
        if (i % 5) != 0:
            team = entry.find('a', {'href': re.compile('nfl/team')}).text
            standings = entry.find_all('td', {'class': 'text-right nowrap'})

            # Standings finds all lines with a <td> tag, but the 1st and 4th are record and divisional record (0 based)
            # In the 2019 version the record X-X was 1st, in the 2020 version it is the 0th
            # In 2023 it seems to be the 0th
            for i, s in enumerate(standings):
                #print('\t', i, s)
                if i == 1:
                    totalRecord = str(s.text)
                    recordKeeper[team].record = totalRecord
                    recordKeeper[team].winPercent = recordToPercent(recordKeeper[team], totalRecord)

                #if i == 4:
                #    divisionRecord = str(s.text)
                #    #recordKeeper[team].recordDiv = divisionRecord
                #    #recordKeeper[team].winPercentDiv = recordToPercent(recordKeeper[team], divisionRecord, 2)

def getOpponentRecords(recordKeeper):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Getting Opponent Records -------\n')

    for team in recordKeeper:
        #print(team)
        oppoWinsPast = 0
        oppoLossesPast = 0
        oppoTiesPast = 0
        oppoTotalPast = 0
        oppoWinsFuture = 0
        oppoLossesFuture = 0
        oppoTiesFuture = 0
        oppoTotalFuture = 0
        ownGamesPlayed = recordKeeper[team].gamesPlayed

        #print(team, ownGamesPlayed, 'games played')

        for i, oppo in enumerate(recordKeeper[team].opponents):
            if i < ownGamesPlayed:
                #print('\t' + oppo)
                oppoWinsPast += recordKeeper[oppo].wins
                oppoLossesPast += recordKeeper[oppo].losses
                oppoTiesPast += recordKeeper[oppo].ties
                #print('\t', str(oppoWinsPast), str(oppoLossesPast), str(oppoTiesPast))
            else:
                #print('\t' + oppo)
                oppoWinsFuture += recordKeeper[oppo].wins
                oppoLossesFuture += recordKeeper[oppo].losses
                oppoTiesFuture += recordKeeper[oppo].ties
                #print('\t', str(oppoWinsFuture), str(oppoLossesFuture), str(oppoTiesFuture))

        # Calculate the winning percentage for opponents played
        oppoTotalPast += oppoWinsPast + oppoLossesPast + oppoTiesPast
        oppoWinPercentPast = 0 if oppoTotalPast == 0 else (oppoWinsPast + (0.5 * oppoTiesPast)) / oppoTotalPast
        recordKeeper[team].oppoWinsPast = oppoWinsPast
        recordKeeper[team].oppoLossesPast = oppoLossesPast
        recordKeeper[team].oppoTiesPast = oppoTiesPast

        # Calculate the winning percentage for opponents yet to play
        oppoTotalFuture += oppoWinsFuture + oppoLossesFuture + oppoTiesFuture
        oppoWinPercentFuture = 0 if oppoTotalFuture == 0 else (oppoWinsFuture + (0.5 * oppoTiesFuture)) / oppoTotalFuture
        recordKeeper[team].oppoWinsFuture = oppoWinsFuture
        recordKeeper[team].oppoLossesFuture = oppoLossesFuture
        recordKeeper[team].oppoTiesFuture = oppoTiesFuture

        # Calculate the winning percentage for all opponent games played
        oppoTotalGames = oppoTotalPast + oppoTotalFuture
        oppoWinPercentTotal = (oppoWinsPast + oppoWinsFuture + 0.5 * (oppoTiesPast + oppoTiesFuture)) / oppoTotalGames

        recordKeeper[team].oppoWinPercentPast = oppoWinPercentPast
        recordKeeper[team].oppoWinPercentFuture = oppoWinPercentFuture
        recordKeeper[team].oppoWinPercentTotal = oppoWinPercentTotal

def includeRecordBias(recordKeeper, numStats, currentWeek):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Getting Record Bias -------')

    valueList = [] # List for values

    rankWinPercentage = sorted(recordKeeper, key=lambda team: recordKeeper[team].winPercent, reverse=True)

    # After a quarter of the way though the season, add in the record bias
    if currentWeek > 4:
        recordBias = RECORD_BIAS
    else:
        recordBias = 0
    # Try using record bias as a percent
    # This formula is 1-% / %.  This attempts to make a value that when added to the total sum produces the bias %
    # If I don't want a bias, don't add any more records to bias the rankings
    if recordBias == 0:
        newBiasAdder = 0
    else:
        newBiasAdder = int(round(numStats / ((1 - (recordBias / 100)) / (recordBias / 100))))

    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\tAdding record bias of', recordBias, '% by adding', newBiasAdder, 'new entries\n')

    for k in range(newBiasAdder):
        #valueList.clear()
        for t in rankWinPercentage:
            valueList.append(recordKeeper[t].winPercent)

        normalizeRanks(valueList, rankWinPercentage, recordKeeper)

    return newBiasAdder

def sortAllRanks(recordKeeper):
    # Sort the overall team, offense and defense rankings
    sortedRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumRanks)
    sortedOffenseRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumOffenseRanks)
    sortedRushingRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumRushingRanks)
    sortedPassingRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumPassingRanks)
    sortedSpecialRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumSpecialRanks)

    sortedDefenseRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumDefenseRanks)
    sortedRushingDefenseRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumRushingDefenseRanks)
    sortedPassingDefenseRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumPassingDefenseRanks)
    sortedSpecialDefenseRanks = sorted(recordKeeper, key=lambda team: recordKeeper[team].sumSpecialDefenseRanks)

    # Set the current ranks for all teams
    for i, team in enumerate(sortedRanks):
        recordKeeper[team].currentRank = i + 1

    for i, team in enumerate(sortedOffenseRanks):
        recordKeeper[team].offenseRank = i + 1
    for i, team in enumerate(sortedRushingRanks):
        recordKeeper[team].rushingRank = i + 1
    for i, team in enumerate(sortedPassingRanks):
        recordKeeper[team].passingRank = i + 1
    for i, team in enumerate(sortedSpecialRanks):
        recordKeeper[team].specialRank = i + 1

    for i, team in enumerate(sortedDefenseRanks):
        recordKeeper[team].defenseRank = i + 1
    for i, team in enumerate(sortedRushingDefenseRanks):
        recordKeeper[team].rushingDefenseRank = i + 1
    for i, team in enumerate(sortedPassingDefenseRanks):
        recordKeeper[team].passingDefenseRank = i + 1
    for i, team in enumerate(sortedSpecialDefenseRanks):
        recordKeeper[team].specialDefenseRank = i + 1

    return sortedRanks

def getPrevRankings(recordKeeper, currentWeek):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Getting Previous Rankings -------\n')

    prevFile = os.path.join(FOOTBALL_DIR, 'rankingSimple/' + str(YEAR) + '/Week' + str(currentWeek - 1).zfill(2) + '.txt')

    if os.path.exists(prevFile):
        prevRanks = open(prevFile).readlines()

        for ranking in prevRanks:
            rank = ranking.split(':')
            rkTotal = int(rank[0])
            tempTeam = rank[1].strip('\n')
            rkOffense = int(rank[2])
            rkOffensePassing = int(rank[3])
            rkOffenseRushing = int(rank[4])
            rkOffenseSpecial = int(rank[5])
            rkDefense = int(rank[6])
            rkDefensePassing = int(rank[7])
            rkDefenseRushing = int(rank[8])
            rkDefenseSpecial = int(rank[9])

            recordKeeper[tempTeam].prevRank = rkTotal
            recordKeeper[tempTeam].prevOffense = rkOffense
            recordKeeper[tempTeam].prevRushing = rkOffenseRushing
            recordKeeper[tempTeam].prevPassing = rkOffensePassing
            recordKeeper[tempTeam].prevSpecial = rkOffenseSpecial

            recordKeeper[tempTeam].prevDefense = rkDefense
            recordKeeper[tempTeam].prevRushingDefense = rkDefenseRushing
            recordKeeper[tempTeam].prevPassingDefense = rkDefensePassing
            recordKeeper[tempTeam].prevSpecialDefense = rkDefenseSpecial

def displayRankings(recordKeeper, lenStatURLs, newBias, currentWeek, sortedRanks):
    outNameSimple = os.path.join(FOOTBALL_DIR, 'rankingSimple/' + str(YEAR) + '/Week' + str(currentWeek).zfill(2) + '.txt')
    outFileSimple = open(outNameSimple, 'w')
    outNameFull = os.path.join(FOOTBALL_DIR, 'rankingFull/' + str(YEAR) + '/FullRanking' + str(currentWeek).zfill(2) + '.txt')
    outFileFull = open(outNameFull, 'w')

    displayWeek = currentWeek + 1 # The displayWeek is always looking to the next week, but the stats are in the currentWeek
    if displayWeek >= WEEKS_IN_SEASON+1:
        displayWeek = 'Wild Card'
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\tWeek ' + str(displayWeek) +' Statistical Power Rankings')
    outFileFull.write('Week ' + str(displayWeek) + ' Statistical Power Rankings\n')

    numStats = lenStatURLs + newBias

    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\tUsing', lenStatURLs + 1, 'stats with a', round(100 * newBias / numStats, 2), '% record bias')
    outFileFull.write('Using ' + str(lenStatURLs + 1) + ' stats with a ' + str(round(100 * newBias / numStats, 2)) + '% record bias\n')
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t Rank           Team           Record   Avg Rk | Offense  [Passing   Rushing   Special] |  Defense  [Passing   Rushing   Special] | Played SOS  Future SOS  Total SOS')
    outFileFull.write(' Rank           Team           Record   Avg Rk | Offense  [Passing   Rushing   Special] |  Defense  [Passing   Rushing   Special] | Played SOS  Future SOS  Total SOS\n')

    # Get each team's fun stats and rankings to display
    for i, team in enumerate(sortedRanks):
        curr = recordKeeper[team].currentRank
        name = recordKeeper[team].name
        record = recordKeeper[team].record

        pastSOS = recordKeeper[team].oppoWinPercentPast
        futureSOS = recordKeeper[team].oppoWinPercentFuture
        totalSOS = recordKeeper[team].oppoWinPercentTotal

        prevRank = int(recordKeeper[team].prevRank)
        sumRanks = recordKeeper[team].sumRanks
        averageRank = sumRanks/numStats
        diffRank = handleDiffRank(prevRank - curr)
        #####################################################################
        offenseRank = recordKeeper[team].offenseRank
        prevOffense = recordKeeper[team].prevOffense
        diffOffense = handleDiffRank(prevOffense - offenseRank)

        passingRank = recordKeeper[team].passingRank
        prevPassing = recordKeeper[team].prevPassing
        diffPassing = handleDiffRank(prevPassing - passingRank)

        rushingRank = recordKeeper[team].rushingRank
        prevRushing = recordKeeper[team].prevRushing
        diffRushing = handleDiffRank(prevRushing - rushingRank)

        specialRank = recordKeeper[team].specialRank
        prevSpecial = recordKeeper[team].prevSpecial
        diffSpecial = handleDiffRank(prevSpecial - specialRank)
        #####################################################################
        defenseRank = recordKeeper[team].defenseRank
        prevDefense = recordKeeper[team].prevDefense
        diffDefense = handleDiffRank(prevDefense - defenseRank)

        passingDefRank = recordKeeper[team].passingDefenseRank
        prevPassingDef = recordKeeper[team].prevPassingDefense
        diffPassingDef = handleDiffRank(prevPassingDef - passingDefRank)

        rushingDefRank = recordKeeper[team].rushingDefenseRank
        prevRushingDef = recordKeeper[team].prevRushingDefense
        diffRushingDef = handleDiffRank(prevRushingDef - rushingDefRank)

        specialDefRank = recordKeeper[team].specialDefenseRank
        prevSpecialDef = recordKeeper[team].prevSpecialDefense
        diffSpecialDef = handleDiffRank(prevSpecialDef - specialDefRank)

        # These fields are not currently used
        #pastRks = recordKeeper[team].oppoRankPast
        #futureRks = recordKeeper[team].oppoRankFuture
        #totalRks = recordKeeper[team].oppoRankTotal

        # Print every stat in a format relating to the header
        #TODO Maybe make a function to write and print in case this needs to change
        ranking = str(f'{curr:2d} {diffRank:5s} '
              f'{name:22s} {record:7s} {averageRank:5.2f}  |'
              f'{offenseRank:3d} {diffOffense:5s} '
              f'{passingRank:3d} {diffPassing:5s} '
              f'{rushingRank:3d} {diffRushing:5s} '
              f'{specialRank:3d} {diffSpecial:5s} |'
              f'{defenseRank:4d} {diffDefense:5s} '
              f'{passingDefRank:3d} {diffPassingDef:5s} '
              f'{rushingDefRank:3d} {diffRushingDef:5s} '
              f'{specialDefRank:3d} {diffSpecialDef:5s} |'
              f'{pastSOS:>8.3f} {futureSOS:11.3f} {totalSOS:11.3f}')

        print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t{ranking}')

        outFileFull.write(ranking + '\n')

        # Produce a file of the rankings to be used as a comparison of this week to last week
        #TODO maybe make this json format?
        output = str(curr) + ':' + str(team) + ':' + \
                 str(offenseRank) + ':' + str(passingRank) + ':' + str(rushingRank) + ':' + str(specialRank) + ':' +\
                 str(defenseRank) + ':' + str(passingDefRank) + ':' + str(rushingDefRank) + ':' + str(specialDefRank) + '\n'
        outFileSimple.write(output)

    outFileSimple.close()
    outFileFull.close()

    makeRankingsImage(recordKeeper, outNameFull, currentWeek)


def makeRankingsImage(recordKeeper, outNameFull, currentWeek):
    # TODO
    # Save the outFileFull as an image so I can easily share the rankings
    # https://gist.github.com/destan/5540702

    REPLACEMENT_CHARACTER = u'\uFFFD'
    NEWLINE_REPLACEMENT_STRING = ' ' + REPLACEMENT_CHARACTER + ' '

    if platform.system() == 'Linux':
        font = ImageFont.truetype(font='/home/pi/.font/consola.ttf', size=12)
    elif platform.system() == 'Windows':
        font = ImageFont.truetype(font='consola', size=12)
    else:
        font = ImageFont.truetype(font='consola', size=12) # I have no idea if this works for Mac

    with open(outNameFull, 'r') as f:
        text = f.read()
    text = text.replace('\n', NEWLINE_REPLACEMENT_STRING)

    lines = []
    line = u''

    for word in text.split(' '):
        if word == REPLACEMENT_CHARACTER:  # give a blank line
            lines.append(line[1:])  # slice the white space in the beginning of the line
            line = u''
            lines.append(u'')  # the blank line
        else:
            line += ' ' + word

    #if len(line) != 0:
    #    lines.append(line[1:])  # add the last line

    line_height = 7

    img = Image.new('RGBA', size=(1160, 500), color='#FFFFFF')
    draw = ImageDraw.Draw(img)


    #for team in recordKeeper:
    #    indicesLowFutureSOS.append(team.oppoWinPercentPast)
    #a = sorted(recordKeeper.items(), key=lambda x: x[1])
    sosPastTeams = sorted(recordKeeper, key=lambda team: recordKeeper[team].oppoWinPercentPast)
    sosPastTeamsLow = sosPastTeams[:5] # Five lowest SOS
    sosPastTeamsHigh = sosPastTeams[-5:] # Five highest SOS

    sosFutureTeams = sorted(recordKeeper, key=lambda team: recordKeeper[team].oppoWinPercentFuture)
    sosFutureTeamsLow = sosFutureTeams[:5] # Five lowest SOS
    sosFutureTeamsHigh = sosFutureTeams[-5:] # Five highest SOS

    sosTotalTeams = sorted(recordKeeper, key=lambda team: recordKeeper[team].oppoWinPercentTotal)
    sosTotalTeamsLow = sosTotalTeams[:5] # Five lowest SOS
    sosTotalTeamsHigh = sosTotalTeams[-5:] # Five highest SOS

    sosPastLow = []
    sosPastHigh = []
    sosFutureLow = []
    sosFutureHigh = []
    sosTotalLow = []
    sosTotalHigh = []

    for team in sosPastTeamsLow:
        sosPastLow.append('{:.3f}'.format(round(recordKeeper[team].oppoWinPercentPast, 3)))
    for team in sosPastTeamsHigh:
        sosPastHigh.append('{:.3f}'.format(round(recordKeeper[team].oppoWinPercentPast, 3)))
    for team in sosFutureTeamsLow:
        sosFutureLow.append('{:.3f}'.format(round(recordKeeper[team].oppoWinPercentFuture, 3)))
    for team in sosFutureTeamsHigh:
        sosFutureHigh.append('{:.3f}'.format(round(recordKeeper[team].oppoWinPercentFuture, 3)))
    for team in sosTotalTeamsLow:
        sosTotalLow.append('{:.3f}'.format(round(recordKeeper[team].oppoWinPercentTotal, 3)))
    for team in sosTotalTeamsHigh:
        sosTotalHigh.append('{:.3f}'.format(round(recordKeeper[team].oppoWinPercentTotal, 3)))

    y = 0
    for i, line in enumerate(lines):
        # Ignore the top three lines of the rankings which only contain info and alternating blank lines (3+3=6)
        if i >= 6 and len(line) != 0:
            highRankIter = re.finditer(r'\s[1-5]\s', line)
            lowRankIter = re.finditer(r'(2[8-9]|3[0-2])\s\(', line)

            sosPastLowIter = re.compile(r'\b(' + '|'.join(sosPastLow) + r')\b')
            sosPastHighIter = re.compile(r'\b(' + '|'.join(sosPastHigh) + r')\b')

            sosFutureLowIter = re.compile(r'\b(' + '|'.join(sosFutureLow) + r')\b')
            sosFutureHighIter = re.compile(r'\b(' + '|'.join(sosFutureHigh) + r')\b')

            sosTotalLowIter = re.compile(r'\b(' + '|'.join(sosTotalLow) + r')\b')
            sosTotalHighIter = re.compile(r'\b(' + '|'.join(sosTotalHigh) + r')\b')

            greenValues = []
            redValues = []
            # If the current week is <= 2, dont color the past strength of schedules, the variation is too low
            if currentWeek > 3:
                #TODO add comments
                indicesHigh = [match.start(0) for match in highRankIter]
                indicesHigh = [x+1 for x in indicesHigh]    # Get the actual position of the number and not the space
                indicesHigh = sorted(indicesHigh)

                indicesLow = [match.start(0) for match in lowRankIter]
                indicesLow += [x+1 for x in indicesLow]  # Get first digit of two digit number
                indicesLow = sorted(indicesLow)

                indicesLowPastSOS = [match.start(0) for match in sosPastLowIter.finditer(line)]
                indicesLowPastSOS = indicesLowPastSOS[:1] # Take a first occurrence
                indicesLowPastSOS = [x + (1*z) for x in indicesLowPastSOS for z in range(5)] # The length of a SOS is 5 characters
                indicesLowPastSOS = sorted(indicesLowPastSOS)

                indicesHighPastSOS = [match.start(0) for match in sosPastHighIter.finditer(line)]
                indicesHighPastSOS = indicesHighPastSOS[:1] # Take a first occurrence
                indicesHighPastSOS = [x + (1*z) for x in indicesHighPastSOS for z in range(5)] # The length of a SOS is 5 characters
                indicesHighPastSOS = sorted(indicesHighPastSOS)

                indicesLowFutureSOS = [match.start(0) for match in sosFutureLowIter.finditer(line)]
                indicesLowFutureSOS = indicesLowFutureSOS[:1] # Take a first occurrence
                indicesLowFutureSOS = [x + (1*z) for x in indicesLowFutureSOS for z in range(5)] # The length of a SOS is 5 characters
                indicesLowFutureSOS = sorted(indicesLowFutureSOS)

                indicesHighFutureSOS = [match.start(0) for match in sosFutureHighIter.finditer(line)]
                indicesHighFutureSOS = indicesHighFutureSOS[:1] # Take a first occurrence
                indicesHighFutureSOS = [x + (1*z) for x in indicesHighFutureSOS for z in range(5)] # The length of a SOS is 5 characters
                indicesHighFutureSOS = sorted(indicesHighFutureSOS)

                indicesLowTotalSOS = [match.start(0) for match in sosTotalLowIter.finditer(line)]
                indicesLowTotalSOS = indicesLowTotalSOS[-1:] # Take a last occurrence
                indicesLowTotalSOS = [x + (1*z) for x in indicesLowTotalSOS for z in range(5)] # The length of a SOS is 5 characters
                indicesLowTotalSOS = sorted(indicesLowTotalSOS)

                indicesHighTotalSOS = [match.start(0) for match in sosTotalHighIter.finditer(line)]
                indicesHighTotalSOS = indicesHighTotalSOS[-1:] # Take a last occurrence
                indicesHighTotalSOS = [x + (1*z) for x in indicesHighTotalSOS for z in range(5)] # The length of a SOS is 5 characters
                indicesHighTotalSOS = sorted(indicesHighTotalSOS)

                greenValues = (indicesHigh, indicesLowPastSOS, indicesLowFutureSOS, indicesLowTotalSOS)
                redValues = (indicesLow, indicesHighPastSOS, indicesHighFutureSOS, indicesHighTotalSOS)

            for j, letter in enumerate(line):
                # 7 is the line width
                # For every letter in the line, draw it by itself
                if [idx for idx in greenValues if j in idx]:
                    draw.text(xy=(7*j, y), text=letter, fill='#0DFF00', font=font)
                elif [idx for idx in redValues if j in idx]:
                    draw.text(xy=(7*j, y), text=letter, fill='#FF0000', font=font)
                else:
                    draw.text(xy=(7*j, y), text=letter, fill='#000000', font=font)
        else:
            draw.text(xy=(0, y), text=line, fill='#000000', font=font)

        y += line_height

    img.save(os.path.join(FOOTBALL_DIR, 'rankingFull/' + str(YEAR) + '/FullRanking' + str(currentWeek).zfill(2) + '.png'))


def handleDiffRank(diff):
    if diff >= 0:
        return '(+' + str(diff) + ')'
    else:
        return '(' + str(diff) + ')'

def plotRankings(recordKeeper, currentWeek):
    print(f'{datetime.now():%Y-%m-%d %H:%M:%S}\t-------- Plotting Rankings -------\n')

    dates = prepareWeeklyPlot(recordKeeper)

    fig, ax = plt.subplots()
    ax.set_ylim(33, 0)
    plt.title('Week ' + str(currentWeek) + ' ' + 'Statistical Power Rankings')
    ax.set_ylabel('Ranking')
    fig.set_size_inches(17, 13)

    # Plot a grid for easier reference
    plt.grid(which='both', axis='both', color='0.4', linewidth=0.5, linestyle='--')

    for team in recordKeeper:
        markerAlias = getMarkerAlias(team)

        # Override marker if the team is 'bad' to reduce clutter
        currentRank = recordKeeper[team].currentRank
        if currentRank <= 5:
            linewidth = 2
        elif 6 <= currentRank <= 10:
            linewidth = 1
        #elif 11 <= currentRank <= 15:
        #    linewidth = 1
        else:
            linewidth = 0.5

        teamRankings = recordKeeper[team].currentRankHistory

        label = recordKeeper[team].name

        ax.plot(dates, teamRankings, marker=markerAlias[0], markersize=14, linewidth=linewidth, label=label,
                color=markerAlias[1], markeredgecolor=markerAlias[2], markeredgewidth=1.5, markerfacecolor=markerAlias[3])

    #ax.axhline(y=1, xmin=0.0, xmax=1.0, color='0.4', linewidth=0.2, linestyle='--')

    plt.legend(loc='center left', bbox_to_anchor=(1, 0.5), labelspacing=1, handlelength=4)

    fig.savefig(os.path.join(FOOTBALL_DIR, 'powerRankings/' + str(YEAR) + '/PowerRankingWeek' + str(currentWeek) + '.png'), bbox_inches='tight')
    #plt.show()


def prepareWeeklyPlot(recordKeeper):
    rankingDir = os.path.join(FOOTBALL_DIR, 'rankingSimple/' + str(YEAR) + '/')
    dates = []

    for filename in sorted(os.listdir(rankingDir)):
        weekName = filename[:-4]
        weekNum = int(weekName[-2:])
        weekName = 'Week ' + str(weekNum)

        dates.append(weekName)

        with open(os.path.join(rankingDir, filename), 'r') as f:
            rankings = f.readlines()

            for ranking in rankings:
                rank = ranking.split(':')
                rkTotal = int(rank[0])
                team = rank[1].strip('\n')
                #rkOffense = int(rank[2])
                #rkDefense = int(rank[3])
                #TODO ADD IF I WANT

                #if dateTimeFormat.weekday() == 6: # Check if the last games played were on Sunday (for Monday rankings)
                recordKeeper[team].currentRankHistory.append(rkTotal)
                #    recordKeeper[team].offenseRankHistory.append(rkOffense)
                #    recordKeeper[team].defenseRankHistory.append(rkDefense)

    return dates


if __name__ == '__main__':
    main()

