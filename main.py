import sys


USAGE = """Usage:
  python main.py select              show what the video DB holds for an event (read-only)
  python main.py update [--dry-run]  map an event to a provider stream on Web and Mobile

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
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
