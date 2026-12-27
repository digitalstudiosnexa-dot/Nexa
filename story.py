"""What the video can show. Gemini may only use these actions; scene_assets.py draws them."""

ITEMS = {"kite": "kite", "chair": "chair", "leaf_blower": "leaf blower", "balloon": "balloon"}

# action: (what the viewer sees, shortest length in seconds)
ACTIONS = {
    "stuck_in_tree": ("the man looks up at the item stuck high in a tree", 4.5),
    "jump_and_miss": ("he jumps for the item, misses badly and lands on his backside", 4.5),
    "fetch_ladder": ("he walks across the yard and picks up a ladder", 4.5),
    "ladder_too_short": ("the short ladder leans on the tree, far below the item", 4.2),
    "ladder_on_chair": ("he stands the ladder on a chair and climbs it", 4.2),
    "chair_tips": ("the chair tips over and he falls to the grass", 4.2),
    "tie_one_balloon": ("he ties one balloon to his belt", 4.0),
    "balloon_too_weak": ("he hops with one balloon but cannot lift off", 4.0),
    "tie_many_balloons": ("a hundred balloons pop onto his belt", 4.8),
    "shoot_past": ("he rockets up past the item", 4.5),
    "leaf_blower_steer": ("floating high, he steers with a leaf blower", 4.2),
    "blown_across_town": ("floating, he flies across the whole town", 5.5),
    "pop_balloons": ("he pops balloons one by one and sinks", 4.8),
    "land_on_tree": ("he lands in the top of the tree next to the item", 4.5),
    "both_stuck": ("he and the item are both stuck in the tree", 5.5),
    "shrug": ("he shrugs at the camera in the yard", 3.5),
    "walk_to_house": ("he walks toward his house", 4.0),
}

SHOWCASE = {
    "title": "The stuck kite",
    "item": "kite",
    "beats": [
        ("stuck_in_tree", "Your kite is stuck in a tall tree."),
        ("jump_and_miss", "So you jump for it, and miss badly."),
        ("fetch_ladder", "So you grab a ladder."),
        ("ladder_too_short", "But the ladder is far too short."),
        ("ladder_on_chair", "So you stand it on a chair."),
        ("chair_tips", "But the chair tips, and down you go."),
        ("tie_one_balloon", "So you tie a balloon to your belt."),
        ("balloon_too_weak", "But one balloon can't lift you."),
        ("tie_many_balloons", "So you tie on a hundred more."),
        ("shoot_past", "Now you shoot straight past the kite."),
        ("leaf_blower_steer", "So you steer with a leaf blower."),
        ("blown_across_town", "But you blow yourself across the whole town."),
        ("pop_balloons", "So you pop the balloons, one by one."),
        ("land_on_tree", "You land on top of the tree."),
        ("both_stuck", "Now you and the kite are both stuck."),
    ],
}
