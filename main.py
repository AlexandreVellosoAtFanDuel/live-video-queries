import sys


USAGE = """Usage:
  python main.py select              show what the video DB holds for an event (read-only)
  python main.py update [--dry-run]  map an event to a provider stream on Web and Mobile
  python main.py streams             list a provider's streams starting from 30 min ago to 1 day ahead
  python main.py events              list Betfair events in the same window with their mapped providers

Both modes ask for their inputs. Database settings come from .env (see db.py)."""


def main():
    args = sys.argv[1:]
    mode = next((a for a in args if not a.startswith("--")), None)

    if mode == "select":
        from event_status import prompt_event_id, show_event
        show_event(prompt_event_id())
    elif mode == "update":
        from map_event import map_event, prompt_inputs
        map_event(*prompt_inputs(), dry_run="--dry-run" in args)
    elif mode == "streams":
        from find_streams import find_streams, prompt_provider_id
        find_streams(prompt_provider_id())
    elif mode == "events":
        from find_events import find_events, prompt_filters
        find_events(*prompt_filters())
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
