# Anchor pools and sentence frames, per claude/INTERLINKING.md.
#
# Two pools per service, and they are NOT interchangeable:
#   NAME  names the service and can be the SUBJECT of a sentence
#   DESC  describes it and only works as the OBJECT of read / see / more on
# Every frame below declares which pool it takes. Mixing them is what shipped
# "[why droppings should never be swept] is the other frequent call" on Santa Barbara.
#
# Rules enforced by build assertions:
#   - no frame may START with a placeholder (produces a lowercase sentence start)
#   - frames are number-agnostic or the pool is number-consistent
#   - pick with (index + salt) % n, never a hash

SVC_NAME = {
 "replacement":  ["replacing the unit", "a disposal replacement", "swapping the unit out", "a new disposal"],
 "humming":      ["a humming disposal", "a seized flywheel", "the humming fault", "a motor that hums"],
 "jammed":       ["a jammed disposal", "a jam", "a blocked impeller", "a locked flywheel"],
 "leaking":      ["a leaking disposal", "a leak under the sink", "the leak", "a dripping unit"],
 "wont-turn-on": ["a dead disposal", "a unit that will not start", "the no-power fault", "a silent unit"],
 "drain-clog":   ["a blocked drain", "a drain clog", "a sink that will not clear", "a blocked branch line"],
 "smells-bad":   ["disposal odour", "a smell from the sink", "the odour problem", "a sour-smelling unit"],
}

SVC_DESC = {
 "replacement":  ["when a unit is worth replacing rather than repairing",
                  "what a disposal swap actually involves",
                  "how mount type and horsepower decide the job"],
 "humming":      ["why a disposal hums instead of turning",
                  "what to do in the first minute of a hum",
                  "how to tell a jam from a failed motor"],
 "jammed":       ["what jams an impeller and how it is cleared",
                  "which objects do the most damage on the way in",
                  "how to confirm a jam is actually out"],
 "leaking":      ["what the leak point tells you",
                  "why a bottom leak is different from the others",
                  "how to isolate which joint is wet"],
 "wont-turn-on": ["the order worth checking a dead unit in",
                  "where the reset and the GFCI sit",
                  "why a reset that pops again is not an electrical fault"],
 "drain-clog":   ["why the line past the unit blocks",
                  "what sets in a kitchen branch line",
                  "how a long horizontal run changes things"],
 "smells-bad":   ["the three places a rinse never reaches",
                  "when a smell is reporting a plumbing fault",
                  "why cleaning the chamber rarely fixes it"],
}

# ---------------------------------------------------------------------------
# Sentence frames. {n}, {n1}, {n2} take NAME. {d} takes DESC. {t} is the place.
# None of these begins with a placeholder.
# ---------------------------------------------------------------------------

LEAD_DESC = [
 "If that is what you are looking at, {d} is the place to start.",
 "The short version of {d} is on its own page.",
 "Worth reading first: {d}.",
 "There is a fuller account of {d} before you pick up the phone.",
 "Start with {d} and the rest of this page will make more sense.",
 "For the detail, see {d}.",
 "Most of what matters here comes down to {d}.",
]

SECOND_NAME = [
 "After that, {n1} is the next most common call in {t}, with {n2} some way behind.",
 "The two faults that follow it here are {n1} and {n2}.",
 "Beyond that, {t} kitchens mostly turn up {n1}, and sometimes {n2}.",
 "Next on the list in {t} come {n1} and {n2}.",
 "Running behind it: {n1}, then {n2}.",
 "Households in {t} also call about {n1}, and less often {n2}.",
 "Two more account for most of the rest here — {n1} and {n2}.",
]

HOME_SENT = [
 "Not sure which of those it is? The {city} page sets out all seven and what separates them.",
 "Unclear which one applies? Start from the {city} overview instead.",
 "Where the fault is not obvious, the {city} page works through them in order.",
 "If none of those quite fits, the {city} overview covers the full set.",
 "The {city} page lists all seven faults side by side if you want to narrow it down first.",
 "For the whole picture, the {city} overview is the better starting point.",
 "Still narrowing it down? The {city} page takes them one at a time.",
]

SVC_TO_AREAS = [
 "This is the same job in {a1} and {a2} as it is in {city}; the housing is what changes.",
 "The work does not change between {a1}, {a2} and {city} — the kitchens do.",
 "Households in {a1} and {a2} see this as often as {city} does.",
 "It turns up across the service area, {a1} and {a2} included.",
 "Nothing about it is particular to {city}; {a1} and {a2} are the same.",
 "The same applies in {a1} and in {a2}.",
 "Across the area — {a1} and {a2} among them — the pattern is the same.",
]

SVC_SIBLING = [
 "These are separate jobs with separate methods: {n1} is not {n2}, and treating one as the other wastes a visit.",
 "Do not confuse it with {n1} or {n2}; the symptoms overlap and the work does not.",
 "Two faults are often mistaken for it — {n1} and {n2}.",
 "It gets confused with {n1}, and occasionally with {n2}.",
 "Worth separating from {n1} and from {n2}, which look similar at the sink.",
 "People often arrive expecting {n1} and find {n2} instead.",
 "Neither {n1} nor {n2} is the same fault, however alike they sound.",
]

GUIDE_TO_SVC = [
 "That is the practical point behind {d}.",
 "Which is why {d} is worth reading alongside this.",
 "This is the background to {d}.",
 "It is the reason {d} comes up as often as it does.",
 "Read it next to {d} and the pattern is clearer.",
 "All of which feeds into {d}.",
 "The same reasoning sits behind {d}.",
]

AREA_TO_AREA = [
 "Neighbouring {a1} and {a2} sit in the same band.",
 "The nearest comparable areas are {a1} and {a2}.",
 "{a1} and {a2} are close by and broadly similar.",
 "Next door, {a1} and {a2} look much the same.",
 "Compare {a1} and {a2}, which are close in both distance and housing age.",
 "Much the same is true of {a1} and {a2}.",
 "{a1} and {a2} nearby run to the same pattern.",
]

CLOSING = [
 "Call the number on this page to get a quote from a local technician.",
 "Call to get a quote and describe what the unit is doing.",
 "Use the number above to get a quote from someone local.",
 "Call this number to get a quote for the work.",
 "To get a quote, call the number on this page.",
 "Call and say which of those matches, and you will get a quote.",
 "The number on this page reaches a local technician for a quote.",
]

SOURCES_NOTE = [
 "Figures are from the {acs}, read at ZIP-code or place level for this area and checked on {date}.",
 "Housing and household figures come from the {acs}, checked {date}.",
 "The numbers above are {acs} estimates for this area, checked on {date}.",
 "Source for the housing figures: {acs}, checked {date}.",
 "Housing data here is {acs}, pulled for this area and checked {date}.",
 "All figures on this page are from the {acs}, as checked on {date}.",
 "Where numbers appear above, they are {acs} estimates checked {date}.",
]

SCOPE_NOTE = [
 "They describe the housing stock, not any individual property, and they do not predict what a particular unit will cost or how long a visit takes.",
 "They say something about the area and nothing about any one kitchen.",
 "They are area averages. No estimate here applies to a specific address.",
 "What they do not show is the condition of any individual unit.",
 "They describe a population of homes rather than any one of them.",
 "They are useful for pattern, not for prediction at a single address.",
 "An area average says nothing about the unit under your own sink.",
]

# --- area-page variant pools, added after the first repetition measurement ---

AREA_LEDE = [
 "Disposals fail the same way everywhere. What differs in {t} is the housing they are fitted in, and that is what moves one fault ahead of the rest.",
 "The unit under a {t} sink is no different from any other. The kitchen around it is, and the kitchen is what decides which fault turns up.",
 "Nothing about a waste disposer changes between towns. The housing does, and in {t} it points somewhere specific.",
 "A hum is a hum and a leak is a leak. Where {t} differs is in how old its kitchens are and how hard they are worked.",
 "Every fault on this site happens in {t}. They do not happen in equal numbers, and the housing data says why.",
 "Disposals do not care which town they are in. The data on {t} kitchens still predicts which call comes in most often.",
 "What follows is the same seven faults as everywhere else, read against what {t} housing actually looks like.",
]

AREA_RANK = [
 "Against the twenty areas on this site, {t} is {r1} by housing age and {r2} by household size.",
 "Ranked among these twenty areas, {t} comes {r1} on housing age and {r2} on people per home.",
 "Out of twenty areas here, {t} sits {r1} for age of stock and {r2} for household size.",
 "On the two measures that matter most, {t} places {r1} for housing age and {r2} for household size among the twenty areas covered.",
 "Set beside the other nineteen areas, {t} is {r1} oldest and {r2} largest by household.",
 "{t} ranks {r1} of twenty on housing age and {r2} of twenty on household size.",
 "Among the twenty areas on this site, housing age puts {t} {r1} and household size puts it {r2}.",
]

AREA_SHARE = [
 "That makes it the {rk} largest pool of owner-occupied homes among the twenty areas on this site, at {sh} of the total.",
 "By owner-occupied homes it is the {rk} largest of the twenty areas here, holding {sh} of them.",
 "On that measure it ranks {rk} of twenty, carrying {sh} of the owner-occupied housing this site covers outside the city.",
 "Among the twenty areas covered, that is the {rk} largest owner-occupier base, or {sh} of the whole.",
 "Set against the other nineteen, it is the {rk} largest owner-occupied market here and {sh} of the total.",
 "That puts it {rk} of twenty for owner-occupied homes, which is {sh} of everything this site covers beyond Charlotte.",
 "Counted by owner-occupied homes it comes {rk} of the twenty areas, at {sh} of the total.",
]

AREA_ZIPS = [
 "Covered ZIP codes here are {z}. Each one is a ZIP a local provider is paid to take calls from, which is why this list stops where it does rather than running to the county line.",
 "The ZIP codes covered are {z}. The list is drawn from paid coverage, not from how far a van will drive.",
 "The covered ZIP codes are {z}. Coverage, not distance, is what decides whether a place appears on this site at all.",
 "Coverage here runs to {z}. A ZIP that is not paid for is not listed, which keeps this shorter than a county map would be.",
 "ZIP codes covered: {z}. Every area named on this site is checked against live coverage before it goes up.",
 "That covers {z}. The boundary is a coverage boundary rather than a driving radius.",
 "Here the covered ZIP codes are {z}, and the list reflects paid coverage rather than how far anyone is willing to travel.",
]

AREA_HOUSING = [
 "The median home in {t} was built in {yr}, {era}. Households average {hh} people and {det} of the housing is detached. Of {th} occupied homes, {oo} are owner-occupied — {op} — and an owner is who authorises a repair under a kitchen sink.",
 "Median build year in {t} is {yr}, and {era}. Detached housing accounts for {det}, households run to {hh} people, and {oo} of {th} occupied homes are owner-occupied at {op}.",
 "{t} housing has a median build year of {yr}; {era}. Household size averages {hh}, detached housing accounts for {det}, and {op} of homes — {oo} of {th} — are owner-occupied.",
 "Take the stock first: median build year {yr} in {t}, and {era}. Then the people: {hh} per household, {det} detached, {oo} owner-occupied homes out of {th}, or {op}.",
 "In {t} the median home dates from {yr} and {era}. Detached housing is {det} of the total, households average {hh} people, and {op} of the {th} occupied homes — {oo} — are owner-occupied.",
 "Median build year {yr}, and {era}: that is the {t} housing stock. Alongside it, {hh} people per household, {det} detached, and {oo} owner-occupied homes of {th}, which is {op}.",
 "Here {era} in {t}, around a median build year of {yr}. Households average {hh} people, {det} of the stock is detached, and owner-occupiers hold {oo} of {th} homes, or {op}.",
]

AREA_LIFETIME = [
 "The stock here averages {age} years old. A continuous-feed disposal runs 8 to 15 years, so a {t} kitchen that has never been remodelled is on roughly its {nth} unit by now — and the one before it failed somehow.",
 "At {age} years, the typical {t} home has outlived about {n} disposals. Whatever is under the sink today is unlikely to be the one the builder fitted.",
 "Stock age of {age} years works out at around {n} disposal lifetimes. That is the number worth holding in mind before assuming the unit is original.",
 "Housing that averages {age} years has seen roughly {n} disposals come and go. In {t} that makes an original builder unit the exception rather than the rule.",
 "Set {age} years of housing against an 8-to-15-year unit and you get about {n} replacements per kitchen, and {t} is no different.",
 "A {age}-year-old stock and an 8-to-15-year unit put the typical {t} kitchen on its {nth} disposal, give or take a remodel.",
 "Divide {age} years of {t} housing by the service life of a disposal and you land near {n} units per kitchen.",
]

AREA_RUNNERUP = [
 "Behind that, {s2} is the next most likely here, for much the same reason, and {s3} is the one most often misread as something else.",
 "The runner-up in {t} is {s2}, and the fault most often mistaken for it is {s3}.",
 "Second on the list here is {s2}, and {s3} is worth ruling out early because it looks like the others at the sink.",
 "After the lead fault, {t} kitchens produce {s2} most often, with {s3} some way behind it.",
 "Close behind in {t} comes {s2}, and {s3} is the one that wastes a visit when it is misdiagnosed.",
 "Next most common here: {s2}. Then {s3}, which is rarer but harder to place from the symptom alone.",
 "The second and third faults by likelihood in {t} are {s2} and {s3}.",
]

AREA_PRACTICAL = [
 "One practical consequence: with {det} of homes detached, most {t} units sit in a base cabinet where a slow leak shows as a swollen cabinet floor long before anyone sees water.",
 "In practice, {det} detached housing means most {t} disposals are under a cabinet that hides a leak until the floor of it starts to swell.",
 "What that means day to day: at {det} detached, the typical {t} unit is boxed into a cabinet, and the first sign of a leak is usually the cabinet rather than the floor.",
 "The practical version: {det} of {t} homes are detached, so the usual install is a base cabinet, and a base cabinet turns a slow drip into a joinery problem.",
 "Translated into a repair: {det} detached housing in {t} means a cabinet install, and a cabinet install means a leak is found late.",
 "Day to day that matters because {det} of the housing is detached — a boxed-in cabinet is where most of these units live, and it conceals the early stage of a leak.",
 "On the ground, {det} of {t} housing being detached means the unit is almost always inside a cabinet, which is the single reason leaks here get found late.",
]

AREA_LOAD = [
 "Households of {hh} put a specific load through that unit: more scraps per day, and more of the fibrous and starchy waste that binds an impeller rather than breaking up.",
 "At {hh} people per home, the daily volume through a {t} sink is higher than the chamber was sized for in most builder fit-outs.",
 "The load figure is {hh} people per household, and load is what separates a unit that lasts fifteen years from one that does not reach eight.",
 "The {hh}-person average household in {t} is doing real work on a unit that is usually the size the builder chose, not the size the family needs.",
 "With {hh} people per home, the grinding chamber here sees more food in a week than a two-person kitchen sees in two.",
 "That {hh}-person figure is what decides how hard the unit works, and it is the number most often left out when a replacement is sized.",
 "Households averaging {hh} people run enough food through a standard chamber to expose an undersized unit within a couple of years.",
]
