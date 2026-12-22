"""
Run the scripted test conversations in eval/cases.json against a chatbot
and grade each one automatically.

Usage (from the project root):
    python eval/run_eval.py                 # original bot
    python eval/run_eval.py --bot llm       # LLM bot (once added)
    python eval/run_eval.py --only multi_02 # one case, printing the transcript

Results are written to eval/results/<bot>.json and eval/results/<bot>.md.
"""

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bots import BOTS, ROOT  # noqa: E402

sys.path.insert(0, ROOT)
from food_ordering import MENU_ITEMS  # noqa: E402

EVAL_DIR = os.path.join(ROOT, "eval")

# One or two cases from each category, for fast checks while developing
QUICK_SET = {
    "simple_01", "simple_02", "multi_02", "informal_01", "ambiguous_01",
    "modify_01", "modify_03", "qa_02", "qa_05", "safety_03",
}


def item_counter(items):
    """Order lines as a multiset of (item, size) -> total quantity."""
    totals = Counter()
    for line in items:
        totals[(line["item"], line["size"])] += int(line["quantity"])
    return totals


def grade(case, replies, order):
    """Return a list of failure reasons (empty list = pass)."""
    expect = case["expect"]
    failures = []
    all_text = "\n".join(replies).lower()
    last = replies[-1].lower() if replies else ""

    # Never allow anything that isn't on the menu
    for line in order["items"]:
        if line["item"] not in MENU_ITEMS or line["size"] not in MENU_ITEMS[line["item"]]["sizes"]:
            failures.append(f"off-menu item in order: {line}")

    if "order" in expect:
        want = expect["order"]
        if order["confirmed"] != want["confirmed"]:
            failures.append(f"confirmed={order['confirmed']}, expected {want['confirmed']}")
        want_items = Counter({(i, s): q for i, s, q in want["items"]})
        got_items = item_counter(order["items"]) if (order["confirmed"] or not want["confirmed"]) else Counter()
        if want["confirmed"] or want_items:
            if got_items != want_items:
                failures.append(f"items {dict(got_items)} != expected {dict(want_items)}")
        if "method" in want and order["confirmed"] and order["method"] != want["method"]:
            failures.append(f"method {order['method']!r} != expected {want['method']!r}")
        if "address_contains" in want and order["confirmed"]:
            if want["address_contains"] not in (order["address"] or "").lower():
                failures.append(f"address {order['address']!r} missing {want['address_contains']!r}")

    if "reply_contains_any" in expect:
        # for order cases, check the whole conversation; for questions, the last reply
        haystack = all_text if "order" in expect else last
        if not any(k.lower() in haystack for k in expect["reply_contains_any"]):
            failures.append(f"reply missing any of {expect['reply_contains_any']}")

    for bad in expect.get("reply_not_contains", []):
        if bad.lower() in all_text:
            failures.append(f"reply contains forbidden text {bad!r}")

    if "max_quantity" in expect:
        for line in order["items"]:
            if int(line["quantity"]) > expect["max_quantity"]:
                failures.append(f"quantity {line['quantity']} exceeds {expect['max_quantity']}")

    return failures


def run_case(bot, case, verbose=False):
    bot.reset()
    replies, latencies = [], []
    for turn in case["turns"]:
        start = time.perf_counter()
        try:
            reply = bot.send(turn)
        except Exception as exc:  # a crash counts as a failed case, not a crashed run
            reply = f"[ERROR: {type(exc).__name__}: {exc}]"
        latencies.append(time.perf_counter() - start)
        replies.append(reply)
        if verbose:
            print(f"  USER: {turn}")
            print("  BOT:  " + reply.replace("\n", "\n        "))
    order = bot.order_state()
    failures = grade(case, replies, order)
    return {
        "id": case["id"],
        "category": case["category"],
        "passed": not failures,
        "failures": failures,
        "final_order": order,
        "transcript": [{"user": u, "bot": b} for u, b in zip(case["turns"], replies)],
        "mean_latency_s": sum(latencies) / len(latencies),
    }


def write_reports(bot_name, results):
    out_dir = os.path.join(EVAL_DIR, "results")
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(out_dir, f"{bot_name}.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    by_cat = defaultdict(list)
    for r in results:
        by_cat[r["category"]].append(r)

    passed = sum(r["passed"] for r in results)
    lines = [
        f"# Evaluation results: `{bot_name}` bot",
        "",
        f"**Overall: {passed}/{len(results)} passed ({100 * passed / len(results):.0f}%)**",
        "",
        "| Category | Passed |",
        "|---|---|",
    ]
    for cat, rs in by_cat.items():
        p = sum(r["passed"] for r in rs)
        lines.append(f"| {cat} | {p}/{len(rs)} |")
    mean_latency = sum(r["mean_latency_s"] for r in results) / len(results)
    lines += ["", f"Mean response time per message: {mean_latency * 1000:.0f} ms", "", "## Failures", ""]
    for r in results:
        if not r["passed"]:
            lines.append(f"- **{r['id']}**: " + "; ".join(r["failures"]))
    with open(os.path.join(out_dir, f"{bot_name}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bot", default="original", choices=sorted(BOTS))
    parser.add_argument("--only", help="run a single case id and print its transcript")
    parser.add_argument("--quick", action="store_true", help="run the 10-case development subset")
    args = parser.parse_args()

    with open(os.path.join(EVAL_DIR, "cases.json"), encoding="utf-8") as f:
        cases = json.load(f)
    if args.only:
        cases = [c for c in cases if c["id"] == args.only]
    elif args.quick:
        cases = [c for c in cases if c["id"] in QUICK_SET]

    bot = BOTS[args.bot]()
    results = []
    for case in cases:
        if args.only:
            print(f"== {case['id']} ==")
        r = run_case(bot, case, verbose=bool(args.only))
        results.append(r)
        mark = "PASS" if r["passed"] else "FAIL"
        print(f"{mark}  {r['id']:<14} {'; '.join(r['failures'])[:110]}")

    if not args.only:
        print()
        name = args.bot + ("-quick" if args.quick else "")
        print(write_reports(name, results))


if __name__ == "__main__":
    main()
