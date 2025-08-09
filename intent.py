
def handle_intent(text):
    text = text.lower()
    if "light" in text:
        if "turn on" in text or "on" in text:
            print("Intent: TURN LIGHTS ON")
            # call your light-on function
        elif "turn off" in text or "off" in text:
            print("Intent: TURN LIGHTS OFF")
            # call your light-off function
        elif "toggle" in text:
            print("Intent: TOGGLE LIGHTS")
            # call your toggle function
    elif "play" in text:
        # get what to play after "play"
        song = text.split("play",1)[1].strip()
        print(f"Intent: PLAY '{song}'")
        # call your play function with song
    else:
        print("Intent: UNKNOWN")
