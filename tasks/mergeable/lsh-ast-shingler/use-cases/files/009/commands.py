def handle(line, player):
    match line.lower().split():
        case []:
            return "Say something."
        case ["look"]:
            return player.room.describe()
        case ["go", ("north" | "south" | "east" | "west") as direction]:
            return player.move(direction)
        case ["take", *words] if words:
            return player.take(" ".join(words))
        case ["drop", item]:
            return player.drop(item)
        case ["quit" | "exit"]:
            player.playing = False
            return "Bye!"
        case _:
            return "I don't understand that."
