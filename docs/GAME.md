# TWO MILES LEFT
## Complete game design and construction guide for Claude Code

**Working title · single-player · real-time city recovery strategy · Three.js · Laredo, Texas**

> The world ends two miles from your front door. Bring it back one neighborhood at a time.

### Start here, Claude

Build an original playable game from this document. Begin in the extracted Crossroads-Laredo project. Read this file, README.md, CLAUDE.md, main.js, package.json and bake.py. Inspect district.json with a small script instead of loading the entire JSON into context. Preserve the original offline preview and the geographic database. Work on a separate branch or in a new game directory when possible. Respect existing project instructions and user work. This design changes the earlier free-roaming character concept into a command game. Make crews controllable as groups. Keep the old viewer as a geographic debug mode.

Run the project and establish a baseline before refactoring. Implement milestones in §15 in order. Work through each playable gate, test, record results, then continue. Keep a short PROGRESS.md with the current milestone, commands, save version, evidence, open bugs and next playable task. If interrupted, resume there. Do not spend the first session generating empty modules or a menu. Deliver the first playable decision.

If the archive is missing, implement the loader and test harness on an explicitly labeled synthetic fixture, request the actual archive, and keep working on independent systems. Never present invented geography as Laredo. This document contains a design, initial tuning values and acceptance tests. It does not contain the map database, finished game or evidence from playtests.

### Reading order

- **First session** — sections 1–5, 12–15 and the first milestone. Build the opening.
- **Campaign** — sections 6–10. Keep the economy and story in data files.
- **Presentation** — section 11 and the visual tests in section 16.
- **Release** — sections 14–17. Track playable hours separately from planned hours.

---

## 1. What the player buys

At 6:17 on a hot Laredo evening, the horizon turns white. Beyond a two-mile radius there is nothing. A church on International Boulevard becomes a dispatch center. Its generator has enough power for one useful thing. Outside, people are setting out folding chairs under the awning because nobody knows where else to wait.

You arrive with a map and two volunteer crews. Turn familiar buildings into a functioning community. Recover a block, decide what it should become, then use the network you built to reach the next one. When the horizon finally moves, an ordinary rush hour resumes in the middle of your weeks-old emergency. Thousands of people have missed everything. They want to go home.

**The promise** — At the beginning you personally drive a tank of water down one street. By the end you watch a convoy from that same street disappear over the horizon to rescue another city.

**The signature decision** — Do I strip this building for what we desperately need tonight, repair it for what we need tomorrow, or give it back to the people who live here and let them surprise me?

**The signature screenshot** — A continuous ribbon of amber windows and turquoise awnings threads through a sun-bleached, silent city. An orange bus moves along it. At the far end, a white wall peels away from a neighborhood and traffic lights blink back on in sequence.

**Audience and scope** — Desktop first, touch-friendly landscape second. A 20–28 hour first campaign target, 25–45 minute sittings, pausable at any moment. Story, Standard and Hard Seasons modes. Finite authored ending, then optional free building. No real-world timers, paid speedups, daily login incentives or forced repetition. No combat is required. The opposition comes from time, broken systems, contested decisions and the Absence.

### Five design rules

1. **A restored building changes a verb.** The workshop lets you tow. The radio lets you bargain in advance. A depot lets you schedule. A bigger number alone is a weak reward.
2. **Put the consequence in the street.** If an upgrade claims to restart a bus line, a bus must pick people up and deliver them. A timer with a bus icon fails this test.
3. **Let success retire chores.** Every recurring first-act task eventually becomes a route, policy or autonomous service. The player gains reach faster than paperwork.
4. **Make a hard choice legible before commitment.** Show travel time, delivered quantities, probable loss, and the next best alternative. Mystery belongs to the fiction.
5. **Preserve local memory.** A place keeps its name, a scar and a record of who restored it. The final chapter revisits the first street.

## 2. The game the player actually plays

### A complete loop in five verbs

| Verb | Player input | World response | Question created |
|---|---|---|---|
| Listen | Pick one radio report or inspect a dark block | Show two leads and partial facts | Which need do I address first? |
| Dispatch | Drag a crew through a route or click a destination | Preview cost and alternate roads, then move real units | Is the faster road worth using the truck? |
| Commit | Choose a use, recover equipment or accept a local agreement | The building changes physically and locks in an opportunity cost | What must connect to it? |
| Connect | Draw a supply line, allocate power or authorize a neighborhood service | People, cargo, light and activity start moving | Can this block now help someone else? |
| Reach | Spend a safe surplus and commit crews to a frontier | A new section returns with a problem and an opportunity | How does this change the old city? |

### Cadence targets at normal speed

| Elapsed play | Decision or reward |
|---|---|
| 5–15 seconds | Read a signal, compare a street, redirect or queue a job |
| 30–90 seconds | Finish a recovery, see an animation and unlock a concrete option |
| 3–6 minutes | Resolve a two-crew conflict or satisfy a promise |
| 10–18 minutes | Turn a recurring problem into a reliable service |
| 25–45 minutes | Finish a district operation or make a lasting civic decision |
| 70–110 minutes | Gain a new way to interact with the map or resolve a major crisis |
| Each act | Change the scale of command, the visual character of the city and a rule of play |

These are pacing hypotheses. Track decisions during tests. Never generate interruptions just to meet a frequency target. Give the player time to admire a working system.

### What makes a route fun

Selecting a destination proposes a shortest-time path. Holding Shift adds waypoints. A second click swaps to a safer route when one exists. Draw solid segments for reliable travel, moving dashes for uncertain segments and stripes for closures. Show the consequence beside the cursor, for example “Arrives 18:44 · unloads 8 water · misses bus by 2 min.” A radio prediction has a confidence range. Only revealed hazards affect the displayed guarantee.

A route is a small puzzle. A truck can deliver replacement parts on the way out and return full of water. A bus can bring residents home and drop trained staff at a clinic on the way. A narrow shortcut can remain pedestrian, become a cart lane or consume materials to open to vehicles. Give a preview of the full round trip. Make a good route satisfying enough to follow with the camera.

**Three genuine strategies** — A compact network shares equipment and shortens journeys but risks one outage. Distributed neighborhood cooperatives need more startup labor but survive isolation. A mobile fleet can pivot fast and reclaim early but consumes parts and relies on roads. Preserve all three through the finale. Test each with the same scenario seed.

### The reason to play one more district

Every major operation must introduce at least two of these changes: a new use for an old building, an unexpected route, a different population pattern, a temporary change to a rule, or a permanent choice about ownership. Give the player advance knowledge of one valuable thing across the next boundary. Let them plan for it before they can touch it.

---

## 3. Opening vertical slice — the first evening

The first 35–45 minutes must work entirely inside the supplied 1.1 km square. It is the immediately reachable part of a larger surviving disk. Show the remaining two-mile area as **out of radio contact**. The white world boundary is farther away. Never imply the edge of the small starter file is the actual horizon.

### Anchor the first missions to real geometry

These IDs and approximate measurements are from the supplied snapshot. Positions are local meters east and north. Uses, occupants and stories below are fictional scenario assignments. Do not attach rumors, private details or actual owners to real addresses. Never overwrite source attributes. Show the fiction notice on first play and in credits.

| Snapshot ID | Offset (E,N) | Approx. footprint | Scenario role |
|---|---:|---:|---|
| crossroads | 0, 0 | 1,080 m² | Church dispatch, shelter and initial store |
| ms-608 | −33, −100 | 295 m² | Blue Door, a volunteer water cache |
| ms-709 | 85, −46 | 251 m² | Neighbors with a cart and an offer |
| ms-213 | 17, 85 | 398 m² | Signal House, radio or repair bench |
| ms-211 | −71, 221 | 6,352 m² | The Big Hall, multi-use civic project |
| ms-32 | −323, 148 | 799 m² | West Yard, stranded vehicle and tools |
| ms-63 | 120, −367 | 885 m² | South Market, food or distribution |
| ms-167 | 332, 351 | 1,240 m² | North Exchange, first district partner |

Use polygon area and centroid calculations, then find reachable exterior interaction points. Never route to a polygon center. Check that the chosen access path is clear on the actual map. If disconnected, offer a visible on-foot transfer or reroute the fictional assignment to another suitable footprint and log it. Keep a reviewed alias table so later bakes cannot silently move missions.

### The opening, beat by beat

**0:00–1:00 · The last normal sound.** Start close to a turning ceiling fan rendered as a shadow across the sanctuary floor, or use a moving shadow beneath the exterior awning if interiors are unavailable. The power drops. Pull back to a readable neighborhood. A single radio caption appears.

> MARA — “If you can hear me, put something bright outside. Anything. A towel will do.”

One orange towel appears. Then six. Then dozens. A player can click the first one immediately. Skip goes directly to control. Teach one input at a time.

**1:00–4:00 · Somebody answers.** Two crews. Two leads. Blue Door has eight water. The neighbors can build a handcart if the repair crew helps. Let the player send both crews, swap them or finish one job first. For the first order, pause until confirmed. The cart doubles foot cargo and frees one crew for the next decision. The first delivery of four units is visible within 90 real seconds on the default route. A child adds a mark to a water tally beside the door.

**4:00–9:00 · One socket.** The church has 3 power. Its shelter is passive. Choose between a 2-power cooling room and a 2-power radio bench. Cooling welcomes six additional households under cover. Radio reveals the stalled vehicle early enough for a cheap recovery. The alternative stays accessible later. No permanent trap for exploring. Switch in five game minutes. Show exactly who loses service.

**9:00–15:00 · The last trip.** A shaded walking route reaches the Big Hall. A damaged delivery vehicle is at the West Yard. One crew can unlock the hall for temporary shade before the next heat pulse. Permanent adaptation comes later. Alternatively both crews can tow the vehicle and collect the waiting group in one trip. The group survives a delay by taking local shelter, but the player must visit again and the group negotiates a different agreement. The time limit starts when the report is read. Forecast it two minutes ahead.

**15:00–24:00 · What is the hall for?** The recovered hall contains an intact cold room and a large common floor. Choose a first wing: cooling shelter, public kitchen or fabrication. Outline the other wings as future possibilities. The choice changes the next request. A shelter needs supplies, a kitchen needs dependable distribution, and fabrication unlocks a repair at the expense of immediate relief. Give a six-minute free trial and one free conversion here.

**24:00–32:00 · Build something that runs without you.** Connect a supplier and a consumer. The first scheduled cart rolls out. Hide the tutorial, follow its first circuit and mark the manual job it replaces as delegated. Let the player cancel, change destination or add a return load. One click copies the service to another route with capacity checks.

**32:00–45:00 · The block party.** Restore two occupied clusters and one repeat service for a full demand interval. At dusk the residents run extension lights across the street. In the distance a second set of lights answers in a place the radio says is empty. Unlock the district map, the first named local council and the option to stay and improve this block. Save automatically.

> TOMÁS — “We put those lights up so people could find us. I didn't think anybody else would put theirs up.”

**Vertical slice ending** — Let the player continue in an explicitly labeled neighborhood sandbox. In the full campaign, continue into Act I without a reset. Never use an inaccessible full-city objective to end the demo.

### Opening tune sheet

- Start with 12 households, two independent volunteer crews, 12 covered berths, 18 food, 12 water, 10 material, 4 parts, 3 fuel, 2 care packs, 1 folding cart kit, 3 power capacity and 55 trust. The initial generator has a six-hour primed tank. Show time left.
- Blue Door is finite. The first renewable source is a fictional utility service point revealed on completing either initial lead. Repair costs 3 material, 1 part, 20 game minutes. It yields 12 water per six hours with 1 power. A manual shift yields 6 if unpowered.
- A local partner offers a repeat food exchange of 2 material for 8 food per six hours, initially waived for two deliveries. An optional garden path takes over after the first day. The partner is a temporary bridge, never the sole sustained solution.
- The handcart costs the kit and 10 game minutes. West Yard contains 6 material, 2 parts and the truck. A two-crew tow takes 25 minutes. A solo recovery takes 45 minutes and 1 part. No fuel needed for towing.
- Hall first wing costs 4 material and 1 part, 30 game minutes. Its first activation includes one interval of supplies. If all parts were spent, Signal House offers a one-time manual salvage of 2 parts. Make all guaranteed starter opportunities visible before an irreversible expenditure.
- For the slice, use a slower first two game hours and scripted welcome beats. The economy begins at 18:17 with the first consumption at 00:17. Keep a countdown visible. Gate the first full settlement celebration on one completed interval, including the option to advance directly to its resolution when everyone is safe.

### Opening balance check for the implementer

In the no-expansion tutorial fixture, run both pickups before the first service tick. The initial 12 households need six water and six food. With the eight recovered water and no other sources, post-demand stock should be 14 water and 12 food. A powered water cycle adds 12 before demand if it has operated for a full cycle. Keep starter storage at 80 mixed units. The shelter and dispatch require no additional labor. A pump, radio, two active crews and a two-shift hall fit exactly into the six starting shifts, but the initial generator cannot run all those facilities at once. Make this trade clear.

For the first pulse of growth use six new households. Nine labor shifts now support the expanded community, while mild-weather demand rises to nine food and nine water. One mature garden, one kitchen and one powered water service leave three food and one water in surplus per interval. Give the first hall kitchen its own temporary independent supply for the initial six-hour operating interval. Show the power and delivery requirements before it runs out. Keep named story partners distinct from the counted household cohorts to prevent accidental extra demand.

## 4. Simulation rules and player control

### Time, attention and scale

Use a deterministic simulation. One tick is one in-game minute. Default normal play advances 12 game minutes per real minute, so one day takes two real hours at 1×. Offer pause, 1×, 3×, 8× and **skip to next decision**. The opening two game hours run at 8 minutes per real minute at 1×. Skip stops immediately before a service failure, report needing input, objective completion or a crew's final queued action. Allow issuing orders while paused. Never simulate time away from the game.

Walking is 70 m per game minute, loaded carts 50, trucks 300 and buses 220, adjusted for street condition. Jobs include setup, loading, handoffs and access time. Use fractional segment progress. Show travel and work separately. Initial pickup takes 5 game minutes including loading. For a direct four-unit foot trip the first walk, pickup and return should total at most 12 game minutes. Adjust access and introductory loading time after measuring.

Switch scales without changing the simulation.

- **Street** — up to four personally directed crews. Queue three commands per crew. Select, inspect, dispatch, reroute, assist, recall. Drag two portraits onto a shared job to coordinate.
- **District** — set storage floors, staffing priorities, service radii, cargo rules and backup destinations. Assign a steward who takes routine requests. Keep manual overrides.
- **City** — allocate surplus among districts, plan infrastructure, negotiate agreements and coordinate frontier operations. Zoom back to any street to intervene. The original crews become specialists rather than dozens of duplicate units.

A household is one abstract service unit. Do not infer actual occupancy from a real home. Crews represent groups drawn from those households. Named characters do not consume twice. Track households, staffed shifts and representative pedestrians separately. Explain the units on first use.

### Crew jobs

State progression: available → reserved → traveling → working → returning or transferring → available. Pause safely at blocked, waiting for pickup or rest. Dispatch is atomic. Reserve crew, cargo and destination space together. A canceled job releases only unspent inputs. Cargo already on a vehicle must physically return or divert. No losses on saving.

| Crew specialty | Passive | Active action and limitation |
|---|---|---|
| Neighbors | Faster interviews and unloading | Organize a temporary handoff chain for 90 minutes, committing the crew |
| Repair | 25% shorter repair time | Restore one interrupted service for two hours while permanent parts arrive |
| Survey | Reveals a second lead on arrival | Compare two frontier echoes at the cost of the next scouting shift |
| Transit | One extra return stop | Hold a connection for 15 minutes, delaying later stops |
| Care | Restores households to regular work sooner | Run a mobile cooling stop, taking one vehicle out of service |
| Archive | Identifies conflicting records | Protect one disputed asset in a return operation by giving up a supply slot |

Start with Neighbors and Repair. Any crew can do ordinary work. Specialists introduce efficiencies and options. After eight active hours offer a relief team or two hours' rest. If no relief is available, reduce speed by 20% with a floor. Skip fatigue in the opening. Never trap the only crew in a rest loop.

### The dispatch board

Every report carries a source, target, known benefit, uncertainty, deadline if any and a visible consequence for delay. Limit immediate decisions to three. Bundle routine shortages into a district summary. Queue at most one major crisis and one independent local dilemma at once on Standard. After resolving a crisis, grant six game hours with no new major crisis unless the player deliberately pushes the frontier.

Give each event multiple resolutions through systems. A flooded road can be bypassed, serviced by a handoff point or worked around by sourcing supplies locally. Do not require an event button when the player already accomplished its condition through ordinary simulation.

---

## 5. Reusing a real city

### Building life cycle

Unknown → observed → surveyed → agreed or recovered → adapted → operating → entrusted. Damage, disputed use and service interruption are reversible overlays. A footprint can have residents before the player knows its use. Show signs such as laundry, an open gate or a radio marker. Occupied properties require an agreement. A resident may prefer to run a service independently. An empty building may still have a returning owner.

**Three options at survey**

- **Recover equipment** — immediate parts or a portable module. The shell remains recognizable. Reopening costs more until the module is restored. Mark irreversible losses separately.
- **Adapt** — commit workers, materials and time. The player controls outputs and upkeep. Specialized equipment can be moved later.
- **Entrust** — residents retain the site. They choose a local priority, deliver a predictable minimum service and offer one district-specific ability. The city cannot freely redirect their stock.

Only hand-author important sites. Group ordinary homes into selectable blocks of 8–24 nearby footprints on the same accessible street network. Each home stays visible. One crew visit can sign a block agreement. Do not make the player click 858 roofs.

### Physical suitability

Calculate usable area from polygon area minus holes. Floors only add usable space where a source or survey establishes them. Flat, damaged and uncertain roofs receive separate suitability flags. Use the following capacity tiers as gameplay abstractions. Small under 160 m², neighborhood 160–499, civic 500–1,499, large 1,500–4,999, campus 5,000+. Grant 1/1/2/3/4 slots respectively. Require specific equipment, access or agreements for advanced uses. Size by itself never creates a functioning facility. A wide shell with poor vehicle access can make an excellent walk-in market and a terrible freight depot.

Record surveyed fictional equipment separately from GIS facts. Let players move specialized equipment from a small isolated building into a larger connected shell. Keep historic signs and scars visible. Return 75% of invested material rounded down when remodeling, all portable equipment and no already consumed supplies. Preview costs before confirmation.

### Facility catalog

Numbers are Standard starting values. M = material, P = parts, W = concurrent power slots, S = household labor shifts. Rates are per six game hours unless marked passive. Upgrades unlock decisions. New recipes are data, never a separate controller per facility.

| Facility | Start cost | Active need | Output and upgrade |
|---|---|---|---|
| Dispatch | Starting site | Passive | Two crews, radio desk adds one remote survey |
| Neighborhood shelter | 3M | 1S | 12 berths, family agreement keeps a block together |
| Cooling room | 2M | 2W 1S | Six additional heat-safe berths, later mobile shade |
| Water service | 3M 1P | 1W 1S | 12 water, upgrade to gravity buffer for one lost interval |
| Public kitchen | 4M 1P | 1W 2S | 4 raw produce to 12 food, shared meals reduce social strain |
| Garden | 3M | 2 water 2S | 4 produce after first 12 hours, shade improves drought resilience |
| Neighborhood market | 4M | 1S | Match two surpluses for exchange and reveal local requests |
| Pantry | 2M | Passive | Store 24 food, one protected emergency ration |
| Cold storage | 5M 2P | 2W 1S | Protect 60 produce, participate in medicine deliveries |
| Repair bench | 3M 1P | 1W 1S | 4 sorted scrap to 2 parts, mobile repair unlock |
| Reuse yard | 4M | 2S | 6 scrap to 4M or recover reusable fixtures |
| Fleet workshop | 6M 3P | 2W 2S | Restore vehicles, build a trailer or refit a bus |
| Clinic | 5M 2P | 1W 2S | 1 care pack supports 4 recovering households, unlock outreach |
| Supply depot | 4M 1P | 1S | 80 mixed storage, load balancing and a second dock |
| Radio bench | 2M 1P | 2W 1S | Preview a district, later negotiate before opening |
| Generator | 4M 2P | 1 fuel | 3W firm power, upgrade for planned peak demand |
| Solar canopy | 6M 3P | Clear roof or lot | 4W between 07:00 and 19:00, charges storage |
| Battery room | 4M 2P | 1S | Stores 12 power-hours, dispatch up to 3W |
| Transit stop | 2M | Connected route | Move 12 households per bus, transfer and return scheduling |
| School and training | 6M 2P | 1W 2S | Mentor a relief team in 12 hours, unlock service autonomy |
| Archive | 5M 2P | 1W 1S | Compare a returned record, protect a civic landmark |
| Frontier station | 8M 4P | 3W 2S | Projects a return area while connected, then becomes a relay |
| Public square | 3M | Local agreement | Host a council, festival or shared memorial |
| Tool library | 3M 1P | 1S | Loan equipment across two facilities with scheduled travel |

Every site has a service panel: inputs on hand, sources, outbound deliveries, labor, power, next production tick, queued orders and a **why idle?** link to the first unmet dependency. Never hide a missing input behind an unexplained efficiency percentage.

### A worked example of a good block

At 24 households, each six-hour interval costs 12 food and 12 water in mild weather. One kitchen plus one established garden covers food. The garden also needs two water, so one powered service falls two short. The player can assign a manual shift at a second site, negotiate a four-water delivery or install a second pump and sell the surplus. A two-water shortfall should produce a route decision the player can understand.

If the second pump is far away, a cart carrying eight water each interval may be cheaper than a road repair. Later the cart's return trip carries produce. The district gains more from a well-designed route than a blanket production bonus.

## 6. Economy, failure and long-term growth

### Resource model

Keep food, water, power headroom, available shifts and trust in the top bar. Show parts, material, fuel, care packs, scrap, produce and equipment inside the relevant panels. Research is earned by solving field problems, not by waiting for a point counter.

- At a district's six-hour service tick, consume ceil(households / 2) food and the same water. Add ceil(exposed households / 4) water during announced heat. Do not charge cooling twice.
- Each two rested households supply one labor shift, rounded down. Two opening field crews count as one shift each. Independent residents retain shifts for their own operations. Show a staffing preview for every arrival.
- Service tick order: finish deliveries, settle production using reserved recipe inputs, serve households, calculate shortages, update trust, reserve next inputs. No same-tick infinite conversion. Household supplies have a visible reserve floor before optional recipes.
- Check electrical capacity on every topology or generation change. Shed low-priority loads first. Generator fuel is prepaid in six-hour blocks. Store battery energy in integer watt-slot minutes. Cap charge and discharge. Solar and generators cannot draw free energy from their own output.
- Individual storage has limits. Supplies in transit do not count as delivered. Preserve overflow at origin. For each route expose delivered per interval, free space and expected arrival. Foot 4, cart 8, truck 24, bus 12 households or 12 cargo. Truck and bus consume one fuel per 6 km accumulated travel, with proportional accounting in meters. Show range before orders.
- Trust starts at 55 of 100. Keep a rolling ledger. A completed promise adds 4, one avoidably broken costs 5, an unmet essential costs up to 4 per interval depending on affected fraction. Cap recurring essential loss at 6 per interval. No double penalty for one incident. Above 70 unlock willing partners. Below 30 trigger a negotiation, never an unexplained production collapse.

### Non-depleting paths and recovery

A city needs sustainable sources for every essential. Unlock gardens, salvage sorting, power storage, training, an established tool exchange and care supply agreements before finite opening caches exhaust. A steward-run circular economy returns four scrap per 24 serviced households per day. A staffed workshop can fabricate a care delivery crate with two parts and one protected produce using a partner contract. A transit cooperative exchanges two material for two fuel per day. Later electric refits replace fuel with charging time. No need to expand forever for basic survival.

If stores run empty, offer a staffed emergency relief shift. It supplies one district with half its next essential demand, costs one crew's time, prevents simultaneous expansion and cannot be stockpiled or traded. Emergency manual repairs consume time instead of parts once per damaged critical site. A neighborhood can temporarily run a communal shelter at reduced comfort. These options prevent a lost save without rewarding deliberate collapse.

### Losing and recovering

First missed essential: show who is affected and exact recovery options. Second consecutive miss: reduced available volunteer labor in that block, reversible after one fully supplied interval. Third: offer relocation or local control. People move to another accessible settlement and retain history. Do not erase a population because a truck was late.

Standard defeat requires no functioning dispatch or partner refuge for 24 game hours after an explicit recovery warning. Allow restarting from the prior dawn or a pre-expansion snapshot. Story mode guarantees a partner refuge. Hard Seasons adds tighter reserves, a second simultaneous weather hazard and slower repairs. Never secretly alter map facts or remove telegraphs. There is no fail state based on slow progress alone.

### Delegation, the principal reward

A block becomes stable after two consecutive supplied intervals, one functioning local service and one reachable alternative source or emergency reserve. Appoint a steward and set **Keep local**, **Share excess**, or **Prioritize frontier**. Show their exact export rule. Once stable, local replacements and stock orders run automatically. A district asks for help only if the forecast crosses an exception threshold the player chose.

Districts progress visually from dark → answering → connected → self-running → helping others. The last state requires actually supporting another district. The most powerful reward is watching a convoy you never ordered arrive from a neighborhood you saved hours earlier.

---

## 7. The expanding horizon

### Geography and phases

Two miles means a **radius** of 3,218.688 m from the church. Its area is about 32.55 km². The current 1.21 km² square covers about 3.7% of that disk. Expand the geographic dataset before claiming the complete first act. Treat 2, 5, 10, 15 and 20 miles as maximum exploration envelopes. A five-mile push expands the envelope without demanding that players manually manage a full annulus.

Use a reviewed city coverage polygon plus authored inhabited districts to define victory. Clip outer sectors to relevant geography. If the last inhabited district is reached before 20 miles, end city reclamation there. If some remain beyond it, extend the appropriate corridor. Show water, undeveloped land and city limits honestly. Do not treat the international border as empty land or assume jurisdiction over Nuevo Laredo. A fictional neighboring community can cooperate by mutual agreement in the final act.

| Act | Reach | What changes | Target active play |
|---|---|---|---|
| I. The Remnant | 2 mi | Crews, reuse, first autonomous blocks | 2–3 h |
| II. Rush Hour | 5 mi | Sudden arrivals, transit, ownership | 4–5 h |
| III. A City of Islands | 10 mi | Interdependent districts, councils, grid | 5–7 h |
| IV. The Other Map | 15 mi | Conflicting returns, long routes, identity | 5–7 h |
| V. Two Miles Left | up to 20 mi or city completion | Coordinated recovery and final choice | 4–6 h |

The 20–28 hour target includes 20 primary operations, 8 optional stories and free planning. Never use mandatory idle timers to manufacture length. Each phase should end with the player doing something impossible in the preceding phase.

### How the player expands

1. **Listen.** Two adjacent sectors broadcast distinct clues. Show area, approximate intake, likely capability, hazard and at least one unknown. A survey can resolve one uncertainty at a time.
2. **Draw a corridor.** Place a frontier station in an adapted site and choose a receiving road. Preview likely destinations, shelter pressure, breakpoints and required deliveries. Allow a narrower opening.
3. **Prepare.** A normal opening requires 3 spare power, a connected station, a staffed reception site and one interval of demand for expected newcomers. Allow an explicit emergency override with a relief plan. Existing residents' protected stores remain visible.
4. **Choose how reality returns.** A narrow pulse recovers one useful block with low intake but stretches the route. A broad pulse brings back a coherent neighborhood and an immediate crisis. An agreement lets a local council run its own return with fewer volunteers and a guaranteed transfer obligation.
5. **Play the first ten minutes.** Time slows. Sound and color sweep back. Traffic resumes. Assign reception, route supplies, broker an agreement or stabilize a conflicting landmark. Let the player pause and plan. A missed objective results in a changed district, not a mandatory reload.
6. **Make it permanent.** Supply households for two intervals, establish one service and connect a fallback. The frontier station becomes a useful local relay. Once permanent, never wipe completed districts to create difficulty.

The first return is always possible with locally renewable inputs. Never place a needed tool exclusively behind its own gate. A player who chooses the less rewarding sector still has a longer local route to the same critical capability.

### Example of an actual frontier choice

A western corridor shows a cold store and 18–26 arriving households. An eastern one shows six households, a solar yard and a broken road. The player has 10 spare berths, 16 surplus water and one working truck. The west can solve spoilage immediately if the hall becomes a shelter. The east can power a second pump, but the truck will be unavailable during the repair. A third plan negotiates west-side self-government in exchange for a permanent share of cold storage. All three must be viable and leave visible differences two hours later.

## 8. Campaign script and playable operations

### Narrative spine

The Absence preserves fragments of the city in several incompatible states. A field of surviving records, objects and human recollections determines how those fragments reconnect. It can rebuild lost structures, but its most convincing evidence can be wrong. Printed plans preserve official structures. Neighbors remember informal additions and people absent from the records. The emotional question is who gets a place in the rebuilt city.

The player is the elected dispatcher. Keep the player largely silent. Use radio exchanges of one to three lines during ordinary play. Larger scenes are skippable and replayable from the archive. Never require a long conversation to keep supplies moving. Freeze danger during modal choices. Cast and incidents are fictional.

| Voice | Function and personal stake | How to write them |
|---|---|---|
| Mara Reyes, volunteer coordinator | Keeps the first household ledger. Her brother appears in two incompatible returns. | Practical, remembers names, asks who is still waiting |
| Tomás Vela, retired lineworker | Wants every district to survive a disconnected night. | Dry humor, speaks through tools and small observations |
| Inés Garza, transit dispatcher | Wants the bus network back before private fleets control movement. | Thinks in times, transfers and missed connections |
| Eli Moreno, student archivist | Notices physical changes before instruments register them. | Curious, concrete, occasionally wrong |
| Dr. Lucía Peña, systems researcher | Believes a synchronized return will prevent further contradictions. | Precise, revises her opinions in public when evidence changes |
| Ren Salas, representative of another enclave | Will share resources but refuses absorption into a central authority. | Warm and candid, insists that agreements name both parties |

### Twenty operations

Give each operation a short opening image, an actionable objective, one complication, two valid resolutions, a visible permanent consequence and a checkable completion flag. The first four use the same map continuously. From Act II onward allow the middle two operations per act in either order. If their tools are acquired early, honor them. No scripted theft of working equipment.

| # | Operation | Player action and complication | Payoff or persistent change |
|---|---|---|---|
| 01 | The orange towels | Play the first evening in §3. Pick the hall's first wing. | The first block lights itself. The hall bears its original banner throughout the campaign. |
| 02 | Water uphill | Deliver to two separated clusters through a bottleneck. Shift people closer, install storage or put a cart on a loop. | Unlock scheduled reserves. The group that received the first delivery volunteers later. |
| 03 | The quiet mile | Trace unanswered signals inside the original disk. Repair a repeater or build a chain of neighborhood radio desks. | Reveal the full two-mile boundary. Learn that one voice is still repeating 6:17. |
| 04 | A line in the dust | Keep a station powered while one normal service goes offline. Store power or negotiate relief. | The white line moves for the first time. A bus finishes a turn it began weeks earlier. |
| 05 | Rush hour | Clear three traffic conflicts as returned people arrive. Use pickup points or reopen a through road. | Bus dispatch and a new time reference. Arrivals think only seconds passed. |
| 06 | The keys | A family returns to a building supporting a clinic. Share the site, move the clinic with no missed interval or negotiate a lease. | Unlock rights agreements. The family or clinic later sponsors a district. |
| 07 | The long table | Two blocks need the same cold room. Schedule alternating deliveries or operate a shared public kitchen. | Food contracts, a festival and the first family photograph that changes between saves in the story archive. |
| 08 | Last bus home | Serve three pickup zones before heat peaks. Split the fleet or move shade to the final stop. | Transit automation. The final passenger carries a ticket from a route that never existed. |
| 09 | A city of islands | Reach Ren's independent enclave. Connect utilities, barter deliveries or agree to reciprocal emergency access. | First partner district. Its governance stays visible on the map. |
| 10 | The borrowed grid | Commission a ring of three essential sites. Deliberately isolate one link to prove resilience. | Load priorities, storage control and a city-level forecast. |
| 11 | Spare parts | Recover a workshop while the road to it is unusable. Move its tools by cart or establish a local training team. | Fleet refits or local fabrication first. Both eventually available. |
| 12 | The night shift | A heat surge overlaps planned generator downtime. Cooperatives can cover one gap. Keep essentials working until dawn. | The first voluntary relief convoy drives into Crossroads. An aerial reveal shows two versions of one street. |
| 13 | An address twice | Two households present identical keys. Investigate three physical records and arrange housing without deciding which people are real. | Unlock parallel claims and an archive comparison overlay. |
| 14 | What stood here | A vacant site can return as a former market or its newer apartment block. Rehouse affected people or retain a market elsewhere. | The chosen version becomes permanent. A mural remembers the other. |
| 15 | The map is listening | Change a harmless test structure using two records, then inspect the result at street level. | Reveal the reconstruction rule through interaction. The player learns how to protect a disputed site. |
| 16 | The second ledger | Two versions of Mara's brother arrive with different memories. One knows a missing corridor. The other knows its residents. | Keep both records or merge the public ledger while preserving personal testimony. Their trust changes the final assistance available. |
| 17 | The outer stations | Coordinate three sectors with different bottlenecks. Delegate at least one operation or establish an automatic backup for it. | Citywide emergency planning and a reliable long-distance link. |
| 18 | The exchange | A neighboring settlement offers the record needed for the last district. Send relief, share infrastructure or exchange archival evidence. | A reciprocal alliance decides whether the postgame has a partner route. |
| 19 | Two miles left | Reveal the final unreturned corridor, roughly two road miles long. Build a continuous service route while supporting the original church during a planned islanding test. | Volunteers from the first block take the lead. The dispatcher must decide how the last return works. |
| 20 | Everybody home | Execute one of three plans below. Play the return, handle the consequences, then walk the camera back to Crossroads. | Ending based on how people live, the final image, and a playable recovered city. |

### Major scenes

**The first return.** A bus rolls out of the white. Brake lights. Someone gets off with a grocery bag, takes two steps and stops. The next radio exchange comes from Inés.

> INÉS — “What day do you have?”
>
> DRIVER — “Thursday.”
>
> INÉS — “Which Thursday?”

Let the player route the bus before the next line. The clock on its dashboard reads 6:18. The city calendar shows elapsed in-game days. Never hardcode three weeks if the player took four days.

**The proof.** Eli pins a photo of a blue awning to the archive. The player selects between two dated photographs. Outside, steel brackets appear first. Then fabric unrolls across a building the player has known for hours.

> ELI — “I drew that stripe on the picture. I was nine.”
>
> MARA — “Was it on the building?”
>
> ELI — “Go look.”

Give control back immediately. The stripe is there.

**The return to Crossroads.** The first towel is faded. A resident is taking it down. The convoy passes. She folds it, places it in a supply box and sends it with them.

> TOMÁS — “Somebody's going to need a way to say they're home.”

### Finale — decisions made over the whole game

The city is saved when all inhabited districts are permanently connected or have chosen viable independence, essential services are covered for a day, and every displaced group has an accepted home or partner placement. No requirement to click every building. Make every missing condition jump to the affected place. Finish the campaign on any plan. Reopen earlier decisions through costly but achievable remedies.

| Plan | Playable final challenge | Consequence |
|---|---|---|
| One city | Hold a synchronized power reserve across three relays, use storage to survive the last load spike and complete one mass reception. | A continuous and efficient city. Incompatible building versions survive as records. People retain housing rights despite conflicting evidence. |
| A city of neighbors | Sequence independent pulses. Each council sets one condition. Coordinate two-way aid and temporary route closures. | A patchwork of districts with distinct histories. Permanent transfer hubs and a shared civic compact. |
| Leave a door open | Establish a protected archive at the final seam, house every remaining group and run a reliable service through alternating geography. | The inhabited city is safe. A small uninhabited research area remains open, preserving the possibility of other returns at a continuing service cost. |

Show three personalized street vignettes based on the hall, the first rights dispute and the most helpful district. End with people helped, households resettled, interruptions survived and aid delivered by autonomous partners. No universal morality score. Offer **Keep building**, **Replay the last decision**, and **New city seed**.

## 9. Side stories that make places matter

Offer these through environmental signs or radio. Each takes roughly 10–25 active minutes and leaves an inspectable prop or service. Expiration changes the outcome instead of deleting all content.

| Story | Setup and action | Lasting reward |
|---|---|---|
| Twenty folding chairs | Follow borrowed chairs through three blocks. Retrieve them or host a rotating supper. | Community meetings can move to an underserved block. |
| Ice cream at the end of the world | Save a freezer before the heat hits or turn the contents into a one-night street celebration. | A small cold chain or a permanent summer festival. |
| The wrong number | Connect callers who remember different street names by finding a shared landmark. | An alias layer helps future surveys. |
| The shade tree | A freight turnaround would remove the last cool meeting place on a block. Reroute or build a canopy first. | Pedestrian relief stop or a high-throughput dock. |
| The little library | Children are trading handwritten maps. Make a safe delivery circuit between three blocks. | A second clue when a district returns. |
| The silent scoreboard | Restore the lights for one evening by shifting flexible loads. | Residents continue games autonomously on surplus nights. |
| Haku and Howl | Two black cats keep appearing on separate delivery routes. Track sightings, then connect both households. | A tiny white chest tuft distinguishes one. They ride along on later deliveries. |
| Friday, again | A baker receives the same order every morning. Deliver it to its old address or invite the sender to the new market. | A bakery sign, a regular bread route and an early hint about records. |

## 10. Replayability and progression

### Capability tracks

Each capability requires a project, not XP. Unlock alternatives early and eventually permit all baseline tools. Give each district one civic specialization with a respec cost of one day of lost specialty output, never lost essentials.

| Track | First proof | Midgame tool | Late-game payoff |
|---|---|---|---|
| Mobility | Deliver on a return trip | Transfers and timetables | Regional convoy service |
| Power | Keep a service active through a cutoff | Solar, storage and priority | District islanding and shared reserve |
| Community | Fulfill a block agreement | Stewards and assemblies | Independent relief missions |
| Fabrication | Reuse recovered equipment | Trailers and mobile workshops | Local replacement supply chain |
| Memory | Resolve conflicting evidence | Compare historical states | Choose how multiple districts return |

### Scenario director

Author event definitions with prerequisite tags, excluded flags, lead time, escalating stages, affected links, multiple completion predicates and resolution text. Pick among eligible events from an independent seeded random stream. Prefer underused mechanics. Avoid the same family twice in a row and repeat named crises only in sandbox. At least one answer must be available from the current network and forecast budget. Record rejected events and reasons in debug mode.

Initial families: heat peak, washed-out street, single broken transformer, surprise intake, equipment owner returns, lost records, stalled buses, cold-room outage, volunteer relief, duplicated building, road that briefly leads to two places, and an unexpected neighborhood celebration. Positive events are essential. At least one in three ambient reports should offer opportunity or gratitude.

### Modes after the first release

Keep streets and actual footprints fixed. Vary fictional equipment, service outages, council priorities, weather, memories and route failures. Offer a calm restoration sandbox, a challenge with one working truck and a version where the oldest buildings return first. Share a seed and map version, never private player data. Defer arbitrary city import and multiplayer until the authored Laredo game is complete.

## 11. Art direction — a sunburned city coming back to life

Semi-realistic miniature architecture with the warmth of South Texas. The city has endured an impossible interruption. Cars stopped mid-turn. An abandoned grocery bag has spilled oranges into the road. Paper catches against a chain-link fence. People move furniture outside to catch a breeze. Keep most buildings structurally sound. Their ordinary appearance makes the impossible horizon unsettling.

### Paint the city in three states

1. **Stranded.** Chalky stucco, oxidized roof metal, pale concrete, sunburned grasses, muted mesquite green. Hard contact shadows, long low-angle light and occasional dust. A faded commercial sign is still the brightest object on its block.
2. **Working.** Tarps, cones, improvised ramps, hand-painted arrows, temporary tanks, orange work lamps and visible deliveries. Crews carry distinct shapes. One building gets one coherent set of props.
3. **Home.** Swept walks, umbrellas, laundry, painted shutters, food stands, buses, school pickup, warm windows lit in irregular groups. Some scars stay. Never recolor an entire conquered sector green.

| Role | Color | Application |
|---|---|---|
| Sunlit plaster | #D9C7AB | Walls and pale roof edges |
| Dust and brick | #A5674E | Weather, exposed material |
| Asphalt | #41484B | Roads with patched variation |
| Mesquite | #707955 | Regional vegetation |
| Deep evening | #152535 | Night ambient and interface |
| Marigold | #FFAA31 | Crews, dispatch, the first towel |
| Turquoise | #24CCBC | Water, open routes, restored services |
| Coral | #FA6552 | Urgent disruption, always paired with a symbol |
| Warm window | #FFDA88 | Human presence |
| The Absence | #F4F2E9 | Featureless pearl, cool indigo contact edge |

Use saturated color sparingly. Aim for approximately 70% quiet surfaces, 20% warm regional material and 10% purposeful accents. Base selection becomes an amber perimeter line and animated flag. Remove the solid orange box from normal play.

### Building renderer

- Use real footprint geometry, meter scale and recognizable setbacks. Preserve concave outlines. Generate flat parapets, gables on suitable rectangles, shade awnings, roof equipment and facade bays with stable seeded variation. Use plausible roofs only where the contour supports them. Flat fallback for complex geometry. A source height is an estimate of total height. Subtract roof rise before building walls.
- Exterior modules follow edge lengths and plausible street access. Avoid windows through corners, facade details on shared walls and props inside road lanes. Give converted buildings visual attachments keyed to the operating state. Storage tanks, repair bays and occupied patios should communicate function even with UI hidden.
- Use textured roughness, baked ambient occlusion, subtle vertex dirt near foundations, painted parking lines where mapped, road shoulders and weathered curbs. Break repetition with restrained material families. Avoid toy-like glossy cubes and generic piles of rubble.
- Give Crossroads an optional authored GLB shell, correctly pivoted and oriented. Keep the real polygon collider until an approved replacement exists. Fit a banner, portable lights, folding tables, supply racks, a hand-painted neighborhood board and a clock. Use user-supplied references for precise details. No invented real floor plans.

### Camera and events

Default to a low-distortion perspective camera at about 32° vertical FOV and 48–58° depression, north-up on reset. Smoothly rotate, zoom to the pointer and pan on the ground plane. Frame a crew at 35–80 m, a street at 100–350 m and the city as a simplified planning map. Ease between modes using hysteresis. Fade obstructing roofs while inspecting a crew. Never move the camera against an active drag. Show a return-to-last-focus button after every cinematic.

| Event | Visual sequence | Player information |
|---|---|---|
| First electricity | Relay flickers, a warm line moves down the circuit, windows come on room by room | Which buildings received power |
| Water restored | Valve indicator turns, tank level rises, a queue disperses | How much storage remains |
| Renovation | Measuring marks, temporary tarp, modular changes, workers remove cones | Current stage and remaining time |
| Scheduled delivery | Cart visibly loads, follows road, waits for unloading space | Actual cargo, route and delay |
| Heat | Slight distance shimmer, harder shadows, shade fills with residents | Heat exposure overlay available |
| Storm | Dust front, muted sun, damp road highlights and drainage flow | Predicted closures, never hidden danger |
| A return | Sound drops, pearl edge retreats, color fills from ground upward, suspended vehicles complete their motion | Receiving routes, affected homes and safe pause |
| Self-running district | Local flags appear, bus leaves, overhead network overlay fades | Steward reports normal service |

Render the Absence from a sector mask and world-space distance field. Its edge has a thin refractive ripple, drifting dust that stops abruptly and a weak echo of tomorrow's rooftops. No opaque white screen flash. A reduced-motion mode uses a quiet dissolve and disables shake, shimmer and fast sweeps.

### Lighting and performance presets

Use one warm directional sun, sky fill, contact shading and a limited shadow region near the camera. Fake distant lights with emissive windows and instanced pools on the ground. Reserve real point lights for selected foreground events. Apply filmic tone mapping, subtle restrained bloom on powered equipment and softened distance haze. Avoid permanent depth blur that conceals actionable streets. Never let post-processing wash out the white edge or dim the interface.

High: dynamic near shadows, contact shading, sparse particles and reflections only where useful. Medium: smaller shadow map, baked character shadows, fewer props. Low: no framebuffer post chain, blob shadows, simplified roofs, route ribbons and a capped pixel ratio. Keep gameplay identical.

### Sound and accessibility

First pass works silently. Design a mixer with separate interface, ambience, voice and optional music buses. Use only supplied or appropriately licensed audio assets. A silent fallback is mandatory. Sound cues always have visual equivalents. Planned ambience includes distant cicadas, canvas flapping, wheels on asphalt and neighborhood chatter. Let a restored block become audibly busier. No copied soundtrack.

Use scalable text, 44 px minimum touch targets, remappable shortcuts, high contrast, pause-on-event options, reduced motion, route patterns, subtitles, color-independent icons and an event log. Externalize all strings. Support English first and prepare idiomatic Spanish localization. Give local voices natural code-switching where character-specific. No caricature.

### Interface contract

- Top left: time, weather, speed and forecast. Top center: essentials with hours of cover. Top right: current objective and map layers.
- Bottom left: crew cards with status and route ETA. Bottom center: contextual actions with costs. Right inspector: selected site, expected outcome and second-best option. Close it without losing selection.
- Layers: services, roads, needs, civic agreements, records, frontier. Only one diagnostic layer at a time. Press and hold to compare before and after.
- Controls: drag to pan, right drag or Q/E to rotate, wheel to zoom, click to inspect, context click or explicit button to dispatch, Shift to queue, Space pause, 1/2/3 speeds, F follow, Home Crossroads, Esc clear. Touch: one-finger pan, tap select, second tap confirm, two-finger zoom and rotate. A gesture cannot also dispatch.
- Landmark naming, photo mode, street-level follow and before/after slider are rewards for restoration. Snapshot the original condition from data rather than storing a screenshot per site.

---

## 12. Technology and repository

**Choose Three.js + TypeScript + Vite.** Keep Three.js as the only world renderer. Phaser is suitable for a flat tile-based alternative. Combining it with this existing WebGL scene introduces a second camera, event system and resource lifecycle with little benefit. Use ordinary HTML/CSS for accessible panels. Use the included package lock and existing Three version initially. Add TypeScript and matching types, a unit runner such as Vitest, and Playwright browser tests. Keep third-party dependencies small and pinned. Configure modern ESM, strict typing and Vite's asset base for the deployment target.

The reference game Zombies Aren't Real is listed as using Odin and Sokol. Its published Python tooling prepares custom geographic data. Reuse the broad principle of offline preparation and lightweight runtime data. Write original simulation, art, renderer, interface and content. Its binary formats are unnecessary here.

### Proposed layout

Create modules as they become useful. One directional rule: UI issues commands, simulation owns state, renderer consumes snapshots. The simulation can be run with no browser or Three.js imports.

~~~text
two-miles-left/
  CLAUDE.md                     local build commands and standing conventions
  PROGRESS.md                   tested milestones and next step
  docs/
    GAME.md                     this specification
    decisions.md                intentional departures and playtest evidence
    map-provenance.md           data origins, releases, transformations
  legacy/                       original Crossroads viewer, unchanged
  index.html
  package.json
  package-lock.json
  tsconfig.json
  vite.config.ts
  scripts/
    geo/
      import_snapshot.py        starter JSON to stable game identifiers
      extract.py                bounded open-data selection
      normalize.py              projection, validation, deduplication
      roads.py                  topology, classes, crossings, access
      sectors.py                districts, adjacency, playable limits
      bake.py                   tiles, LOD, hashes and manifest
      validate.py               reports and coverage tests
      requirements.txt
    simulate.ts                 headless scenarios and pacing reports
    package-offline.mjs         static distribution, local launcher
  public/
    maps/laredo/v1/
      manifest.json
      overview/
      tiles/
      licenses/
    art/{buildings,props,people,vehicles,materials,ui}/
    audio/
  src/
    main.ts                     mount, resume and lifecycle
    app/{Game,Clock,Input,CameraController,Settings}.ts
    core/{Id,Random,Units,Commands,Events,Snapshot}.ts
    geo/{Manifest,Projection,TileCache,Footprint,Access,SpatialIndex}.ts
    sim/
      World.ts
      step.ts
      systems/
        Orders.ts               validation, reservations, rollback
        Movement.ts             graph travel, transfer points
        Work.ts                 jobs, completion, crews and shifts
        Logistics.ts            inventory, route planner, cargo ledger
        Utilities.ts            connected loads and batteries
        Households.ts           demand, relocation, work, heat
        Buildings.ts            adaptations, recipes and capacity
        Districts.ts            local autonomy and mutual aid
        Frontier.ts             survey, reception, permanence
        Director.ts             reports, weather, crisis limits
        Campaign.ts             objectives, branches and finale
    nav/{RoadGraph,PedGrid,Pathfinder,Reservations}.ts
    workers/{path.worker,mesh.worker}.ts
    render/
      Scene.ts
      terrain/{Ground,Roads,Decals}.ts
      city/{BuildingBatch,Facades,Roofs,Props,Visibility,Picking}.ts
      living/{Crowds,Fleet,Construction}.ts
      fx/{Lighting,Weather,Absence,Restoration,Quality}.ts
    ui/{Hud,Inspector,RoutePreview,Dispatch,Layers,Timeline,Archive,Menus}.ts
    ui/styles/
    content/
      buildings.json            recipes, capacity, upgrades
      balance.json              starting and difficulty parameters
      scenarios/crossroads.json
      campaign/act-01.json      one file per act
      stories/                  events, side quests, dialogue
      locale/{en,es}.json
    save/{Database,Serialize,Migrations,Recovery}.ts
    debug/{Inspector,ScenarioRunner,Metrics}.ts
  tests/{unit,integration,replay,visual,e2e,fixtures}/
~~~

### Core type boundaries

~~~ts
type Id = string
type EN = readonly [east: number, north: number]
type Resource = 'water'|'food'|'produce'|'material'|'parts'|'fuel'|'care'|'scrap'
type Inventory = Partial<Record<Resource,number>>
interface SiteGeometry {
  id: Id
  sourceRefs: string[]
  outer: EN[]
  holes: EN[][]
  heightM: number
  heightSource: 'estimated'|'surveyed'|'floors'|'fallback'
  areaM2: number
  accessNodes: Id[]
  tileId: Id
}
interface SiteState {
  id: Id
  status: 'unknown'|'observed'|'surveyed'|'recovered'|'adapted'|'online'|'entrusted'
  modules: Id[]
  agreements: Id[]
  stock: Inventory
  reserved: Inventory
  households: number
  servicePriority: number
  history: Id[]
}
interface DispatchOrder {
  kind: 'dispatch'
  id: Id
  tick: number
  crews: Id[]
  job: Id
  destination: Id
  via: Id[]
  cargo: Inventory
}
interface Operation {
  id: Id
  requires: Id[]
  startEvent: Id
  branches: {id: Id, conditions: Id[], effects: Id[]}[]
  failForward: Id
  checkpoint: boolean
}
~~~

Use runtime schema validation for maps, content and saves. Conditions and effects reference a typed registry, never arbitrary script evaluation. In production use integer minutes, meters or centimeters, energy and inventory counters with documented conversion. IDs are stable strings in serialized files. Compact runtime arrays can use indices.

### Deterministic update contract

1. Sort commands by scheduled tick and sequence. Reject invalid orders with actionable reasons. Disallow duplicate command IDs.
2. Advance movement and arrivals. Resolve blocked routes before cargo commits. Resolve deliveries and completed work once.
3. Recompute dirty connectivity and electrical priorities. Track actual service minutes. Complete scheduled recipes only with their inputs and sufficient operating time.
4. Resolve six-hour demand, labor, trust and delegation only at the appropriate boundaries. Refill reservations after essential coverage.
5. Process story triggers, reports, forecast, expansion and checkpoint conditions. Publish immutable changes and visual events.
6. Commit a replay hash at fixed intervals. Interpolate visuals independently of simulation. A particle or sound must never advance the world RNG.

Use separate seeded streams for map fiction, weather, director and cosmetic variation. Worker completion timing cannot determine outcomes. Request path computations in deterministic order, sort ties by stable IDs and hold the relevant tick until a required result is ready. Cap catch-up per frame and pause on hidden tabs.

## 13. Real geography from prototype to city

### Import the starter exactly once

The archive includes main.js, district.json, index.html, Preview.html, bake.py, pack.mjs, README.md, CLAUDE.md, package metadata and a Three.js license. The starter contains 858 footprints and 106 road records, not 106 unique named streets. Of those footprints, 840 use Microsoft estimates and 18 use fallback heights. Crossroads is a selected unnamed OSM outline with an estimated height of 5.04 m. The alternate Microsoft outline covers more area. Keep the choice editable.

Snapshot origin is approximately longitude −99.4692825741, latitude 27.5920705219. Always read the full precision origin from JSON. Building fields are id, ring, height, estimatedBy. Road fields are id, name, width, points. Vertices are [east, north] meters. Rings close implicitly. Game space is (east, elevation, −north). One world unit equals one meter. For Three.Shape use (east,north), extrude along positive Z, rotate X by −π/2. Always test north and the axis of extrusion with a visible compass.

Import script must verify the starter checksum, bounds and counts, enumerate invalid polygons, calculate true polygon centroids and area, and join each scenario alias with an explicit source snapshot version. Preserve legacy ms-N keys only inside the alias map. They were assigned in iteration order. A changed file can silently redirect them to another house. Store the source key and reviewed fallback geometry match. If a match becomes ambiguous, flag for review. A road ID can produce several clipped polylines. Add a component index.

### The full-city bake

1. Define center, desired radius, real city coverage polygon, buffers and exclusions in a versioned configuration. Run one command per envelope. Produce a map report and data credits on every build. Never rely on the starter's hardcoded 550 m clipping or fixed source URL to cover the city.
2. Fetch permitted regional extracts of OSM roads, water, public land use and available footprints. Use Microsoft Global ML Building Footprints or Overture Buildings and Building Parts to supplement sparse areas. Prefer published bulk sources for the full bake. Avoid per-player live geocoding and repeated large calls to public OSM services. Do not scrape map provider imagery or import protected 3D meshes.
3. Record release, URL, license and feature provenance for each layer. Use a metric projected CRS such as WGS 84 / UTM zone 14N for the large-area bake, with a shared local origin. Account for grid rotation and scale. Reproject the starter using its inverse scale factors 98,730 and 110,810 m per degree before combining, or treat the new bake as a new map version with reviewed correspondences. Do not directly concatenate coordinates.
4. Repair invalid geometry, preserve holes, split multipart shapes with parent IDs and suppress duplicates by overlap plus review. Do not discard every building that merely touches another. Prefer reviewed outlines and matched heights. Use building parts instead of rendering both a parent solid and its parts. Keep uncertain values explicitly labeled.
5. Snap authentic shared road nodes and split links at valid junctions. Preserve bridges, tunnels, access restrictions, disconnected crossings and directionality from source. Starter polylines have limited metadata. Treat crossovers as provisional and expose a review layer. Add fictional walking connectors for gameplay only when visually plausible. Never draw paths through walls.
6. Choose a point near an accessible edge for each site. Test several candidates against buffered footprints. Connect one primary and one optional fallback entrance. Record unreachable clusters separately. Validate church-to-opening-site paths both ways. A road crossing the same tile twice still has one connected identity.
7. Package 256 m tiles with a shared index. A cross-tile building belongs to one owner and is referenced by intersecting neighbors. Retain full outlines, never cut off a roof at tile boundaries. Save geometry separately from scenario state. Generate a low-detail overview with simplified blocks, network edges and district summaries. Include adjacency, bounds, counts, release IDs and integrity hashes in manifest.json.
8. Use JSON for initial development. Upgrade large geometry payloads to local binary arrays with versioned headers and compressed transfers only after measuring. Use tile-local integer centimeters in signed 32-bit storage, never globally quantized 16-bit values. Keep game saves independent of the rendering format.
9. Compare coverage, duplicate count, missing roads, unreachable sites, height confidence, crossing quality, tile seams and rendered sample views. Every critical mission site must be reachable. If an input is missing, mark the actual playable extent and keep that campaign gate unavailable in development. Do not fill missing districts with an unlabeled random city.

### Navigation and scale

Route vehicles on a weighted street graph. Route walking crews on that graph plus a local 2 m occupancy grid for approaches. Inflate walls by actor radius, honor holes and block diagonal corner cutting. Maintain grids only for loaded tiles. Use A* with a lower-bound distance heuristic, route cache keyed by graph revision and travel class, and dirty-edge invalidation. Queue capacity at docks. Use travel time and throughput at intersections for congestion. Prevent circular waits with ordered reservations and an explicit retry timeout.

Faraway shipments remain scheduled records on real routes. On zoom-in, place the correct vehicle at its current route distance. A distant district can use aggregate households but must retain actual inventories, event clocks, cargo reservations, route capacities, power and decisions. No global per-pedestrian pathfinding. Never simulate a permanent whole-city 2 m grid.

### Make large maps affordable

Render the nearest 1–2 tile rings with facade modules and people, mid-distance roofs and vehicles with simplified materials, and far districts as merged silhouettes or map symbols. Batch buildings by tile and material. Use per-vertex site IDs or a face-range lookup for picking. When a tile unloads, dispose GPU buffers, release subscriptions and preserve game records. Stream a small perimeter ahead of the camera. Use an LRU cache with a measured byte budget. Keep a floating render origin if precision requires it.

Profile first on the 858-building starter, then a real two-mile disk, then the largest active frontier. Initial targets: 60 fps at 1080p on a midrange desktop and stable 30 fps on a representative phone on Low. Target 16.7/33.3 ms frame times, a simulation tick under 5 ms on the reference desktop at normal load, under 250 common-view draw calls and no persistent heap growth after sustained travel. These are budgets to test, not claims. Report actual hardware, frame percentiles and loaded counts.

## 14. Saves, debugging and packaging

- Autosave every five active real minutes, each dawn, before a return and after a major decision. Keep three rotating autosaves, three pre-return checkpoints and named manual slots. Never overwrite the only good save. IndexedDB with atomic transactions for browser play. Offer export and import of a versioned save file with size, schema and content validation.
- Header includes game version, schema version, map release and hash, scenario, tick, seeds and RNG states. Payload includes inventories, orders, reservations, vehicle positions, district agreements, household cohorts, service timers, event state, choice flags and reference IDs. Rebuild meshes and caches. Pause during migration. Back up older versions. Reject incompatible geography with a useful message rather than silently remapping homes.
- Provide deterministic debug scenarios: empty stores, all routes closed, incoming bus, two copies of one claim, brownout, district in autonomy, final convoy and worst-case zoom. Add overlays for access nodes, path costs, service thresholds, energy, district boundaries, source IDs, tile load and retained memory.
- Capture local-only playtest metrics with an opt-in export. Include idle spans, orders per minute, repeated manual actions, mission timestamps, most ignored buildings, starvation cause and recovery. No background analytics by default.
- Keep Vite dev and production builds working. Document Node version and the actual scripts. Run npm ci, npm run typecheck, npm test, npm run build and npm run test:e2e after implementing them. Update the old packer deliberately. A full streamed build needs local HTTP or a packaged desktop launcher. An HTML file opened via file:// cannot reliably stream separate assets. Retain a self-contained starter preview if useful. Verify a disconnected launch from the supported distribution.
- Show attribution in an accessible map credits control and full credits page. Preserve the supplied license notices and make the relevant derivative map database and required notices available with the release. Review each added source's attribution and redistribution terms. Separate original code, art, fiction and map data in the manifest.

## 15. Implementation order and playable gates

Make the smallest playable version of each step before generalizing. Keep all completed play paths usable. Every milestone ends with a build, reproducible test and short record of what can actually be played.

| Gate | Build in this order | Must be playable before moving on |
|---|---|---|
| 0. Preserve | Launch current viewer, inspect snapshot, copy baseline, create strict TS shell and importer. | Original and new view show the same church, north orientation and footprint count. |
| 1. One trip | Camera and selection, simulation clock, one crew, reachable exterior points, loaded cart return and visible stock. | Click Blue Door, watch a crew travel, collect eight water and deliver it exactly once. Pause and resume mid-trip. |
| 2. Two needs | Second crew, handcart, reservations, generator, shelter, radio, forecast, emergency option and save. | Players can solve the first evening in two distinct orders. Reload in transit and get the same result. |
| 3. One self-running block | Hall choice, visual modules, demand, routing, power priorities, delegation and first street celebration. | First 35–45 minutes work in the supplied square. A service repeats without intervention. No fabricated exterior geography. |
| 4. First horizon | Bake the full two-mile data, scout sectors, add civic agreements, first boundary return and first four operations. | The city grows in place with no reset. The player can recover after a bad opening choice. |
| 5. Transit | Bake to five miles. Bus scheduling, ownership disputes, cold chain, congestion and operations 5–8. | A returning rush hour is resolved in two different ways. Travel costs can be inspected. |
| 6. Distributed city | Expand to ten miles. Implement district autonomy, electrical islands, cooperative exchange and operations 9–12. | Simulate 24 hours with a disconnected district. Its fulfilled agreement still produces the right relief convoy. |
| 7. Memory | Expand toward 15 miles. Add record overlays, alternate geometry, claims and operations 13–16. | A previous choice changes one physical street without invalidating saves or stranding occupants. |
| 8. Reclamation | Complete relevant geography, eight side stories, operations 17–20, three end plans and postgame. | Each ending is reachable on a traceable save. City completion excludes empty land and respects partners. |
| 9. Release | Performance, visuals, input, localization, credits, migration and offline packaging. | Complete a fresh install, full run, recovery from interrupted save, phone controls and disconnected launch. |

### First Claude Code session checklist

1. Start the current viewer. Write a data audit listing the eight scenario keys and verify their geometry. Add a test that fails if the church changes unexpectedly.
2. Reuse the working camera while replacing static click handling with a site command. Generate a walkable route from the church exterior to Blue Door. Show both endpoints, cargo and ETA.
3. Implement a pure step function and the first inventory ledger. Two foot crews can bring four units each, or make one return with the completed cart. For Gate 1 only, give the single test crew a cart so the eight-unit fixture is possible. Remove that fixture advantage in Gate 2.
4. Draw people leaving the awning, following the selected path, pausing to pick up a load and returning. Set the church water count to 20 after a full eight-unit delivery if no consumption occurred. Check Blue Door holds zero.
5. Add a repeatable headless test for that trip, a double-click test and a browser screenshot. Update PROGRESS.md. Continue with Gate 2. Do not equate passing the first test with completing the game.

---

## 16. Test the game, not just the code

### Correctness suite

| Test | Required result |
|---|---|
| Geometry | Concave L shape, courtyard, multipart, north sign and seam-crossing sites remain correct. Church renders once. |
| Dispatch | Two crews cannot reserve the same final crate. Cancel before and after pickup, reroute and save during handoff without duplication. |
| Pathfinding | A crew never walks through a building, into the white or across a grade-separated overpass. An isolated target explains why. |
| Food | 24 households require 12 food and 12 water in mild weather. An active garden adds 2 water. A missed delivery produces a visible deficit. |
| Power | A 3W source cannot satisfy two 2W loads. Confirm the chosen priority and actual battery discharge. |
| Stable block | Two supplied intervals plus a backup and a service unlock stewardship. No unwanted auto-export below local floor. |
| Replay | Same seed and commands produce equal snapshots at fixed ticks across pause, speed changes and save/reload. |
| Expansion | Narrow, broad and negotiated returns have distinct outcomes. No duplicate households, geometry or stock when revisiting. |
| Fail forward | Exhaust opening parts, lose a road, miss a rescue, lose power and try every recovery option. No unwinnable hidden state. |
| Endgame | Run each finale with a different hall choice. Returning to postgame preserves civic rights and route changes. |
| Accessibility | Play with sound disabled, reduced motion, touch controls and 150% UI scale. No action depends only on color. |
| Soak | Run a simulated week and repeatedly traverse districts. Check ledgers, route queues, memory and worker disposal. |

Write a ledger assertion per resource: opening stock plus real production and imports minus consumption and exports equals final stored, carried and staged quantities. Reserved goods are a subset of stored goods. Apply a second identity to household counts including waiting, moving, housed and partner placements.

### Is it fun?

Test a rough build with at least five unfamiliar players before expensive city art. Watch without teaching. Give them a one-sentence goal: “Get this street through tonight and make tomorrow easier.” Ask what they were trying to do, what they sacrificed and what they want to try next.

| Observation | Initial target | If it misses |
|---|---|---|
| First meaningful order | Most players within 60 seconds | Reduce UI, start closer and highlight a destination in the street |
| First payoff | Visible within 90 seconds of dispatch | Shorten pickup/setup and show the cargo moving |
| Strategic variety | Two opening plans succeed without hidden help | Remove the dominant reward or improve alternate access |
| Passive waiting | No forced wait above 45 seconds when an action could matter | Add skip, forecast or a parallel opportunity |
| Repeated chores | Same route needs at most two manual trips before an automation offer | Make delegation earlier and explain capacity |
| Understanding | Players can explain the current shortage and point to its source | Improve forecast, map links and receipt history |
| Attachment | Players remember a place or household without a prompt | Give it a recurring face, physical change or later favor |
| Desire to continue | Players can name the next place they want to recover | Reveal a concrete opportunity beyond the frontier sooner |
| Late-game load | At least 80% of routine deliveries happen without orders | Improve local scheduling and exception thresholds |

Run three headless policy baselines: compact utilities, neighborhood agreements and mobile recovery. Compare outcomes under identical seeds. Then play real sessions. Bots expose broken economics but cannot establish fun. Measure the active duration of each operation, count repeated tasks and cut filler even if the campaign ends shorter than planned. Expand with new decisions and consequences where needed.

### Things to cut before compromising the core

Cut procedural interiors, individual citizen inventories, voice acting, online play, full weather fluid simulation, arbitrary city imports and street-level driving first. Keep recognizable neighborhoods, meaningful reuse, physically visible deliveries, player-chosen expansion, delegation, the first return and the final drive home.

## 17. Provenance and handoff

- Local source: Crossroads-Laredo.zip. Start with its district.json and preserve its credits. The supplied viewer is the starting point for the camera and geography only.
- [Official Crossroads site](https://thecrossroads.org/) and [selected OSM geometry](https://www.openstreetmap.org/way/739703075).
- [OpenStreetMap copyright and attribution](https://www.openstreetmap.org/copyright), [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), [Overture building schema](https://docs.overturemaps.org/schema/reference/buildings/building/) and [Overture source attribution](https://docs.overturemaps.org/attribution/).
- [Published map preparation reference](https://www.jogamedev.com/zar-map-data.html), [Odin games listing](https://odin-lang.org/games/) and [Three.js Shape](https://threejs.org/docs/pages/Shape.html).

**Final standard** — At the end, the player can point to a street and tell you what happened there. They remember who answered first, what they had to give up, how that block learned to run itself and where its people went to help. If every building can be replaced by a square icon without losing anything, revisit the design before adding more territory.

