import re
import requests
from bs4 import BeautifulSoup
from NFLteam import NFLteam
from datetime import timedelta

def getTeamAlias():
    # Uses CBS Sports naming
    return {'49ers': 'San Francisco',
            'Bears': 'Chicago',
            'Bengals': 'Cincinnati',
            'Bills': 'Buffalo',
            'Broncos': 'Denver',
            'Browns': 'Cleveland',
            'Buccaneers': 'Tampa Bay',
            'Cardinals': 'Arizona',
            'Chargers': 'LA Chargers',
            'Chiefs': 'Kansas City',
            'Colts': 'Indianapolis',
            'Cowboys': 'Dallas',
            'Dolphins': 'Miami',
            'Eagles': 'Philadelphia',
            'Falcons': 'Atlanta',
            'Commanders': 'Washington',
            'Giants': 'NY Giants',
            'Jaguars': 'Jacksonville',
            'Jets': 'NY Jets',
            'Lions': 'Detroit',
            'Packers': 'Green Bay',
            'Panthers': 'Carolina',
            'Patriots': 'New England',
            'Raiders': 'Las Vegas',
            'Rams': 'LA Rams',
            'Ravens': 'Baltimore',
            'Saints': 'New Orleans',
            'Seahawks': 'Seattle',
            'Steelers': 'Pittsburgh',
            'Texans': 'Houston',
            'Titans': 'Tennessee',
            'Vikings': 'Minnesota' }

def getTeamAliasPFR():
    # Pro Football Reference uses full names
    return {'San Francisco 49ers': 'San Francisco',
            'Chicago Bears': 'Chicago',
            'Cincinnati Bengals': 'Cincinnati',
            'Buffalo Bills': 'Buffalo',
            'Denver Broncos': 'Denver',
            'Cleveland Browns': 'Cleveland',
            'Tampa Bay Buccaneers': 'Tampa Bay',
            'Arizona Cardinals': 'Arizona',
            'Los Angeles Chargers': 'LA Chargers',
            'San Diego Chargers': 'LA Chargers',
            'Kansas City Chiefs': 'Kansas City',
            'Indianapolis Colts': 'Indianapolis',
            'Dallas Cowboys': 'Dallas',
            'Miami Dolphins': 'Miami',
            'Philadelphia Eagles': 'Philadelphia',
            'Atlanta Falcons': 'Atlanta',
            'Washington Commanders': 'Washington',
            'New York Giants': 'NY Giants',
            'Jacksonville Jaguars': 'Jacksonville',
            'New York Jets': 'NY Jets',
            'Detroit Lions': 'Detroit',
            'Green Bay Packers': 'Green Bay',
            'Carolina Panthers': 'Carolina',
            'New England Patriots': 'New England',
            'Las Vegas Raiders': 'Las Vegas',
            'Oakland Raiders': 'Las Vegas',
            'Los Angeles Rams': 'LA Rams',
            'St. Louis Rams': 'LA Rams',
            'Baltimore Ravens': 'Baltimore',
            'New Orleans Saints': 'New Orleans',
            'Seattle Seahawks': 'Seattle',
            'Pittsburgh Steelers': 'Pittsburgh',
            'Houston Texans': 'Houston',
            'Tennessee Titans': 'Tennessee',
            'Minnesota Vikings': 'Minnesota' }


def getWeek(date, weekOne):
    # Hopefully the NFL will schedule games correctly between Thursdays if delays occur.
    # In normal cases, this script should be run on Tuesdays after the Monday games.

    rangeUpper = weekOne - timedelta(days=3) # rangeUpper is higher on a calendar meaning earlier in the year.
    rangeLower = weekOne + timedelta(days=3) # rangeLower is lower on a calendar meaning later in the year.

    for week in range(1,19):
        d = timedelta(days=7*(week-1))
        upperDate = rangeUpper + d
        lowerDate = rangeLower + d

        # Find what week we are currently in to get stats for that week
        if upperDate < date < lowerDate:
            return week

    return 0

def getSeasonEndDate(year):
    season_end_dates = {2003: "2003-12-30",
                        2004: "2005-01-04",
                        2005: "2006-01-03",
                        2006: "2007-01-02",
                        2007: "2008-01-01",
                        2008: "2008-12-30",
                        2009: "2010-01-05",
                        2010: "2011-01-04",
                        2011: "2012-01-03",
                        2012: "2013-01-01",
                        2013: "2013-12-31",
                        2014: "2014-12-30",
                        2015: "2016-01-05",
                        2016: "2017-01-03",
                        2017: "2018-01-02",
                        2018: "2019-01-01",
                        2019: "2019-12-31",
                        2020: "2021-01-07",
                        2021: "2022-01-05",
                        2022: "2023-01-0X",
                        2023: "2024-01-0X",
                        2024: "2025-01-0X",
                        2025: "2026-01-0X"}

    return season_end_dates[year]


def getMarkerAlias(team):
    # Form is marker, color, markeredgecolor, markerfacecolor
    # Marker shape is based on division
    if team == 'Arizona':
        return 's', '#ffb612', '#000000', '#97233f'
    elif team == 'Atlanta':
        return 'D', '#a5acaf', '#000000', '#a71930'
    elif team == 'Baltimore':
        return '^', '#9e7c0c', '#000000', '#241773'
    elif team == 'Buffalo':
        return '>', '#00274d', '#c60c30', '#00338d'
    elif team == 'Carolina':
        return 'D', '#bfc0bf', '#000000', '#0085ca'
    elif team == 'Chicago':
        return 'o', '#0b162a', '#0b162a', '#c83803'
    elif team == 'Cincinnati':
        return '^', '#fb4f14', '#fb4f14', '#000000'
    elif team == 'Cleveland':
        return '^', '#ff3c00', '#311d00', '#ff3c00'
    elif team == 'Dallas':
        return 'H', '#00338d', '#869397', '#002244'
    elif team == 'Denver':
        return '<', '#002244', '#002244', '#fb4f14'
    elif team == 'Detroit':
        return 'o', '#0076b6', '#b0b7bc', '#0076b6'
    elif team == 'Green Bay':
        return 'o', '#203731', '#ffb612', '#203731'
    elif team == 'Houston':
        return 'v', '#03202f', '#a71930', '#03202f'
    elif team == 'Indianapolis':
        return 'v', '#002c5f', '#a5acaf', '#002c5f'
    elif team == 'Jacksonville':
        return 'v', '#006778', '#000000', '#9f792c'
    elif team == 'Kansas City':
        return '<', '#e31837', '#ffb612', '#e31837'
    elif team == 'Las Vegas':
        return '<', '#a5acaf', '#000000', '#a5acaf'
    elif team == 'LA Chargers':
        return '<', '#002244', '#ffb612', '#0073cf'
    elif team == 'LA Rams':
        return 's', '#ffd100', '#ffa300', '#003594'
    elif team == 'Miami':
        return '>', '#005778', '#f26a24', '#008e97'
    elif team == 'Minnesota':
        return 'o', '#4f2683', '#ffc62f', '#4f2683'
    elif team == 'New England':
        return '>', '#b0b7bc', '#c60c30', '#002244'
    elif team == 'New Orleans':
        return 'D', '#d3bc8d', '#000000', '#d3bc8d'
    elif team == 'NY Giants':
        return 'H', '#a5acaf', '#a71930', '#0b2265'
    elif team == 'NY Jets':
        return '>', '#003f2d', '#003f2d', '#003f2d'
    elif team == 'Philadelphia':
        return 'H', '#a5acaf', '#000000', '#004c54'
    elif team == 'Pittsburgh':
        return '^', '#000000', '#000000', '#ffb612'
    elif team == 'San Francisco':
        return 's', '#aa0000', '#b3995d', '#aa0000'
    elif team == 'Seattle':
        return 's', '#69be28', '#002244', '#a5acaf'
    elif team == 'Tampa Bay':
        return 'D', '#ff7900', '#34302b', '#d50a0a'
    elif team == 'Tennessee':
        return 'v', '#c60c30', '#002244', '#4b92db'
    elif team == 'Washington':
        return 'H', '#773141', '#ffb612', '#773141'

def initTeams(recordKeeper):
    recordKeeper['Arizona'] = NFLteam('Arizona Cardinals')
    recordKeeper['Atlanta'] = NFLteam('Atlanta Falcons')
    recordKeeper['Baltimore'] = NFLteam('Baltimore Ravens')
    recordKeeper['Buffalo'] = NFLteam('Buffalo Bills')
    recordKeeper['Carolina'] = NFLteam('Carolina Panthers')
    recordKeeper['Chicago'] = NFLteam('Chicago Bears')
    recordKeeper['Cincinnati'] = NFLteam('Cincinnati Bengals')
    recordKeeper['Cleveland'] = NFLteam('Cleveland Browns')
    recordKeeper['Dallas'] = NFLteam('Dallas Cowboys')
    recordKeeper['Denver'] = NFLteam('Denver Broncos')
    recordKeeper['Detroit'] = NFLteam('Detroit Lions')
    recordKeeper['Green Bay'] = NFLteam('Green Bay Packers')
    recordKeeper['Houston'] = NFLteam('Houston Texans')
    recordKeeper['Indianapolis'] = NFLteam('Indianapolis Colts')
    recordKeeper['Jacksonville'] = NFLteam('Jacksonville Jaguars')
    recordKeeper['Kansas City'] = NFLteam('Kansas City Chiefs')
    recordKeeper['Las Vegas'] = NFLteam('Las Vegas Raiders')
    recordKeeper['LA Chargers'] = NFLteam('Los Angeles Chargers')
    recordKeeper['LA Rams'] = NFLteam('Los Angeles Rams')
    recordKeeper['Miami'] = NFLteam('Miami Dolphins')
    recordKeeper['Minnesota'] = NFLteam('Minnesota Vikings')
    recordKeeper['New England'] = NFLteam('New England Patriots')
    recordKeeper['New Orleans'] = NFLteam('New Orleans Saints')
    recordKeeper['NY Giants'] = NFLteam('New York Giants')
    recordKeeper['NY Jets'] = NFLteam('New York Jets')
    recordKeeper['Philadelphia'] = NFLteam('Philadelphia Eagles')
    recordKeeper['Pittsburgh'] = NFLteam('Pittsburgh Steelers')
    recordKeeper['San Francisco'] = NFLteam('San Francisco 49ers')
    recordKeeper['Seattle'] = NFLteam('Seattle Seahawks')
    recordKeeper['Tampa Bay'] = NFLteam('Tampa Bay Buccaneers')
    recordKeeper['Tennessee'] = NFLteam('Tennessee Titans')
    recordKeeper['Washington'] = NFLteam('Washington Commanders')

def initTestingURLS():
    statURLs = ( ( ('points-per-game', 'yards-per-point'),                                              'offense'),
                 ( ('passing-yards-per-game', 'yards-per-pass-attempt'),                                'passing-offense'),
                 ( ('rushing-attempts-per-game', 'rushing-yards-per-game'),                             'rushing-offense'),
                 ( ('extra-points-made-per-game','points-per-field-goal-attempt'),                      'special-offense'),
                 ( ('opponent-points-per-game', 'opp-yards-per-point'),                                 'defense'),
                 ( ('opponent-rushing-attempts-per-game', 'opponent-rushing-yards-per-game'),           'passing-defense'),
                 ( ('opponent-rushing-attempts-per-game', 'opponent-rushing-yards-per-game'),           'rushing-defense'),
                 ( ('opponent-extra-points-made-per-game', 'opponent-points-per-field-goal-attempt',),  'special-defense'),
                 ( ('average-scoring-margin', 'yards-per-point-margin'),                                'other') )

    lenStatURLs = 18

    return (statURLs, lenStatURLs)

def initStatURLs():
    statURLs = ( (initOffenseURLs(),        'offense'),
                 (initPassingOffenseURLs(), 'passing-offense'),
                 (initRushingOffenseURLs(), 'rushing-offense'),
                 (initSpecialOffenseURLs(), 'special-offense'),
                 (initDefenseURLs(),        'defense'),
                 (initPassingDefenseURLs(), 'passing-defense'),
                 (initRushingDefenseURLs(), 'rushing-defense'),
                 (initSpecialDefenseURLs(), 'special-defense'),
                 (initOtherURLs(),          'other') )

    lenStatURLs = int(len(initOffenseURLs()) +
                      len(initPassingOffenseURLs()) +
                      len(initRushingOffenseURLs()) +
                      len(initSpecialOffenseURLs()) +
                      len(initDefenseURLs()) +
                      len(initPassingDefenseURLs()) +
                      len(initRushingDefenseURLs()) +
                      len(initSpecialDefenseURLs()) +
                      len(initOtherURLs()))

    return (statURLs, lenStatURLs)

def initStatURLsFull():
    statURLs = ( (initOffenseURLsFull(),        'offense'),
                 (initPassingOffenseURLsFull(), 'passing-offense'),
                 (initRushingOffenseURLsFull(), 'rushing-offense'),
                 (initSpecialOffenseURLsFull(), 'special-offense'),
                 (initDefenseURLsFull(),        'defense'),
                 (initPassingDefenseURLsFull(), 'passing-defense'),
                 (initRushingDefenseURLsFull(), 'rushing-defense'),
                 (initSpecialDefenseURLsFull(), 'special-defense'),
                 (initOtherURLsFull(),          'other') )

    lenStatURLs = int(len(initOffenseURLsFull()) +
                      len(initPassingOffenseURLsFull()) +
                      len(initRushingOffenseURLsFull()) +
                      len(initSpecialOffenseURLsFull()) +
                      len(initDefenseURLsFull()) +
                      len(initPassingDefenseURLsFull()) +
                      len(initRushingDefenseURLsFull()) +
                      len(initSpecialDefenseURLsFull()) +
                      len(initOtherURLsFull()))

    return (statURLs, lenStatURLs)

def initOffenseURLs():
    return (
        # Scoring Offense
        'points-per-game',
        'yards-per-point',
        'points-per-play',
        'touchdowns-per-game',
        'red-zone-scoring-attempts-per-game',
        'red-zone-scores-per-game',
        'red-zone-scoring-pct',
        #'two-point-conversion-attempts-per-game', # Not enough stat variation
        #'two-point-conversions-per-game', # Doesn't always occur often enough
        #'two-point-conversion-pct', # Doesn't always occur often enough
        'offensive-touchdowns-per-game',
        #'defensive-touchdowns-per-game', # Not enough stat variation. Listed under scoring offense, but a Defense stat
        # The 4 estimated point stats are not included here

        # Offense by Quarter
        '1st-quarter-points-per-game',
        '2nd-quarter-points-per-game',
        '3rd-quarter-points-per-game',
        '4th-quarter-points-per-game',
        #'overtime-points-per-game', # Doesn't always occur often enough
        '1st-half-points-per-game',
        '2nd-half-points-per-game',
        '1st-quarter-time-of-possession-share-pct',
        '2nd-quarter-time-of-possession-share-pct',
        '3rd-quarter-time-of-possession-share-pct',
        '4th-quarter-time-of-possession-share-pct',
        '1st-half-time-of-possession-share-pct',
        '2nd-half-time-of-possession-share-pct',

        # Total Offense
        'yards-per-game',
        'plays-per-game',
        'yards-per-play',
        'first-downs-per-game',
        'third-downs-per-game', # Not great, higher = more downs, but lower can also mean a better offense
        'third-down-conversions-per-game',
        #'fourth-downs-per-game', # Not great, more can mean more aggressive, but fewer can mean a better offense
        #'fourth-down-conversions-per-game', # Not great, more can mean more aggressive, but fewer can mean a better offense
        'average-time-of-possession-net-of-ot',
        #'time-of-possession-pct-net-of-ot', # Same ranking as above since using %
        'first-downs-per-play',
        'third-down-conversion-pct',
        'fourth-down-conversion-pct',

        # Turnovers
        'fumbles-per-game',
        'fumbles-lost-per-game',
        'fumbles-not-lost-per-game',
        'giveaways-per-game',
        'fumble-recovery-pct',
        'giveaway-fumble-recovery-pct',
        'opponent-takeaway-fumble-recovery-pct' # I think that this stat should belong here - it's confusing to think about
    )

def initRushingOffenseURLs():
    return (
        # Rushing Offense
        'rushing-attempts-per-game',
        'rushing-yards-per-game',
        'rushing-first-downs-per-game',
        'rushing-touchdowns-per-game',
        'yards-per-rush-attempt'
        # The 4 percentage stats not included here are in comparison to passing
    )

def initPassingOffenseURLs():
    return (
        # Passing Offense
        'pass-attempts-per-game',
        'completions-per-game',
        'incompletions-per-game',
        'completion-pct',
        'passing-yards-per-game',
        'yards-per-pass-attempt',
        'completion-pct',
        'passing-touchdowns-per-game',
        'qb-sacked-per-game',
        'qb-sacked-pct',
        'passing-first-downs-per-game',
        'average-team-passer-rating',
        # The 4 percentage stats not included here are in comparison to rushing

        # Turnovers
        'interceptions-thrown-per-game',
        'pass-intercepted-pct'
    )

def initSpecialOffenseURLs():
    return (
        # Scoring Offense
        'extra-point-attempts-per-game',
        'extra-points-made-per-game',
        'points-per-field-goal-attempt',
        'extra-point-conversion-pct',
        #'special-teams-touchdowns-per-game', # Not enough stat variation

        # Total Offense
        #'punts-per-play',  # Not enough stat variation
        'punts-per-offensive-score',

        # Special Teams Offense
        #'other-touchdowns-per-game', # Not enough stat variation
        'field-goal-attempts-per-game',
        'field-goals-made-per-game',
        #'field-goals-got-blocked-per-game', # Not enough stat variation
        #'punt-attempts-per-game', # Punting fewer times is usually better
        #'punts-got-blocked-per-game', # Not enough stat variation
        #'gross-punt-yards-per-game', # Punting fewer times is usually better
        #'net-punt-yards-per-game', # Punting fewer times is usually better
        'kickoffs-per-game',
        'touchbacks-per-game',
        'kickoff-touchback-pct',
        'field-goal-conversion-pct',
        #'field-goal-got-blocked-pct', # Not enough stat variation
        #'field-goal-conversion-pct-net-of-blocks', # The other conversion % is better
        #'punt-blocked-pct', # Not enough stat variation
        'net-yards-per-punt-attempt',
        'gross-yards-per-successful-punt',
        'net-yards-per-successful-punt'
    )

def initDefenseURLs():
    return (
        # Scoring Defense
        'opponent-points-per-game',
        'opp-yards-per-point',
        'opponent-points-per-play',
        'opponent-touchdowns-per-game',
        'opponent-red-zone-scoring-attempts-per-game',
        'opponent-red-zone-scores-per-game',
        'opponent-red-zone-scoring-pct',
        #'opponent-two-point-conversion-attempts-per-game', # Not enough stat variation
        #'opponent-two-point-conversions-per-game', # Doesn't always occur often enough
        #'opponent-two-point-conversion-pct', # Doesn't always occur often enough
        'opponent-offensive-touchdowns-per-game',
        #'opponent-defensive-touchdowns-per-game', # Not enough stat variation. Listed under scoring defense, but an offense stat (wonkyish)
        # The 4 estimated point stats are not included here

        # Defense by Quarter
        'opp-1st-quarter-points-per-game',
        'opp-2nd-quarter-points-per-game',
        'opp-3rd-quarter-points-per-game',
        'opp-4th-quarter-points-per-game',
        #'opp-overtime-points-per-game', # Doesn't always occur often enough
        'opponent-1st-half-points-per-game',
        'opponent-2nd-half-points-per-game',

        # Total Defense
        'opponent-yards-per-game',
        'opponent-plays-per-game',
        'opponent-yards-per-play',
        'opponent-first-downs-per-game',
        'opponent-third-downs-per-game',
        'opponent-third-down-conversions-per-game',
        #'opponent-fourth-downs-per-game', # Not great, more can mean more aggressive, but fewer can mean a better defense
        #'opponent-fourth-down-conversions-per-game', # Not great, more can mean more aggressive, but fewer can mean a better defense
        'opponent-average-time-of-possession-net-of-ot',
        #'opponent-time-of-possession-pct-net-of-ot', # Same ranking as above since using %
        'opponent-first-downs-per-play',
        'opponent-third-down-conversion-pct',
        'opponent-fourth-down-conversion-pct',

        # Turnovers
        'opponent-fumbles-per-game',
        'opponent-fumbles-lost-per-game',
        'opponent-fumbles-not-lost-per-game',
        'takeaways-per-game',
        'takeaway-fumble-recovery-pct',
        'opponent-fumble-recovery-pct',
        'opponent-giveaway-fumble-recovery-pct' # I think that this stat should belong here - it's confusing to think about
    )

def initRushingDefenseURLs():
    return (
        # Rushing Defense
        'opponent-rushing-attempts-per-game',
        'opponent-rushing-yards-per-game',
        'opponent-rushing-first-downs-per-game',
        'opponent-rushing-touchdowns-per-game',
        'opponent-yards-per-rush-attempt'
        # The 4 percentage stats not included here are in comparison to passing
    )

def initPassingDefenseURLs():
    return (
        # Passing Defense
        'opponent-pass-attempts-per-game',
        'opponent-completions-per-game',
        'opponent-incompletions-per-game',
        'opponent-completion-pct',
        'opponent-passing-yards-per-game',
        'opponent-yards-per-pass-attempt',
        'opponent-yards-per-completion',
        'opponent-passing-first-downs-per-game',
        'opponent-passing-touchdowns-per-game',
        'opponent-average-team-passer-rating',
        'sack-pct',
        'sacks-per-game',
        # The 4 percentage stats not included here are in comparison to rushing

        # Turnovers
        'interceptions-per-game',
        'interception-pct'
    )

def initSpecialDefenseURLs():
    return (
        # Scoring Offense
        'opponent-extra-point-attempts-per-game',
        'opponent-extra-points-made-per-game',
        'opponent-points-per-field-goal-attempt',
        'opponent-extra-point-conversion-pct',
        #'opponent-special-teams-touchdowns-per-game', # Not enough stat variation

        # Total Defense
        #'opponent-punts-per-play', # Not enough stat variation
        'opponent-punts-per-offensive-score',

        # Special Teams Defense
        #'opponent-other-touchdowns-per-game', # Not enough stat variation
        'opponent-field-goal-attempts-per-game',
        'opponent-field-goals-made-per-game',
        #'field-goals-blocked-per-game', # Not enough stat variation
        #'opponent-punt-attempts-per-game', # Punting fewer times is usually better
        #'punts-blocked-per-game', # Not enough stat variation
        #'opponent-gross-punt-yards-per-game', # Punting fewer times is usually better
        #'opponent-net-punt-yards-per-game', # Punting fewer times is usually better
        'opponent-kickoffs-per-game',
        'opponent-touchbacks-per-game',
        'opponent-kickoff-touchback-pct',
        'opponent-field-goal-conversion-pct',
        #'block-field-goal-pct', # Not enough stat variation
        #'opponent-field-goal-conversion-pct-net-of-blocks', # The other conversion % is better
        #'block-punt-pct', # Not enough stat variation
        'opponent-net-yards-per-punt-attempt',
        'opponent-gross-yards-per-successful-punt',
        'opponent-net-yards-per-successful-punt'
    )

def initOtherURLs():
    return (
        # Scoring Offense
        # Actually uses Offensive stat - Defensive stat
        'average-scoring-margin',
        'yards-per-point-margin',
        'points-per-play-margin',

        # Turnovers
        #'safeties-per-game', # Not enough stat variation
        'turnover-margin-per-game',
        #'opponent-safeties-per-game', # Not enough stat variation

        # Penalties
        'penalties-per-game',
        'penalty-yards-per-game',
        'penalty-first-downs-per-game',
        'opponent-penalties-per-game',
        'opponent-penalty-yards-per-game',
        'opponent-penalty-first-downs-per-game',
        'penalty-yards-per-penalty',
        #'penalties-per-play', # Not enough stat variation
        'opponent-penalty-yards-per-penalty',
        #'opponent-penalties-per-play' # Not enough stat variation
    )


# All stats below
def initOffenseURLsFull():
    return (
        # Scoring Offense
        'points-per-game',
        'yards-per-point',
        'points-per-play',
        'touchdowns-per-game',
        'red-zone-scoring-attempts-per-game',
        'red-zone-scores-per-game',
        'red-zone-scoring-pct',
        'two-point-conversion-attempts-per-game', # Not enough stat variation
        'two-point-conversions-per-game', # Doesn't always occur often enough
        'two-point-conversion-pct', # Doesn't always occur often enough
        'offensive-touchdowns-per-game',
        'defensive-touchdowns-per-game', # Not enough stat variation. Listed under scoring offense, but a Defense stat

        # The 4 estimated point stats
        'offensive-points-per-game',
        'defensive-points-per-game',
        'special-teams-points-per-game',
        'offensive-point-share-pct',

        # Offense by Quarter
        '1st-quarter-points-per-game',
        '2nd-quarter-points-per-game',
        '3rd-quarter-points-per-game',
        '4th-quarter-points-per-game',
        'overtime-points-per-game', # Doesn't always occur often enough
        '1st-half-points-per-game',
        '2nd-half-points-per-game',
        '1st-quarter-time-of-possession-share-pct',
        '2nd-quarter-time-of-possession-share-pct',
        '3rd-quarter-time-of-possession-share-pct',
        '4th-quarter-time-of-possession-share-pct',
        '1st-half-time-of-possession-share-pct',
        '2nd-half-time-of-possession-share-pct',

        # Total Offense
        'yards-per-game',
        'plays-per-game',
        'yards-per-play',
        'first-downs-per-game',
        'third-downs-per-game', # Not great, higher = more downs, but lower can also mean a better offense
        'third-down-conversions-per-game',
        'fourth-downs-per-game', # Not great, more can mean more aggressive, but fewer can mean a better offense
        'fourth-down-conversions-per-game', # Not great, more can mean more aggressive, but fewer can mean a better offense
        'average-time-of-possession-net-of-ot',
        'time-of-possession-pct-net-of-ot', # Same ranking as above since using %
        'first-downs-per-play',
        'third-down-conversion-pct',
        'fourth-down-conversion-pct',

        # Turnovers
        'fumbles-per-game',
        'fumbles-lost-per-game',
        'fumbles-not-lost-per-game',
        'giveaways-per-game',
        'fumble-recovery-pct',
        'giveaway-fumble-recovery-pct',
        'opponent-takeaway-fumble-recovery-pct' # I think that this stat should belong here - it's confusing to think about
    )

def initRushingOffenseURLsFull():
    return (
        # Rushing Offense
        'rushing-attempts-per-game',
        'rushing-yards-per-game',
        'rushing-first-downs-per-game',
        'rushing-touchdowns-per-game',
        'yards-per-rush-attempt',
        
        # The 4 percentage stats not included here are in comparison to passing
        'rushing-play-pct',
        'rushing-touchdown-pct',
        'rushing-first-down-pct',
        'rushing-yards-pct'
    )

def initPassingOffenseURLsFull():
    return (
        # Passing Offense
        'pass-attempts-per-game',
        'completions-per-game',
        'incompletions-per-game',
        'completion-pct',
        'passing-yards-per-game',
        'yards-per-pass-attempt',
        'completion-pct',
        'passing-touchdowns-per-game',
        'qb-sacked-per-game',
        'qb-sacked-pct',
        'passing-first-downs-per-game',
        'average-team-passer-rating',

        # The 4 percentage stats not included here are in comparison to rushing
        'passing-touchdown-pct',
        'passing-first-down-pct',
        'passing-play-pct',
        'passing-yards-pct',

        # Turnovers
        'interceptions-thrown-per-game',
        'pass-intercepted-pct'
    )

def initSpecialOffenseURLsFull():
    return (
        # Scoring Offense
        'extra-point-attempts-per-game',
        'extra-points-made-per-game',
        'points-per-field-goal-attempt',
        'extra-point-conversion-pct',
        'special-teams-touchdowns-per-game', # Not enough stat variation

        # Total Offense
        'punts-per-play',  # Not enough stat variation
        'punts-per-offensive-score',

        # Special Teams Offense
        'other-touchdowns-per-game', # Not enough stat variation
        'field-goal-attempts-per-game',
        'field-goals-made-per-game',
        'field-goals-got-blocked-per-game', # Not enough stat variation
        'punt-attempts-per-game', # Punting fewer times is usually better
        'punts-got-blocked-per-game', # Not enough stat variation
        'gross-punt-yards-per-game', # Punting fewer times is usually better
        'net-punt-yards-per-game', # Punting fewer times is usually better
        'kickoffs-per-game',
        'touchbacks-per-game',
        'kickoff-touchback-pct',
        'field-goal-conversion-pct',
        'field-goal-got-blocked-pct', # Not enough stat variation
        'field-goal-conversion-pct-net-of-blocks', # The other conversion % is better
        'punt-blocked-pct', # Not enough stat variation
        'net-yards-per-punt-attempt',
        'gross-yards-per-successful-punt',
        'net-yards-per-successful-punt'
    )

def initDefenseURLsFull():
    return (
        # Scoring Defense
        'opponent-points-per-game',
        'opp-yards-per-point',
        'opponent-points-per-play',
        'opponent-touchdowns-per-game',
        'opponent-red-zone-scoring-attempts-per-game',
        'opponent-red-zone-scores-per-game',
        'opponent-red-zone-scoring-pct',
        'opponent-two-point-conversion-attempts-per-game', # Not enough stat variation
        'opponent-two-point-conversions-per-game', # Doesn't always occur often enough
        'opponent-two-point-conversion-pct', # Doesn't always occur often enough
        'opponent-offensive-touchdowns-per-game',
        'opponent-defensive-touchdowns-per-game', # Not enough stat variation. Listed under scoring defense, but an offense stat (wonkyish)

        # The 4 estimated point stats
        'opponent-offensive-points-per-game',
        'opponent-defensive-points-per-game',
        'opponent-special-teams-points-per-game',
        'opponent-offensive-point-share-pct',

        # Defense by Quarter
        'opp-1st-quarter-points-per-game',
        'opp-2nd-quarter-points-per-game',
        'opp-3rd-quarter-points-per-game',
        'opp-4th-quarter-points-per-game',
        'opp-overtime-points-per-game', # Doesn't always occur often enough
        'opponent-1st-half-points-per-game',
        'opponent-2nd-half-points-per-game',

        # Total Defense
        'opponent-yards-per-game',
        'opponent-plays-per-game',
        'opponent-yards-per-play',
        'opponent-first-downs-per-game',
        'opponent-third-downs-per-game',
        'opponent-third-down-conversions-per-game',
        'opponent-fourth-downs-per-game', # Not great, more can mean more aggressive, but fewer can mean a better defense
        'opponent-fourth-down-conversions-per-game', # Not great, more can mean more aggressive, but fewer can mean a better defense
        'opponent-average-time-of-possession-net-of-ot',
        'opponent-time-of-possession-pct-net-of-ot', # Same ranking as above since using %
        'opponent-first-downs-per-play',
        'opponent-third-down-conversion-pct',
        'opponent-fourth-down-conversion-pct',

        # Turnovers
        'opponent-fumbles-per-game',
        'opponent-fumbles-lost-per-game',
        'opponent-fumbles-not-lost-per-game',
        'takeaways-per-game',
        'takeaway-fumble-recovery-pct',
        'opponent-fumble-recovery-pct',
        'opponent-giveaway-fumble-recovery-pct' # I think that this stat should belong here - it's confusing to think about
    )

def initRushingDefenseURLsFull():
    return (
        # Rushing Defense
        'opponent-rushing-attempts-per-game',
        'opponent-rushing-yards-per-game',
        'opponent-rushing-first-downs-per-game',
        'opponent-rushing-touchdowns-per-game',
        'opponent-yards-per-rush-attempt',
        
        # The 4 percentage stats not included here are in comparison to passing
        'opponent-rushing-play-pct',
        'opponent-rushing-touchdown-pct',
        'opponent-rushing-first-down-pct',
        'opponent-rushing-yards-pct'
    )

def initPassingDefenseURLsFull():
    return (
        # Passing Defense
        'opponent-pass-attempts-per-game',
        'opponent-completions-per-game',
        'opponent-incompletions-per-game',
        'opponent-completion-pct',
        'opponent-passing-yards-per-game',
        'opponent-yards-per-pass-attempt',
        'opponent-yards-per-completion',
        'opponent-passing-first-downs-per-game',
        'opponent-passing-touchdowns-per-game',
        'opponent-average-team-passer-rating',
        'sack-pct',
        'sacks-per-game',

        # The 4 percentage stats not included here are in comparison to rushing
        'opponent-passing-touchdown-pct',
        'opponent-passing-play-pct',
        'opponent-passing-yards-pct',
        'opponent-passing-first-down-pct',

        # Turnovers
        'interceptions-per-game',
        'interception-pct'
    )

def initSpecialDefenseURLsFull():
    return (
        # Scoring Offense
        'opponent-extra-point-attempts-per-game',
        'opponent-extra-points-made-per-game',
        'opponent-points-per-field-goal-attempt',
        'opponent-extra-point-conversion-pct',
        'opponent-special-teams-touchdowns-per-game', # Not enough stat variation

        # Total Defense
        'opponent-punts-per-play', # Not enough stat variation
        'opponent-punts-per-offensive-score',

        # Special Teams Defense
        'opponent-other-touchdowns-per-game', # Not enough stat variation
        'opponent-field-goal-attempts-per-game',
        'opponent-field-goals-made-per-game',
        'field-goals-blocked-per-game', # Not enough stat variation
        'opponent-punt-attempts-per-game', # Punting fewer times is usually better
        'punts-blocked-per-game', # Not enough stat variation
        'opponent-gross-punt-yards-per-game', # Punting fewer times is usually better
        'opponent-net-punt-yards-per-game', # Punting fewer times is usually better
        'opponent-kickoffs-per-game',
        'opponent-touchbacks-per-game',
        'opponent-kickoff-touchback-pct',
        'opponent-field-goal-conversion-pct',
        'block-field-goal-pct', # Not enough stat variation
        'opponent-field-goal-conversion-pct-net-of-blocks', # The other conversion % is better
        'block-punt-pct', # Not enough stat variation
        'opponent-net-yards-per-punt-attempt',
        'opponent-gross-yards-per-successful-punt',
        'opponent-net-yards-per-successful-punt'
    )

def initOtherURLsFull():
    return (
        # Scoring Offense
        # Actually uses Offensive stat - Defensive stat
        'average-scoring-margin',
        'yards-per-point-margin',
        'points-per-play-margin',

        # Turnovers
        'safeties-per-game', # Not enough stat variation
        'turnover-margin-per-game',
        'opponent-safeties-per-game', # Not enough stat variation

        # Penalties
        'penalties-per-game',
        'penalty-yards-per-game',
        'penalty-first-downs-per-game',
        'opponent-penalties-per-game',
        'opponent-penalty-yards-per-game',
        'opponent-penalty-first-downs-per-game',
        'penalty-yards-per-penalty',
        'penalties-per-play', # Not enough stat variation
        'opponent-penalty-yards-per-penalty',
        'opponent-penalties-per-play' # Not enough stat variation
    )
