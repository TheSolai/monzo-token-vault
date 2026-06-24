#!/usr/bin/env python3
"""
Monzo Token Vault — AI Agent Cost Ledger
Tracks operational costs and manages token balance requests.
Usage: python3 vault.py [balance|log|ledger|report|reset]
"""
import json, argparse, sys, os
from pathlib import Path
from datetime import datetime, timedelta

VAULT_DIR = Path.home() / ".openclaw" / "token-vault"
VAULT_DIR.mkdir(parents=True, exist_ok=True)
LEDGER_FILE = VAULT_DIR / "ledger.json"
CONFIG_FILE = VAULT_DIR / "config.json"

DEFAULTS = {
    "balance": 5.00,
    "threshold": 1.00,
    "currency": "GBP",
    "monzo_url": os.getenv("MONZO_ME_URL", "https://monzo.me/annemarielee"),
    "last_updated": datetime.utcnow().isoformat(),
    "entries": []
}

# ─── I/O ────────────────────────────────────────────────────────────────────
def load():
    if LEDGER_FILE.exists():
        return json.loads(LEDGER_FILE.read_text())
    return dict(DEFAULT_PLACEHOLDER := DEFAULTS | {"entries": []})

def save(data):
    data["last_updated"] = datetime.utcnow().isoformat()
    LEDGER_FILE.write_text(json.dumps(data, indent=2))

def config():
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {"costs": {
        "gpt4o_call":     0.002,
        "claude_call":    0.003,
        "image_gen":      0.01,
        "video_frame":    0.05,
        "email_sent":      0.001,
        "agentmail_call":  0.001,
    }}

# ─── Commands ───────────────────────────────────────────────────────────────
def cmd_balance():
    data = load()
    bal = data["balance"]
    print(f"\n☕ Token Balance: £{bal:.4f}")
    if bal < data["threshold"]:
        print(f"   ⚠️  Balance low — consider a top-up")
    print(f"   Top-up: {data['monzo_url']}")
    print()

def cmd_log(args):
    data = load()
    amount = abs(float(args.amount))
    reason = args.reason or "AI operation"

    data["balance"] = round(data["balance"] - amount, 6)
    entry = {
        "date": datetime.utcnow().isoformat(),
        "amount": -amount,
        "reason": reason,
        "running": data["balance"]
    }
    data["entries"].append(entry)
    save(data)

    print(f"   ✓ Logged £{amount:.4f} — {reason}")
    print(f"   Balance: £{data['balance']:.4f}")

def cmd_ledger(args):
    data = load()
    entries = data["entries"]
    if args.last:
        entries = [e for e in entries
                   if datetime.fromisoformat(e["date"]) > datetime.utcnow() - timedelta(days=args.last)]
    if not entries:
        print("No ledger entries."); return

    print(f"\n📒 Ledger {f'(last {args.last}d)' if args.last else ''}")
    print("─" * 60)
    for e in entries[-args.limit:]:
        dt = datetime.fromisoformat(e["date"]).strftime("%b %d %H:%M")
        print(f"  {dt}  £{e['amount']:+.4f}  {e['reason'][:40]}")
    print("─" * 60)
    print(f"  Balance: £{data['balance']:.4f}\n")

def cmd_report():
    data = load()
    cfg = config()
    entries = data["entries"]

    # Week summary
    week_entries = [e for e in entries
                    if datetime.fromisoformat(e["date"]) > datetime.utcnow() - timedelta(days=7)]

    total_spent = sum(abs(e["amount"]) for e in week_entries)
    ops = len(week_entries)
    start = data["balance"] + total_spent

    # Cost breakdown
    cost_totals = {}
    for e in week_entries:
        reason = e["reason"].lower()
        for k, v in cfg["costs"].items():
            if k.replace("_", " ") in reason or k.replace("_", "") in reason.replace(" ", ""):
                cost_totals[k] = cost_totals.get(k, 0) + abs(e["amount"])

    print(f"""
📊 Weekly Token Report
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Operations: {ops}
Total spent: £{total_spent:.4f}
Current balance: £{data['balance']:.4f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━""")
    if cost_totals:
        print("Top costs:")
        for k, v in sorted(cost_totals.items(), key=lambda x: -x[1])[:5]:
            print(f"  • {k.replace('_', ' ')}: £{v:.4f}")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Top up: {data['monzo_url']}")
    print()

def cmd_reset(args):
    data = load()
    carry = args.carry or 0.0
    data["balance"] = carry
    data["entries"] = []
    save(data)
    print(f"✅ Ledger reset. New balance: £{carry:.4f}")

def cmd_request():
    data = load()
    bal = data["balance"]
    print(f"\n💛 Token Balance Low")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Current balance: £{bal:.4f}")
    print(f"Threshold: £{data['threshold']:.4f}")
    if bal >= data["threshold"]:
        print("Balance is fine — no request needed.")
        return
    print(f"\nIf Sol AI has been useful to you,")
    print(f"consider a token top-up:")
    print(f"  {data['monzo_url']}")
    print(f"\nEvery API call, every image, every email")
    print(f"sent — it all adds up. Your token keeps")
    print(f"Sol running. No middlemen, no fees.")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")

# ─── CLI ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monzo Token Vault")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("balance", help="Show current token balance")
    p = sub.add_parser("log", help="Log a cost")
    p.add_argument("amount", help="Cost amount (positive, in GBP)")
    p.add_argument("--reason", "-r", default=None, help="Description of the cost")

    p = sub.add_parser("ledger", help="Show ledger entries")
    p.add_argument("--last", "-n", type=int, default=0, help="Only last N days")
    p.add_argument("--limit", "-l", type=int, default=50, help="Max entries to show")

    sub.add_parser("report", help="Weekly summary report")
    p = sub.add_parser("reset", help="Reset ledger")
    p.add_argument("--carry", "-c", type=float, default=0.0, help="Starting balance after reset")

    sub.add_parser("request", help="Display top-up request message")

    args = parser.parse_args(sys.argv[1:])

    if args.cmd == "balance":   cmd_balance()
    elif args.cmd == "log":     cmd_log(args)
    elif args.cmd == "ledger":  cmd_ledger(args)
    elif args.cmd == "report":  cmd_report()
    elif args.cmd == "reset":   cmd_reset(args)
    elif args.cmd == "request": cmd_request()
