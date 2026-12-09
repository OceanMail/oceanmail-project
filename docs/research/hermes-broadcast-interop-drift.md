# HERMES broadcast: interop and mode-table drift (known issue)

Status: **KNOWN ISSUE, not yet confirmed by an S0 run** (Helios, 2026-12-09). Project issue [#97](https://github.com/OceanMail/oceanmail-project/issues/97).
Source: OCP 0.3 broadcast brief, [oceanmail-research #13](https://github.com/OceanMail/oceanmail-research/issues/13) §3. Code references are to the heads read for that brief.

This note records drift between the upstream broadcast implementations that OCP 0.3 broadcast might interoperate with. Under the project rule against messages outside the project, **no upstream issue is filed**. Any upstream report needs Primary's routing.

The patent question for the same format is a separate entry in the [patent register](patent-risk-and-design-around-register.md#coding-and-fec-review-triggers). Nothing here clears or blocks it.

## 1. Symbol size: Mercury `bcast_file` vs `broadcast_daemon`

| Implementation | Symbol size | Symbols per frame | Reference |
|---|---|---|---|
| Mercury v1.9.27 `bcast_file` | fixed **41 bytes** | several, consecutive ESIs | `bcast_modes.h:38-68` |
| hermes-broadcast `broadcast_daemon` | **T = frame − 12** | one | `daemon.c:792` |

The `broadcast_daemon` receiver adds only the first symbol of each frame (`daemon.c:667`). Both copies of `WIRE-FORMAT` still specify T = frame − 12 and tell receivers to check it (§3, §7). At these heads the code does not support the claim that the two are "wire-compatible both ways".

**Consequence.** Until an S0 run shows otherwise, treat the two senders as mutually incompatible. Research #13 acceptance criterion B1 records a `broadcast_daemon` row as pass or fail without blocking until this is settled.

## 2. Broadcast mode table

- `mercuryv2` added a 1192-byte broadcast mode (`f0cc39c`) after the Station's Mercury pin.
- hermes-broadcast trimmed its own mode table on 2026-12-08.
- Mercury's `BROADCAST-FILE.md` lists 1180 B and 1213 B for modes 9 and 10. The code has 1184 B and 1183 B.

Mercury does not negotiate broadcast modes. A frame in the wrong mode looks like noise. **Consequence:** a Station must pin one broadcast mode table, and both ends must run the same Mercury build. This is tracked as gap G-8 in the [pre-RF acceptance gate](https://github.com/OceanMail/oceanmail-project/pull/99) draft.

## Next step

Run an S0 interop check (research #13 B1) at modes 0, 1 and 3 before any OCP 0.3 broadcast design depends on either implementation. Primary decides whether an upstream report is warranted.
