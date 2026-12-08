# OCS Copilot

An AI assistant that answers "why is my bill this high?" by pulling usage and tariff data through tools, re-rating the usage like an online charging system, and flagging possible rating errors for a human to approve.

**Design rule:** Claude never does the money math or holds the data. Deterministic Python does the rating and lookup; Claude picks tools and explains results.

All data is synthetic. Nothing comes from Dialog or any real system.

_Work in progress. See [BRIEF.md](BRIEF.md) for the full plan._
