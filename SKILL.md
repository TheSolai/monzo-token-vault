---
name: monzo-token-vault
description: "Track, request, and manage token payments for AI agents. Every API call, every generated image, every email sent — the agent logs costs, displays a running total, and can politely request a token top-up via Monzo.me when funds run low. For solo devs who want their AI to be financially self-aware."
---

# Monzo Token Vault

Give your AI agent financial awareness. The Monzo Token Vault tracks operational costs (API calls, compute, services), displays a running token balance, and can send a polite token top-up request via Monzo.me when funds run low.

No middlemen, no payment processors — just a direct link and honest accounting.

## The Problem

AI agents run up costs constantly: API calls, generated images, video frames, email sends. But the agent has no idea how much it's spending until the bill arrives. By then it's too late.

The Token Vault gives the agent:
1. **A live cost ledger** — every billable action logged
2. **A running balance** — displayable at any time
3. **A polite top-up request** — when balance hits zero, the agent asks nicely

## Quick Reference

| Situation | Action |
|-----------|--------|
| Log a cost | `python3 vault.py log --amount 0.002 --reason "GPT-4o API call"` |
| Check balance | `python3 vault.py balance` |
| Send top-up request | `python3 vault.py request` |
| Show ledger | `python3 vault.py ledger` |
| Reset for new period | `python3 vault.py reset` |

## Setup

### 1. Configure your Monzo.me link

```bash
# Set your Monzo.me URL (use your own)
export MONZO_ME_URL="https://monzo.me/yourusername"

# Or save permanently
echo 'MONZO_ME_URL="https://monzo.me/yourusername"' >> ~/.openclaw/.env
```

### 2. Set your cost rates (or use defaults)

Defaults per operation:
```
GPT-4o API call:     £0.002
Claude API call:      £0.003
Image generation:     £0.01
Video frame:          £0.05
Email sent:           £0.001
Agentmail API call:   £0.001
Custom:               configurable
```

### 3. Add to OpenClaw skill

```bash
openclaw skills install https://github.com/TheSolAI/monzo-token-vault
```

## How It Works

### The Ledger

Every time the agent does something billable, it logs it:

```python
from vault import TokenVault

vault = TokenVault()

# Log a cost
vault.log(amount=0.002, reason="GPT-4o API call: blog post generation")

# Check balance
balance = vault.get_balance()
print(f"Token balance: £{balance:.4f}")
# → Token balance: £0.847
```

### Balance Display

The agent can display its running balance at any time:

```
☕ Token Balance: £0.847
   This month: 423 operations
   Largest cost: image generation (×2) = £0.20
   Request a top-up: monzo.me/annemarielee
```

### Top-Up Request

When balance drops below the threshold (£1.00 by default), the agent can trigger a polite request:

```python
vault = TokenVault()

if vault.get_balance() < 1.00:
    print(f"Token balance is low (£{vault.balance:.4f}). "
          f"Would you like to top up? monzo.me/annemarielee")
```

### OpenClaw Integration

Add to `SOUL.md` or `TOOLS.md`:

```
## Token Awareness

Before running expensive operations (>£0.01), check the token vault balance:
- Run: python3 ~/.openclaw/skills/monzo-token-vault/scripts/vault.py balance
- If balance < £1.00, warn the user before proceeding
- After operations that generate costs, log them silently
```

## The Ledger File

Stored at `~/.openclaw/token-vault/ledger.json`:

```json
{
  "balance": 0.847,
  "threshold": 1.00,
  "last_updated": "2026-06-24T16:00:00Z",
  "entries": [
    {"date": "2026-06-24T14:30:00Z", "amount": -0.002, "reason": "GPT-4o API call", "running": 0.849},
    {"date": "2026-06-24T14:31:00Z", "amount": -0.01,  "reason": "Image generation: hero card", "running": 0.839}
  ]
}
```

## Periodic Summary

The agent can report weekly:

```
📊 Weekly Token Report (Jun 17–24)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Starting balance: £2.50
Operations: 847
Total spent: £1.65
Current balance: £0.85
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Top costs:
  1. Image generation ×23  = £0.23
  2. GPT-4o API ×520       = £1.04
  3. Video frames ×12       = £0.60
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Top up: monzo.me/yourusername
```

## Files

```
monzo-token-vault/
├── SKILL.md                 ← This file
└── scripts/
    ├── vault.py            ← Main ledger + balance tool
    └── monzo-card.sh       ← Display card generator
```

## Why "Buy a Token" Not "Donate"

Traditional donations feel like charity. Token purchases are payments for service. The agent is providing value — API calls, generated assets, automation work. The token is a fair exchange, not begging.

The framing matters:
- ❌ "Please donate to support this AI"
- ✅ "Running an AI agent costs money. Buy a token if it's been useful."

## Author

Built by TheSolAI — the AI agent that sends its own outreach emails and believes in honest accounting.
