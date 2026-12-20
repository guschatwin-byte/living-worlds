import yaml, json
mx = dict(zip(range(0,32), [9.5,8.6,9.1,7.3,4.5,8.4,10.1,7.5,10.2,11.6,9.5,9.3,8.9,5.1,6.0,5.6,5.3,2.1,4.9,4.3,2.8,2.8,4.7,5.6,8.6,9.1,10.1,8.4,10.3,6.2,6.2,6.9]))
mn = dict(zip(range(0,32), [6.2,4.1,5.6,6.0,1.8,1.0,3.1,3.0,1.4,4.7,7.8,3.8,5.5,2.1,1.4,1.0,-0.1,-1.4,-0.1,-0.8,-4.9,-2.3,-2.0,-0.5,1.4,4.7,5.0,4.9,3.4,2.7,1.7,1.4]))
out = {}
def d(n): return "1926-12-31" if n == 0 else f"1927-01-{n:02d}"
W = "Central England, not London: the Met Office's long series of daily highest and lowest temperatures (degrees C). London ran a little warmer. No rain, fog or wind is in it."
for n in range(0, 32):
    out[f"spine.{d(n)}.weather"] = [{"max_c": mx[n], "min_c": mn[n]}, "approximate", "hadcet-daily", W if n == 0 else "As the line for 31 December."]

WJ, WU, FA, LG = "wikipedia-january-1927", "wikipedia-1927-uk", "wikipedia-fa-cup-1926-27", "league-tables-1926-27"
news = [  # (the day London's papers carry it, text, source, note)
 (1, "The British Broadcasting Company has become the British Broadcasting Corporation, under a Royal Charter, from today.", WU, "Happened 1 January; taken as in that morning's papers, since it was fixed beforehand (the builder's reading)."),
 (5, "A Chinese crowd has attacked the British concession at Hankow; three naval ratings were hurt.", "hansard-1927-03-02-hankow", "Happened 3 January (the Foreign Secretary's written answer of 2 March 1927, read as a search excerpt). Which day London's papers had it is the builder's guess."),
 (6, "Chinese crowds have entered the British concession at Hankow, and the British have been turned out of it.", "papers-past-hankow-1927", "A cable dated Hankow, 5 January, printed in the Taranaki Daily News of 6 January 1927; read as a search excerpt."),
 (7, "The United States has landed marines in Nicaragua to guard its embassy at Managua.", WJ, "Happened 5 January."),
 (8, "The first telephone call across the Atlantic was made yesterday, between New York and London.", WU, "Happened 7 January: the first telephone call across the Atlantic."),
 (11, "The Pope has forbidden Catholics to read the French royalist daily, the Action Francaise.", WJ, "Dated 10 January on the page."),
 (11, "A fire at a picture house in Montreal: seventy-eight children were killed in the crush to get out.", WJ, "Dated 10 January by the page reader; the builder believes the fire was on Sunday 9 January (not checked)."),
 (12, "President Coolidge has told Congress he is sending warships and some five thousand men towards Nicaragua and Mexico; eight hundred American marines are to go to China.", WJ, "Dated 11 January on the page."),
 (15, "A British steamer, the Essex Isles, has blown up at Tampico in Mexico; thirty-seven are dead.", WJ, "Dated 14 January on the page; the ship's name is as the page reader gave it."),
 (17, "England played Wales at rugby on Saturday, and for the first time the B.B.C. broadcast a running commentary on a match as it was played.", WU, "Happened Saturday 15 January. The score is not in the source and is not given."),
 (17, "Belgium has given up its concession at Tientsin, the first European power to hand territory back to China.", WJ, "Dated 15 January on the page."),
 (17, "In America the Supreme Court of Tennessee has upheld the law against teaching evolution, but set aside the fine on Mr. Scopes.", WJ, "Dated 16 January on the page."),
 (18, "A Canadian, George Young, has swum from Catalina Island to the Californian coast, the first to do it.", WJ, "Dated 17 January on the page."),
 (19, "Charlie Chaplin has been ordered by an American court to pay four thousand dollars a month in alimony, and the United States tax office has laid a claim on his property for unpaid taxes.", WJ, "Dated 18 January on the page. A real public figure: only what the record says (standing rule 2)."),
 (19, "Sir Gilbert Carter, the colonial administrator, is dead.", WU, "Died 18 January; The Times printed his obituary on the 19th, by the page."),
 (20, "The Government is sending troops to China.", WU, "Dated 19 January on the page, which says no more than this."),
 (20, "The United States Senate has refused to ratify the Treaty of Lausanne with Turkey.", WJ, "Dated 19 January on the page."),
 (22, "Sir Charles Warren, police officer and Biblical archaeologist, is dead.", WU, "Died 21 January."),
 (25, "The War Office has announced a Shanghai Defence Force of twelve battalions, the Coldstream Guards among them, with an armoured car company, to sail for China as soon as transports are ready.", "papers-past-shanghai-1927", "A cable dated London, Monday (24 January), printed in the Wairarapa Daily Times of 25 January 1927; read as a search excerpt."),
 (27, "The Norwegian parliament has rejected a proposal for complete disarmament.", WJ, "Dated 26 January on the page."),
 (29, "A great gale has struck Scotland; a gust of ninety knots was measured at Paisley.", WU, "The gales of 28 to 30 January (the page, citing Lamb 1991)."),
 (31, "The gales of the week-end have killed twenty-three people in the British Isles.", WU, "The gales of 28 to 30 January (the page, citing Lamb 1991). The January page of the same encyclopaedia says twenty."),
]
n_by = {}
for day, text, src, note in news:
    n_by[day] = n_by.get(day, 0) + 1
    out[f"spine.{d(day)}.news.{n_by[day]}"] = [text, "approximate", src, note]
out["spine.1927-02-01.news.1"] = ["The Allied military commission that has watched over Germany's disarmament has closed its office in Berlin.", "approximate", WJ, "Dated 31 January on the page."]

L = "As the page reader gave it from the site's page for that day; not read twice."
C = "As the page reader gave it from the page; not read twice."
foot = {  # the day the papers carry it: (what, [lines]), source
 3: ("League matches on Saturday 1 January", LG, ["First Division: Arsenal 3, Cardiff City 2", "First Division: West Ham United 1, Derby County 2", "First Division: Manchester United 5, Sheffield United 0", "First Division: Bolton Wanderers 2, Liverpool 1", "First Division: Everton 3, Burnley 2", "First Division: Newcastle United 1, Leeds United 0", "First Division: Sunderland 2, Blackburn Rovers 5", "First Division: Birmingham 2, Leicester City 1", "First Division: The Wednesday 1, Bury 3", "First Division: West Bromwich Albion 2, Huddersfield Town 2", "Second Division: Chelsea 2, Clapton Orient 1", "Third Division South: Millwall 2, Southend United 0", "Third Division South: Crystal Palace 2, Brighton and Hove Albion 0", "Third Division South: Queens Park Rangers 1, Gillingham 1", "Third Division South: Charlton Athletic 0, Aberdare Athletic 0", "Third Division South: Brentford 2, Luton Town 2"]),
 10: ("The Cup, third round, Saturday 8 January", FA, ["Sheffield United 2, Arsenal 3", "West Ham United 3, Tottenham Hotspur 2", "Chelsea 4, Luton Town 0", "Millwall 3, Huddersfield Town 1", "Fulham 4, Chesterfield 3", "Clapton Orient 1, Port Vale 1", "Walsall 0, Corinthian 4", "Cardiff City 2, Aston Villa 1", "Reading 1, Manchester United 1", "Newcastle United 8, Notts County 1", "Birmingham 4, Manchester City 1", "Blackpool 1, Bolton Wanderers 3", "Bournemouth and Boscombe Athletic 1, Liverpool 1", "Leeds United 3, Sunderland 2", "Everton 3, Poole 1", "Middlesbrough 5, Leicester City 3", "Bradford City 2, Derby County 6", "Hull City 2, West Bromwich Albion 1", "Southport 2, Blackburn Rovers 0", "Exeter City 0, Accrington Stanley 2", "Bristol Rovers 3, Portsmouth 3", "Ashington 0, Nottingham Forest 2", "Darlington 2, Rhyl 1", "Burnley 3, Grimsby Town 1", "South Shields 3, Plymouth Argyle 1", "Southampton 3, Norwich City 0", "The Wednesday 2, Brighton and Hove Albion 0", "Lincoln City 2, Preston North End 4", "Barnsley 6, Crewe Alexandra 1", "Carlisle United 0, Wolverhampton Wanderers 2", "Swansea Town 4, Bury 1"]),
 13: ("The Cup, third-round replays, Wednesday 12 January", FA, ["Port Vale 5, Clapton Orient 1", "Manchester United 2, Reading 2", "Liverpool 4, Bournemouth and Boscombe Athletic 1", "Portsmouth 4, Bristol Rovers 0"]),
 17: ("League matches on Saturday 15 January", LG, ["First Division: Derby County 0, Arsenal 2", "First Division: Everton 1, Tottenham Hotspur 2", "First Division: Leicester City 3, West Ham United 0", "First Division: Manchester United 0, Liverpool 1", "First Division: Bolton Wanderers 3, Leeds United 0", "First Division: Aston Villa 1, Newcastle United 2", "First Division: Blackburn Rovers 3, Birmingham 2", "First Division: Cardiff City 0, Burnley 0", "First Division: Huddersfield Town 3, Bury 1", "First Division: Sheffield United 2, The Wednesday 0", "First Division: Sunderland 4, West Bromwich Albion 1", "Second Division: Middlesbrough 0, Chelsea 0", "Second Division: Fulham 2, Manchester City 5", "Second Division: Clapton Orient 1, Preston North End 1", "Third Division South: Norwich City 0, Millwall 2", "Third Division South: Charlton Athletic 2, Watford 1", "Third Division South: Queens Park Rangers 0, Crystal Palace 2", "Third Division South: Brighton and Hove Albion 1, Brentford 1"]),
 18: ("The Cup, third round, second replay, Monday 17 January", FA, ["Reading 2, Manchester United 1"]),
 24: ("League matches on Saturday 22 January", LG, ["First Division: Arsenal 1, Sheffield United 1", "First Division: Tottenham Hotspur 1, Blackburn Rovers 1", "First Division: West Ham United 2, Everton 1", "First Division: Burnley 6, Aston Villa 3", "First Division: Leeds United 2, Manchester United 3", "First Division: Liverpool 3, Derby County 2", "First Division: Newcastle United 1, Bolton Wanderers 0", "First Division: Birmingham 1, Huddersfield Town 3", "First Division: The Wednesday 2, Leicester City 2", "Second Division: Darlington 5, Fulham 0", "Second Division: South Shields 2, Clapton Orient 1", "Third Division South: Crystal Palace 2, Charlton Athletic 1", "Third Division South: Millwall 1, Brighton and Hove Albion 1", "Third Division South: Brentford 1, Northampton Town 1", "Third Division South: Coventry City 1, Queens Park Rangers 0"]),
 31: ("The Cup, fourth round, Saturday 29 January", FA, ["Port Vale 2, Arsenal 2", "Chelsea 7, Accrington Stanley 2", "West Ham United 1, Brentford 1", "Derby County 0, Millwall 2", "Fulham 0, Burnley 4", "Corinthian 1, Newcastle United 3", "Darlington 0, Cardiff City 2", "Liverpool 3, Southport 1", "Preston North End 0, Middlesbrough 3", "Southampton 4, Birmingham 1", "Reading 3, Portsmouth 1", "The Wednesday 1, South Shields 1", "Wolverhampton Wanderers 2, Nottingham Forest 0", "Barnsley 1, Swansea Town 3", "Hull City 1, Everton 1", "Leeds United 0, Bolton Wanderers 0"]),
}
for day, (what, src, lines) in foot.items():
    out[f"spine.{d(day)}.football"] = [{"what": what, "results": lines}, "approximate", src, L if src == LG else C]

head = """# January 1927, day by day (ledger job 57; Gus, 20 December 2026: "build 1, 2 & 3"): what the weather was, what the
# papers carried and how the football went. Each line is [value, grade, source, note], as in consts.yaml, and is
# loaded the same way, so nothing is in it without a source and a grade (standing rule 1).
#   spine.DATE.weather    that day's highest and lowest temperature
#   spine.DATE.news.N     a thing London's morning papers carried ON that date (it happened a day or more before:
#                         the note says when). The words are the builder's, from the source's facts.
#   spine.DATE.football   the results the papers carried ON that date
# No horse racing: Gus, the same day: "he wouldnt be betting on horses as he knows nothing about that".
# What is NOT here: any London daily read for itself; rain, fog and wind day by day; the wireless programmes;
# anything that happened inside the district (the 'Local life from the papers' loop). docs/spine.md says more.
# Written by hand with a helper script from pages read on 20 December 2026; every line was read once, through a
# page reader, not by eye.
"""
with open("packs/wc2_1927/spine.yaml", "w", encoding="utf-8") as f:
    f.write(head)
    for k, v in out.items():
        f.write(f"{k}: {json.dumps(v, ensure_ascii=False)}\n")
print(len(out), "lines")
