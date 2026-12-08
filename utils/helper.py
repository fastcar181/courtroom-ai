# converts time (ex. 15:00) into the number of minutes since midnight (ex. 900)
def parse_time(time):
    hours, minutes = time.strip().split(":")
    return int(hours) * 60 + int(minutes)

def minutes_to_time(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"