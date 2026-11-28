# The example function below keeps track of the opponent's history and plays whatever the opponent played two plays ago. It is not a very good player so you will need to change the code to pass the challenge.

MOVES = ("R", "P", "S")
BEATS = {"R": "P", "P": "S", "S": "R"}  # move that defeats a given move


def _abbey_move(values):
    """Given every move abbey has received, predict what abbey will play."""
    # Abbey replaces the empty first play with "R" before storing it.
    history = ["R" if value == "" else value for value in values]
    counts = {first + second: 0 for first in MOVES for second in MOVES}
    for i in range(len(history) - 1):
        counts[history[i] + history[i + 1]] += 1

    previous = history[-1]
    options = {previous + move: counts.get(previous + move, 0) for move in MOVES}
    guess = max(options, key=options.get)[-1:]
    return BEATS[guess]


def _mrugesh_move(values):
    """Given every move mrugesh has received, predict its next play."""
    last_ten = values[-10:]
    most_frequent = max(set(last_ten), key=last_ten.count)
    return BEATS.get(most_frequent, "R")


def _quincy_move(opponent_moves):
    """Find the period in quincy's cycle, then extrapolate it."""
    seen = list(opponent_moves)
    for period in range(1, min(10, len(seen)) + 1):
        if len(seen) - period >= 1 and all(
                seen[i] == seen[i + period]
                for i in range(len(seen) - period)):
            return seen[-period]
    return seen[-1] if seen else "R"


def _recent_move(opponent_moves):
    """Fallback: play against the opponent's own most common recent move."""
    recent = list(opponent_moves)[-10:]
    if not recent:
        return "R"
    return BEATS[max(set(recent), key=recent.count)]


def _current_values(state, bot, my_moves):
    """All plays the given bot has received up to and including this round."""
    start = state[bot + "_start"]
    saved = state[bot + "_values"]
    previous = saved[:start] if start is not None else saved
    return previous + [""] + list(my_moves)


def _remember_values(state, bot, my_moves):
    """Save this match's plays for a bot we believe we are facing."""
    saved = state[bot + "_values"]
    start = state[bot + "_start"]
    if start is None:
        start = len(saved)
        state[bot + "_start"] = start
    del saved[start:]
    saved.extend([""] + list(my_moves))


PREDICTORS = ("kris", "abbey", "mrugesh", "quincy", "recent")


def player(prev_play, opponent_history=[], state={
        "my_moves": [],
        "abbey_values": [],
        "abbey_start": None,
        "mrugesh_values": [],
        "mrugesh_start": None,
        "scores": {},
        "guesses": {},
}):
    """Return the next move, given the opponent's previous move."""
    if prev_play == "":
        # Each match starts with an empty previous play.  Reset match-only
        # state, but keep the long-term memories of abbey and mrugesh.
        opponent_history.clear()
        state["my_moves"] = []
        state["abbey_start"] = None
        state["mrugesh_start"] = None
        state["scores"] = {name: (0.1 if name == "kris" else 0.0)
                           for name in PREDICTORS}
        state["guesses"] = {}
    else:
        opponent_history.append(prev_play)
        actual = opponent_history[-1]
        for name, guess in state["guesses"].items():
            state["scores"][name] = (0.9 * state["scores"].get(name, 0.0)
                                     + (1.0 if guess == actual else 0.0))
        state["guesses"] = {}

    my_moves = state["my_moves"]
    predictions = {
        "kris": BEATS.get(my_moves[-1], "R") if my_moves else "R",
        "abbey": _abbey_move(_current_values(state, "abbey", my_moves)),
        "mrugesh": _mrugesh_move(_current_values(state, "mrugesh", my_moves)),
        "quincy": _quincy_move(opponent_history),
        "recent": _recent_move(opponent_history),
    }
    state["guesses"] = predictions

    best = max(PREDICTORS, key=lambda name: state["scores"].get(name, 0.0))
    move = BEATS[predictions[best]]

    if best in ("abbey", "mrugesh"):
        _remember_values(state, best, my_moves)
    my_moves.append(move)
    return move
