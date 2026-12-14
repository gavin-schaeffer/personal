import argparse
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count
import json
from pathlib import Path
import re
from secrets import token_urlsafe
import sys

from cardio_program import CARDIO_DAY_OFFSETS, build_cardio_weeks
from lifting_calculations.program_matrix import attach_weekly_prescriptions
from lifting_calculations.weight_lifting_program import apply_baselines
from nutritional_report import render_nutrition
from plan_input import END_MARKER, MAX_INPUT_SIZE, bounded_number, read_training_input
from program_report import render_program
from weekly_program import CARDIO_LIFT_TITLES, LIFT_DAY_TITLES, apply_exercise_changes, user_program


ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_DIR = ROOT_DIR / "programs"
LOCAL_PORT = 8765
STRENGTH_LIFT_OFFSETS = {2: (1, 3), 3: (0, 2, 4), 4: (0, 1, 3, 4), 5: (0, 1, 2, 3, 4)}
CARDIO_LIFT_OFFSETS = {1: (5,), 2: (0, 4), 3: (0, 2, 4)}


def save_program(output_dir, name, goal, start, end, html):
    output_dir.mkdir(parents=True, exist_ok=True)
    file_name = re.sub(r"[^\w-]+", "_", name).strip("_-")[:55] or "Training"
    stem = f"{file_name}_{goal}_program_{start.isoformat()}_{end.isoformat()}"
    for number in count(1):
        suffix = f"_{number}" if number > 1 else ""
        path = output_dir / f"{stem}{suffix}.html"
        try:
            file = path.open("x", encoding="utf-8")
        except FileExistsError:
            continue
        with file:
            file.write(html)
        return path


def generate_program(settings, output_dir, *, next_plan_url=None):
    goal, frequency, level = settings.focus, settings.lifting_days, settings.lifting_level
    days = user_program(level, frequency, goal)
    planned = {exercise["key"] for day in days for exercise in day}
    adjustments = {key: value for key, value in settings.adjustments.items() if key in planned}
    adjusted = apply_exercise_changes(days, adjustments)
    if not any(adjusted):
        raise ValueError("All lifts were skipped. Choose a layout with at least one movement you can do without pain.")

    apply_baselines(adjusted, settings.lifts)
    attach_weekly_prescriptions(adjusted, training_goal=goal, rank=level)
    run_weeks, run_level, run_offsets = (), None, ()
    schedules, titles = STRENGTH_LIFT_OFFSETS, LIFT_DAY_TITLES
    if goal == "cardio":
        run_weeks, run_level = build_cardio_weeks(settings.running)
        run_offsets = CARDIO_DAY_OFFSETS
        schedules, titles = CARDIO_LIFT_OFFSETS, CARDIO_LIFT_TITLES

    today = date.today()
    start = settings.start_date or today + timedelta(days=-today.weekday() % 7)
    week_count = len(next(exercise for day in adjusted for exercise in day)["weeks"])
    if run_weeks and len(run_weeks) != week_count:
        raise RuntimeError("Running and lifting schedules need the same number of weeks.")
    try:
        end = start + timedelta(weeks=week_count - 1, days=6)
        end + timedelta(days=1)
    except OverflowError:
        raise ValueError("Choose a start date with room for the full training block.") from None

    nutrition = render_nutrition(
        settings.nutrition, lift_days=sum(bool(day) for day in adjusted), run_days=len(run_offsets),
    )
    report = render_program(
        name=settings.name, goal=goal, level=level, start_date=start, lift_days=adjusted,
        lift_offsets=schedules[frequency], lift_titles=titles[frequency], run_weeks=run_weeks,
        run_offsets=run_offsets, run_level=run_level, nutrition_html=nutrition, cycle=settings.cycle,
        exercise_changes=settings.adjustments, running_baseline=settings.running, prior_log=settings.log,
        next_plan_url=next_plan_url, nutrition_settings=settings.nutrition,
    )
    path = save_program(output_dir, settings.name, goal, start, end, report)
    print(f"Program saved to {path.resolve()}", flush=True)
    return path


def serve_program(settings, output_dir, *, port=LOCAL_PORT, resume=None):
    """Serve only the plans created by this process on the local machine."""
    submit_url = f"/next/{token_urlsafe(24)}"
    reports = {}

    def register_report(path):
        report_url = f"/plan/{token_urlsafe(24)}"
        reports[report_url] = path
        return report_url

    def add_report(training_input):
        return register_report(generate_program(training_input, output_dir, next_plan_url=submit_url))

    class Handler(BaseHTTPRequestHandler):
        def send_body(self, status, body, content_type):
            payload = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            path = reports.get(self.path) if self.headers.get("Host") == host else None
            if path is None:
                self.send_error(404)
                return
            try:
                html = path.read_text(encoding="utf-8")
            except OSError:
                self.send_error(404, "This report file could not be opened.")
            else:
                # Refresh the route when a saved report is reopened in a new local session.
                html = re.sub(r'data-next-plan-url="[^"]*"', f'data-next-plan-url="{submit_url}"', html, count=1)
                self.send_body(200, html, "text/html")

        def do_POST(self):
            if (self.path != submit_url or self.headers.get("Host") != host
                    or self.headers.get("Origin") != f"http://{host}"):
                self.send_error(403)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= MAX_INPUT_SIZE or self.headers.get_content_type() != "text/plain":
                    raise ValueError("Submit a complete training input block.")
                self.connection.settimeout(5)
                block = self.rfile.read(length).decode("utf-8")
                url = add_report(read_training_input(block.splitlines(keepends=True)))
            except ValueError as error:
                self.send_body(400, json.dumps({"error": str(error)}), "application/json")
            except OSError:
                self.send_body(500, json.dumps({"error": "Could not create the next report. Check the output folder."}),
                               "application/json")
            else:
                self.send_body(200, json.dumps({"url": url}), "application/json")

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        host = f"127.0.0.1:{server.server_port}"
        url = register_report(resume) if resume else add_report(settings)
        print(f"Open http://{host}{url} in your browser. Keep this terminal running to create later blocks.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nLocal report mode closed.")


def main():
    parser = argparse.ArgumentParser(description="Paste a training block to generate an offline HTML plan.")
    parser.add_argument("--input", type=Path, help="Read a filled-in text template or exported block from a file.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Where to save the HTML report.")
    parser.add_argument("--template", action="store_true", help="Print the fill-in template and exit.")
    parser.add_argument("--serve", action="store_true", help="Enable next-block generation in the local browser view.")
    parser.add_argument("--resume", type=Path, help="Reopen a saved report in the local browser view.")
    parser.add_argument("--port", type=int, default=LOCAL_PORT, help="Local browser port. Use the same port for saved logs.")
    parser.add_argument("--nutrition", action="store_true", help="Require a filled-in [nutrition] section.")
    args = parser.parse_args()
    try:
        if args.template:
            print((ROOT_DIR / "training-plan-template.txt").read_text(encoding="utf-8"), end="")
            return
        if args.serve or args.resume:
            bounded_number(args.port, "Port", 1, 65535)
        if args.resume:
            if args.input:
                raise ValueError("Use --resume with an existing report or --input with a new block.")
            if not args.resume.is_file() or 'data-next-plan-url=' not in args.resume.read_text(encoding="utf-8"):
                raise ValueError("Choose a saved HTML report generated by this version.")
            serve_program(None, args.output_dir, port=args.port, resume=args.resume)
            return
        if args.input:
            with args.input.open(encoding="utf-8") as file:
                settings = read_training_input(file)
        else:
            if sys.stdin.isatty():
                print(f"Paste the whole training block through {END_MARKER}, then press Enter if needed.", flush=True)
            settings = read_training_input(sys.stdin)
        if args.nutrition and not settings.nutrition:
            raise ValueError("Fill in the template's [nutrition] section to include estimates.")
        if args.serve:
            serve_program(settings, args.output_dir, port=args.port)
        else:
            generate_program(settings, args.output_dir)
    except KeyboardInterrupt:
        parser.exit(1, "\nProgram generation cancelled.\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not generate the program. {error}\n")


if __name__ == "__main__":
    main()
