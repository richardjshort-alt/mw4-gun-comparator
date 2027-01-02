# How the simulator and recoil paths work

Moved here from the page, which now keeps only short notes.

## Fight simulator

Each gun's own aim follows three things. Recoil path is GGRanked's 30-shot spray of the bare gun, changed by the attachments. Spread is your own hand wandering. It is the same with every gun, so only the guns' recoil sets them apart. Bullets go exactly where the sights point: there is no extra scatter per bullet. First-shot aim is how far off you are when you start firing.

Your recoil control does three jobs. First, a hold: you pull straight down from the first shot. Guns climb fastest at the start of a spray and then slow down, so the pull starts hard and eases off. The Recoil control slider sets how close you are to the gun's exact climb rate, and each fight your direction is off by up to 5° either way. That steady pull is the easy part. A sudden sideways jump is the hard part: you can't counter it until you have seen it. Second, memory: Pattern knowledge sets how much of the sideways movement you counter before you see it. It starts at zero, except 20% for Pro. Third, reactions: you judge where the sights are and where they are heading, then correct in one quick burst and adjust your hold to match. The first correction takes your full reaction time. Later ones come about a third sooner, because you're already following the gun, but you can only start a new one every 1.5 reaction times. You leave the aim alone while it's on the chest and staying there. Precision sets how much of the error each burst fixes and how much the stick strays from what you intended, and harder pulls stray more. If a gun changes direction before your next correction, you carry on the wrong way for a moment. That's why untrained players can swing wider than the gun does by itself.

That means 100% recoil control still leaves some error, and a winding path costs more than a straight one. Error grows with distance. Shots that leave the body are misses, and an empty magazine means a reload, up to three magazines.

Aim point. Middle is the middle of the chest, Upper torso is just below the neck, Low is the stomach and Head is the centre of the head. Best for each gun tries about 45 points on 400 of the simulated fights and keeps the one with the fastest average kill. It picks again for every gun, distance, health and setting. It often lands low, or to one side, because the gun climbs and drifts away from where you start. You correct your aim once the sights leave the part you aim at, so aiming at the head means correcting smaller errors.

A steady drift is easy: once noticed, the player cancels most of it. The player judges the drift over about 0.4 seconds (two reaction times), so they follow where the gun is heading and don't chase a quick wobble. Tracking studies show people do the same: chasing something faster than they can follow only makes it worse. A change of direction costs shots, because the player still expects the old one. It only shows when the turn is big enough to leave the body at that distance.

Aim assist softens recoil up close. It takes 60% off every gun's climb and side-to-side at 5 m or closer, fading evenly to nothing at 35 m, the same for every gun. The Aim assist slider changes the 60%; use 0% for a mouse.

Recoil past round 30 is an estimate: the climb carries on along its curve and the side-to-side continues at 40% strength, which matches two full-magazine captures (AXION, PATRIOT XMR).

Assumptions, not measurements: the starting slider values, the Untrained, Average, Good and Pro settings, how often you correct and how soon (taken from studies of hand and joystick tracking, not shooters), a 100 ms stick movement for each correction, how strong aim assist is and where it ends, a target that stands still, body size, an 80° horizontal field of view while aiming (what guides give for the Independent ADS setting with iron sights or a 1x optic), a hand that wanders one way for about 0.43 seconds, by the same amount with every gun, and reaction times that vary by 20% from fight to fight. Sprays stop at 30 shots, so longer sprays carry on with the swing repeated.

Same aim for all is the earlier version. Every gun gets identical shots inside the aiming circle at every range, so only damage and fire rate separate them. Shots outside the circle are redrawn. The "If every shot hits" chart leaves out misses, so it is faster than both.

## Recoil paths

Recoil trajectories are GGRanked's sprays of the bare gun, turned into wall slats (1 slat = 1 horizontal wall groove; 0 = vertical wall seam) and multiplied by the vertical and horizontal recoil each build keeps. Checked against CODMunity's bare and meta recordings of 13 guns, this lands within about 8 points of the recorded change in climb on average (sideways drift: about 17). The spread band shrinks less than recoil does, as it does in those recordings. Untick GGRanked patterns to see your own five wall traces instead; the other guns then have no pattern.

How the sprays were checked (`validate_sprays.py`): GGRanked measures in degrees and your wall in slats. Your five traces give 1.59 to 1.64 slats per degree, so one scale (1.62) fits them all. With that scale, six guns that played no part in setting it land within 5% of CODMunity's recorded climb on average (worst 10%) and 0.4 slats of its drift. Scaled by CODMunity's listed builds, they land within 10% of its recorded builds (worst 16%). Running your AXION and M4 on GGRanked's sprays instead of your traces gives the same kill time at 25 m to within 5 ms. HAN 86, PATRIOT XMR and KASTOV 762 differ by 39 to 67 ms, mostly because GGRanked also knows when each shot lands on the path.

## Actual TTK

**Actual TTK** is the simulated kill time, misses and reloads included, averaged over the usual distances for its type. Every AR is tested at the same distances, and so is every SMG and every LMG (the owner's choice, 2027-01-01). Each Warzone gun runs 400 fights at 7 distances. A fight longer than 2 seconds counts as 2 seconds, because by then someone has usually got away or joined in. Without that limit, a few hopeless long-range fights decide an SMG's average.

Skill, health and aim settings carry over from the other pages. 

The Overview scores each gun from 0 to 100 on four things, against all 18 guns: actual TTK, mobility, accuracy and damage per clip. They are never added into one overall score, because there is no right way to weigh them against each other.

### How far away fights happen

An **estimate**. No site, and neither Raven nor Activision, was found to publish how far away Warzone kills happen (searched 2027-01-01). Inputs are in `data/engagement_ranges.json`:

1. **Class averages from PUBG match records:** ARs about 26 m, SMGs 17 m, LMGs 31 m. It is another battle royale, so treat these as a stand-in.
2. **Resurgence is 8% closer** than Battle Royale, from PUBG's small map against its large one.
3. Distances spread around the average with a long tail (gamma, shape 2), from 1 to 80 m.

Multiplayer has no such data and still uses 6 m (45%), 25 m (35%) and 47 m (20%).

## My gun

You type your hit rate at 10 to 50 m for each gun. Between two numbers the page draws a straight line. Past your last number your accuracy keeps falling by the same share for every metre. Kill time then counts your misses and reloads exactly, and stops at 2 seconds, like the main score. Every gun is averaged over the same spread of fight distances, so an SMG and an AR are compared in the same fights. The average distance is an estimate; move the slider if yours differs.
