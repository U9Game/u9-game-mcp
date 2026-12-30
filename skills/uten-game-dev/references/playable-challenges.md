# Playable challenges

Use only the sections that fit the game. For a design brief, describe the choice and how to test it. Run the checks on a build when implementation is in scope. Keep existing permission and budget limits. These checks work offline.

## A route the player can recover from

Measure the controller before placing obstacles. For a jump, mark the last safe takeoff and the landing range with a short tap and a held press. For a room, walk the largest actor through its narrowest gap with the real collider. Give the player a safe place to learn a new rule, then change one constraint that makes the next decision different.

For keys, one-way doors, puzzle moves or limited stock, check what the player can still do after spending the last resource. Export a small finite graph from the game's legal transitions. Give each distinct combination of location, inventory and switches its own state. Each edge holds the source state, one player input and the resulting state. Include real undo or checkpoint recovery. Omit a full reset when testing whether the current attempt can be saved.

For example, a player can clear a canal lock or spend the only key on a shortcut. Save this as `graph.json` to try the checker.

```json
{
  "start": "dock",
  "goals": ["canal open"],
  "edges": [
    ["dock", "take key", "dock with key"],
    ["dock with key", "open lock", "canal open"],
    ["dock with key", "unlock shortcut", "island without key"],
    ["island without key", "wait", "island without key"]
  ]
}
```

Run `python scripts/check_routes.py graph.json` from the Skill folder with the path to the export. This example has a winning path and a trapped branch. Replay `softlock_example.inputs` in the game. Let the player recover the key on the island, export again and replay both routes. A shortcut that returns the key changes the decision into a time tradeoff.

- Exit 0 means every reachable state can reach at least one terminal goal. Check `unreachable_goals` separately for required endings.
- Exit 1 flags a trapped state or no winning path. Exit 2 means the export could not be checked.
- This checks the supplied graph. A partial trace can omit an escape. For random outcomes, a possible win says nothing about its likelihood. For deliberate loss states test the intended retry route. Skip this check for unbounded or open-ended play.

## Fair encounters and enemy behavior

Design the player's answer first. A charging guardian plants its feet and points its shield down a lane. Give the player time to step aside or draw the charge into a pillar. Lock the direction when the wind-up ends. A missed charge exposes the flank long enough to act. In the next phase change where safety lies while keeping the signal recognizable.

Check the first visible cue, last successful input, first damaging tick and recovery end against the simulation clock. Compare a dodge on each side of the cutoff. If a valid dodge fails at low frame rates, inspect input sampling, update order and swept collisions before lengthening the warning. A tracking attack needs an observable rule for when tracking stops.

Give an enemy a reason to chase, lose the target and search the last known location. Walk behind cover, leave range and return. Check sight and path separately. A wall can block a strike even when a route around it exists. For a non-piercing attack, sweep the actual striking shape to the target on the active tick. Resolve the first blocking surface before applying damage. Compare open ground, a solid wall, a corner and cover entered on the last tick. If several enemies can attack, leave at least one reachable response when their warnings overlap.

## Effects that match the outcome

Use the resolved gameplay event to drive impact art, sound and shake. Key a hit by attack instance, intended hit index and target. A single swing crossing two colliders on one target deals one hit. An intentional second pulse can deal another. Cancel pending hits and delayed feedback on interruption or restart.

For 2D attacks align the support foot and tool pivot across poses. Mark contact on the animation timeline and check it against the active hit window after scaling or mirroring. For 3D effects attach the trail to the moving weapon and place impact at the actual surface contact. Stop trails across teleports. Keep camera shake separate from aiming and collision.

Replay the same input and seed with effects on and reduced. Compare warning, contact and recovery frames at the same camera position. Check the next hazard and safe route with sound muted on a narrow viewport. If effects hide the next choice, shorten the bright tail or move particles behind the actor. Compare peak frame time on the same device and confirm that damage, timing and rewards match. Record observed differences and untested cases with the existing playtest evidence.
