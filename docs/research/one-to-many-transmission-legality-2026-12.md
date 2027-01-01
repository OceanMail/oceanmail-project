# One-to-many transmission: is it legal for Stations? (December 2026)

Status: RESEARCH RECORD for [oceanmail-project#171](https://github.com/OceanMail/oceanmail-project/issues/171). **This is research, not legal advice.** It is not an FCC determination, a licence or an authorization, and nobody outside the project was contacted to write it. The project guardrails in [`workstreams/regulatory-compliance.md`](../../workstreams/regulatory-compliance.md) still apply.

Regions follow the owner's order (2026-12-23): United States, Alaska, Canada, Pacific, coastal Europe, North Atlantic, North Sea, Mediterranean, Indian Ocean. The United States came in its own pull request; the regions after it are combined in one. **This version covers the United States** (read with the ITU Radio Regulations as far as they could be opened) **the Alaska rules** (section 9), **Canada** (section 10) **and the Pacific countries** (section 11; every country searched once, most answers partial or not found), **coastal Europe** (section 12; every Atlantic and Baltic country searched once, most answers partial or not found) **the North Atlantic** (section 13: Iceland, the Faroe Islands and Greenland) **the North Sea** (section 14: Belgium, the Netherlands and Norway; no rules on use found) **the Mediterranean** (section 15; every country searched once; partly answered only for Malta, most answers partial or not found) **and the Indian Ocean so far** (section 16).

Related: [ADR-030](../decisions/ADR-030-oceanmail-emergency-separate-app.md) (Emergency messages go out unaddressed), station#765 (Helios: which one-to-many methods work technically over Mercury), station#764 (Athena: can Mercury carry the grid, including an addressed-only comparison).

## 1. Sources and how they were read

- **47 CFR (eCFR), "up to date as of 12/21/2026", last amended 12/18/2026.** Every section cited below was opened on eCFR at `https://www.ecfr.gov/current/title-47/section-<n>` on 2026-12-23, except the Part 97 sections marked *(LII)*, which eCFR refused that day and were read on Cornell LII (stored copies dated 2026-11-26 to 2026-12-19). Quotes are short extracts; the link is the authority.
- **ITU Radio Regulations, Edition of 2024, Volume 1.** Opened, but the reader returned only the first part of the PDF (Preamble to Article 5). **Articles 15, 18, 19, 23, 30 to 33 and 51 to 57 could not be opened**, and this network refuses direct downloads from itu.int. Nothing below relies on a summary of those articles. They are listed as gaps in section 7.
- 47 CFR 80.316 does not exist in the current Part 80 table of contents (80.314 is followed by 80.317).
- Rows marked *prior research* come from oceanmail-research `hf-network-architecture-2026-12-06/` section 3 and were not re-read for this version.

## 2. Terms used in the table

| Term here | Part 80 class | Notes |
|---|---|---|
| **Boat Station** | Ship station: "A mobile station in the maritime mobile service located on-board a vessel which is not permanently moored" ([80.5](https://www.ecfr.gov/current/title-47/section-80.5)). | Needs a ship-station licence for HF data ([80.13](https://www.ecfr.gov/current/title-47/section-80.13), see the workstream). Voluntary radioprinter rules are in [80.1155](https://www.ecfr.gov/current/title-47/section-80.1155). |
| **Shore gateway** | Private coast station: a coast station "not open to public correspondence, which serves the operational, maritime control and business needs of ships" ([80.5](https://www.ecfr.gov/current/title-47/section-80.5)). | A public coast station "offers radio communication common carrier services" (80.5). OceanMail has not chosen that model. A boat acting as a gateway in harbour is a separate open question (workstream checklist item 2). |
| **Unattended Station** | Either of the above, transmitting with no operator present. | Allowed only in the cases listed in [80.179](https://www.ecfr.gov/current/title-47/section-80.179). |

**Allowed** means a rule grants it. **Not allowed** means a rule forbids it. **Unclear** means no rule grants or forbids it in the text read, or the answer depends on an interpretation the project cannot settle itself.

## 3. Check of the two earlier readings

| Earlier reading | Current text | Result |
|---|---|---|
| 80.109 allows one-to-many transmission only by **public** coast stations. | [80.109](https://www.ecfr.gov/current/title-47/section-80.109), headed "Transmission to a plurality of mobile stations by a public coast station", allows "Group calls to vessels under the common control of a single entity and information for the general benefit of mariners", including storm warnings, weather, hydrographic information and press. | **Holds.** It is the only express grant of one-to-many traffic found in Part 80, and it names public coast stations. Nothing in it forbids other stations; the limit is an inference from the absence of a matching grant. |
| 80.507(b) allows private coast stations **weather only**. | [80.507](https://www.ecfr.gov/current/title-47/section-80.507) is in Subpart K (private coast and marine utility stations). (a) "A private coast station or marine utility station using telephony serves the operational and business needs of ships including the transmission of safety communication." (b) says shore private coast stations "must not duplicate" government or public coast environmental service, and may otherwise send weather and hydrographic information "required for the ships with which they normally communicate". | **Holds with two corrections.** (1) Private coast stations may also send **safety communication**, and [80.105](https://www.ecfr.gov/current/title-47/section-80.105) lets every coast station "transmit safety communication to any ship or aircraft station". (2) The scope sentence in (a), and the limits in [80.515](https://www.ecfr.gov/current/title-47/section-80.515), are written for stations **"using telephony"**. They do not directly cover a Mercury data station. |

The same telephony limit applies to the general addressing rule: [80.89(d)](https://www.ecfr.gov/current/title-47/section-80.89) forbids, "When using telephony", transmitting "signals or communications not addressed to a particular station or stations", and "does not apply to the transmission of distress, alarm, urgency, or safety signals or messages, or to test transmissions". [80.111(a)(1)](https://www.ecfr.gov/current/title-47/section-80.111) likewise lets a coast station make a general call to all stations only to announce or precede distress, urgency or safety messages, and it too is a radiotelephone procedure.

**Consequence.** For voice, Part 80 answers the question: unaddressed traffic is forbidden except distress, urgency, safety and tests. For Mercury **data**, Part 80 has no matching express ban and no express grant. What binds a data Station is the radioprinter scope in 80.1155 (traffic "associated with the business and operational needs of the ship", on frequencies assigned to the associated private coast station, intership only between ships sharing a common private coast station), the unattended-operation list in 80.179, and the general rules against superfluous transmissions (80.89(a)) and for minimum transmission time (80.517, *prior research*). Whether the FCC would apply the telephony addressing rule to data by analogy is the main open question (section 6).

## 4. United States: table of transmission kinds (AC1, AC2)

Each cell gives the status, then the rule. "Data" means a Mercury data transmission. Voice is always "not allowed" for rows 1 to 3 under 80.89(d) and is not repeated.

| # | Transmission | Boat Station | Shore gateway (private coast) | Unattended Station |
|---|---|---|---|---|
| 1 | **Calling anyone in range** without knowing who is there (discovery, `CQFRAME`, beacon). | **Unclear.** No express ban for data (80.89(d) is telephony only). No express grant either: [80.1155(b)(2)](https://www.ecfr.gov/current/title-47/section-80.1155) allows intership radioprinter only for "Ships authorized to communicate by radioprinter with a common private coast station", which presumes known partners. A short call to establish contact is the closest fit, if its purpose is the ship's "business and operational needs" (80.1155(b)(3)). | **Unclear, leaning not allowed.** The only one-to-many grant is for public coast stations ([80.109](https://www.ecfr.gov/current/title-47/section-80.109)). The voice procedure for coast stations requires calling "the particular station(s)" ([80.111(a)(1)](https://www.ecfr.gov/current/title-47/section-80.111)). | **Not allowed on the present reading.** No case in [80.179](https://www.ecfr.gov/current/title-47/section-80.179) covers an automatic unaddressed call. (b) covers "Automatic use of a transmitter during narrow-band direct-printing (NB-DP) operations in accordance with § 80.219", and 80.219 requires the equipment to also be capable of ITU-R M.625-3, which Mercury lacks (workstream checklist item 1). The only unattended alarm case, (e), says "Communications must be selectively addressed to an individual station". |
| 2 | **Automatic answers** to that call. | **Unclear.** An answer is addressed to the caller, so it is ordinary intership radioprinter traffic, allowed between ships that share a common private coast station (80.1155(b)(2)) and only on that station's assigned frequencies (80.1155(c)(2)). Answering a stranger who shares no coast station has no basis found. | **Allowed, if licensed for it,** for ships the station serves: addressed traffic with associated ships is the private coast model (80.5, 80.1155(b)(1)). Answering ships it does not serve: unclear. | **Unclear.** Depends on whether 80.179(b) can be relied on for Mercury without an M.625 mode (checklist item 1). If it cannot, an automatic answer with nobody present has no basis. |
| 3 | **Grid status**: who I am and whom I can reach, sent to all. | **Unclear, leaning not allowed.** No grant of one-to-many traffic to ship stations. Ship-originated broadcasting is outside the maritime mobile service as defined in the RR (1.28 is communication "between" stations; broadcasting, 1.38, is "intended for direct reception by the general public"); the RR article that applies this to ships (Article 23) could not be opened. | **Unclear, leaning not allowed.** Not weather, hydrographic or safety information, so outside what 80.507 and 80.105 name; the general one-to-many grant is for public coast stations only (80.109). Owner direction 2026-12-06 already keeps status and directory updates inside addressed sessions until a basis is confirmed. | **Not allowed on the present reading**, for the reasons in row 1. |
| 4a | **Emergency message to all** (ADR-030), when it is a real distress, urgency or safety message. | **Distress: allowed. Urgency or safety (not distress) sent as data: unclear.** A mobile station in distress "may use any means at its disposal to attract attention, make known its position, and obtain help" ([80.311](https://www.ecfr.gov/current/title-47/section-80.311)); the distress call "must not be addressed to a particular station" ([80.312](https://www.ecfr.gov/current/title-47/section-80.312)); RR No. 4.9 says the same internationally. Only "on the authority of the master or person responsible"; a false distress signal is unlawful (80.311). The any-means exception is for a station in distress; for a ship's urgency or safety message that is not distress, the only exceptions found are in voice procedure (80.89(d), 80.111), so an unaddressed data message stays unclear (section 6, point 4). | **Allowed** for safety communication: coast stations may "transmit safety communication to any ship or aircraft station" ([80.105](https://www.ecfr.gov/current/title-47/section-80.105)), and 80.89(d) exempts distress, urgency and safety. A shore gateway is not itself in distress, so it relies on 80.105, not 80.311. | **Not allowed on the present reading**, except an EPIRB-type case. 80.179(a) covers an EPIRB "when emergency conditions preclude attendance"; nothing covers software sending an Emergency message with nobody present. The master's authority in 80.311 presumes a person. |
| 4b | **Other Stations repeating it** (relays). | **Unclear.** RR No. 4.9 extends "any means" to "a station providing assistance to it". Part 80 describes acknowledgement and relay duties ([80.321](https://www.ecfr.gov/current/title-47/section-80.321), DSC relays in [80.103](https://www.ecfr.gov/current/title-47/section-80.103)) but not a data relay by an unofficial system. A relay decided by the person on watch fits these rules better than an automatic one. | **Unclear**, as for boats; 80.105 covers a coast station passing on safety communication to ships. | **Not allowed on the present reading**: no 80.179 case covers an automatic relay. |
| 4c | An "Emergency" that is **not** distress, urgency or safety as defined in 80.5. | Treated as ordinary traffic: rows 1 to 3 apply. | Same. | Same. |
| 5 | **A test** of any of the above. | **Allowed for voice tests** within limits: test transmissions are exempt from 80.89(d); [80.101](https://www.ecfr.gov/current/title-47/section-80.101) requires the call sign "followed by the word 'test'", no more than ten seconds, and working channels only. **Unclear for a data trial** of a new waveform or protocol: Part 80 tests are equipment checks, not system trials. **Never** test by sending a distress signal (80.311). | Same as boat. | Same as the row being tested. A trial of unattended behaviour needs an authorization that covers it (section 5). |

## 5. Nearest allowed alternative for each "not allowed" (AC5)

Technical questions went to Helios on station#765. His answers (station PR #781, `lab/s0-sim/grid/ONE2MANY.md`, **simulator only**) are summarised after the table.

| Not allowed / leaning not allowed | Nearest allowed alternative | Rule | Technical question for Helios |
|---|---|---|---|
| Unattended unaddressed call (1), status (3), Emergency send (4a) or relay (4b). | Keep the Station from keying for these unless an operator is present: the software prepares, a person confirms. ADR-030 already lets each Station "decide" whether to forward; make that decision a person's on boats without an 80.179 basis. This addresses attendance only. For anything but a real distress (where 80.311 allows any means), the equipment condition in [80.219](https://www.ecfr.gov/current/title-47/section-80.219) still applies whether or not a person is present: data equipment may use "any modulation" only if it is also capable of ITU-R M.625-3, so M.625 capability or another confirmed authorization is still needed (checklist item 1). | 80.179, 80.311 | Can relays queue an Emergency forward for one tap at the helm without losing the receipt-based cancel? |
| Unattended operation in general. | Add an ITU-R M.625-capable mode to the Station radio interface so 80.179(b) can be relied on, or ask for a waiver ([1.925](https://www.ecfr.gov/current/title-47/section-1.925); fee in [1.1102](https://www.ecfr.gov/current/title-47/section-1.1102): $35 for a personal licence such as a ship, $425 for a site-based licence). | 80.179(b), 80.219 | Already checklist item 1; no new question. |
| Shore gateway status or directory to all (3). | Addressed delivery: the gateway calls each known Station in turn, or names several Stations in one addressed rendezvous announcement (owner direction 2026-12-06, workstream §13.1 point 5). | 80.1155(b)(1), 80.111(a)(1) | Airtime and delivery share for "short addressed call to each Station in turn" against one broadcast, at 5, 10, 20 and 40 Stations (method 5 in station#765; Athena's addressed-only comparison in station#764). |
| Shore gateway one-to-many traffic generally. | A public coast station licence, which carries the only express one-to-many grant, but also common-carrier duties. Not a near-term option. | 80.109, 80.5 | None. |
| Boat discovery to strangers (1). | Discovery only among ships that share a common private coast station (the OceanMail gateway), using the gateway's assigned frequencies; or discovery through the gateway, which already knows who checked in. | 80.1155(b)(2), (c)(2) | Can discovery run through the gateway's check-in list, so boats never call blind? |
| On-air trial of any row (5). | A Part 5 experimental licence or STA for the trial ([5.3(k)](https://www.ecfr.gov/current/title-47/section-5.3) product development; [5.54](https://www.ecfr.gov/current/title-47/section-5.54) STA up to six months; identify with "All digital encoding and digital modulation ... disabled", [5.115](https://www.ecfr.gov/current/title-47/section-5.115)). For lab-style on-air tests by a licensed amateur: Part 97 allows brief calls to establish contact ([97.111(b)(2)](https://www.ecfr.gov/current/title-47/section-97.111)), beacons that "may transmit one-way communications" ([97.203(g)](https://www.law.cornell.edu/cfr/text/47/97.203) *(LII)*), automatically controlled data stations in listed segments ([97.221](https://www.law.cornell.edu/cfr/text/47/97.221) *(LII)*), and emergency use ([97.405](https://www.ecfr.gov/current/title-47/section-97.405)); it forbids broadcasting, messages "encoded for the purpose of obscuring their meaning", and traffic in which the operator has a pecuniary interest ([97.113](https://www.ecfr.gov/current/title-47/section-97.113)). Amateur results do not make the maritime service lawful. | Part 5, Part 97 | Under operator control, HF data may use up to 2.8 kHz ([97.307(f)(3)](https://www.law.cornell.edu/cfr/text/47/97.307) *(LII)*); the 500 Hz limit in 97.221(c) applies only to an automatically controlled station answering an interrogation outside the 97.221(b) segments. Do these limits, and the ban on encoding to obscure meaning, leave a useful test of `CQFRAME` and the station message, both operator-controlled and automatic? |

**Helios's answers (simulator only, station PR #781):**

- **Addressed calls in turn instead of a broadcast.** Calling each Station in turn with 100 bytes took about 2.8 minutes for 5 Stations and 22 minutes for 40 on a good channel (37 minutes at 0 dB), against 3.8 seconds for one broadcast. Every answering Station received its data; each Station that does not answer adds about 65 seconds. So the addressed alternative works but costs minutes per round at grid sizes above a handful, and more for a larger status.
- **Discovery through the gateway.** Partly workable. A check-in list shows who reached the gateway, not who a boat hears. A boat can learn whom it hears without calling, by decoding other Stations' `CQFRAME` and station messages (heard even with `LISTEN OFF`). Suggested rule: call only Stations on the gateway's list that were also heard directly in the last N hours. (Hearing another Station's call is reception, which no rule read here restricts; the open question stays whether those Stations may send their calls.)
- **Human-confirmed relay.** Workable. A person's confirmation before the first forward does not change "cancel only on a receipt" (24 of 24 delivered with that rule). The held copy must still listen for receipts. An Emergency that reaches only unattended relays waits.
- **Part 97 test.** Workable. `CQFRAME` and the DATAC16 station message occupy 187 Hz, within the 500 Hz limit of [97.221(c)](https://www.law.cornell.edu/cfr/text/47/97.221) *(LII)*, but that limit is only half of 97.221(c): an automatically controlled station outside the 97.221(b) segments may only respond to interrogation by a locally or remotely controlled station. So unsolicited `CQFRAME` calls and station announcements need operator control or the 97.221(b) segments whatever their bandwidth; outside the segments, automatic operation covers only a narrow frame sent in answer to such an interrogation. The MFSK station message (1000 Hz) and the default KISS broadcast (562 Hz) need operator control or the 97.221(b) segments in every case. Neither frame is encrypted; their formats are published (Mercury source, host station-message layout). Whether a published binary format "obscures meaning" under 97.113(a)(4) is a question for section 7.

## 6. Distress, urgency and safety exceptions, and an unofficial system (AC3)

1. **What exists.** Distress: any means, absolute priority, unaddressed ([80.311](https://www.ecfr.gov/current/title-47/section-80.311), [80.312](https://www.ecfr.gov/current/title-47/section-80.312), RR 4.9). Urgency and safety: exempt from the voice addressing rule ([80.89(d)](https://www.ecfr.gov/current/title-47/section-80.89)); coast stations may send safety communication to any ship ([80.105](https://www.ecfr.gov/current/title-47/section-80.105)); general calls to all are allowed to announce them ([80.111(a)(1)](https://www.ecfr.gov/current/title-47/section-80.111)). Definitions of distress signal, urgency signal and safety communication are in [80.5](https://www.ecfr.gov/current/title-47/section-80.5). Data distress and safety channels are listed in [80.361(c)](https://www.ecfr.gov/current/title-47/section-80.361).
2. **Can OceanMail use them?** For a genuine distress, yes: "any means at its disposal" is not limited to official systems, and RR 4.9 says "No provision of these Regulations prevents" a station in distress from using any means. A Station sending an Emergency message on the master's authority is such a means.
3. **Limits.** The exception covers the message, not the system: it does not authorize routine use, testing or unattended operation of the same system. It requires a person's authority (80.311). A false distress is unlawful (80.311). Stations hearing a distress must stop interfering transmissions (80.312), so OceanMail's own traffic must yield. Emissions that can interfere with distress and safety communications on the distress frequencies are prohibited (RR 4.22). OceanMail is not a designated coast station and cannot take on DSC acknowledgement duties ([80.103](https://www.ecfr.gov/current/title-47/section-80.103)); it complements GMDSS and DSC, it does not replace them.
4. **Urgency and safety, not distress.** The exceptions exist but are written for voice procedure (80.89(d), 80.111). Whether an unaddressed **data** urgency or safety message from a ship station is covered is unclear.
5. **Gap.** RR Articles 30 to 33 (GMDSS distress, urgency and safety procedures) could not be opened. They may add conditions for non-GMDSS stations.

## 7. What to ask the FCC or a lawyer before any on-air test (AC6)

Questions, in priority order:

1. Does the 80.89(d) rule against unaddressed transmissions apply to J2D/J2B data by analogy, or are unaddressed data calls governed only by 80.1155 and 80.89(a)?
2. May a ship station using voluntary radioprinter under 80.1155 send a short unaddressed call to find other ships that share a common private coast station, and may the others answer automatically?
3. May a private coast station send network status or directory information to all ships it serves, given that 80.109 grants one-to-many traffic only to public coast stations and 80.507(a) and 80.515 are written for telephony?
4. Can 80.179(b) be relied on for a Mercury-based station without an ITU-R M.625 mode, and if not, what authorization would cover automatic answers and relays? (Checklist item 1.)
5. Is an unaddressed data Emergency message, sent on the master's authority, within 80.311 and RR 4.9; and may other stations relay it automatically?
6. What authorization covers an on-air trial of these behaviours: Part 5 conventional licence, Part 5 STA, a Part 80 waiver, or Part 97 for an amateur-only phase?

Free routes (the project has no money for a lawyer):

- **FCC staff inquiry.** The workstream records a free reply from the Wireless Telecommunications Bureau, Mobility Division, on 2026-09-04. It gave procedural direction only, so ask narrow, one-rule questions like those above.
- **Petition for declaratory ruling** under [47 CFR 1.2](https://www.ecfr.gov/current/title-47/section-1.2), "terminating a controversy or removing uncertainty". No fee appears in 1.2 or in the wireless fee table in 1.1102; the other fee sections were not read. It is public and goes out for comment.
- **Communications or technology law clinics**, pro bono (workstream outreach item 4). None were identified or contacted.
- **Not free:** a waiver under 1.925 ($35 or $425, see section 5); a Part 5 licence or STA (fee not located in the sections read).

Any outside contact needs the owner's decision first.

## 8. Gaps in this version

- ITU RR Articles 15 (unnecessary transmissions, tests), 18 (licences), 19 (identification), 23 (broadcasting from ships), 30 to 33 (distress, urgency, safety) and 51 to 57 (maritime procedures, calls to all stations, NB-DP collective calls) could not be opened. Reaching them needs either the itu.int host allowed on this network or another way to read the full Volume 1 PDF.
- Part 80 radioprinter identification rules were not re-read for data; 80.519 (private coast identification) is *prior research*.
- Part 5 fees, and any Part 5 rule against communications to the public under a conventional licence, were not found in the sections read.

## 9. Alaska rules

Alaska is United States territory, so everything in sections 3 to 7 applies. This section records only where Part 80 treats Alaska differently. All sections were read on eCFR on 2026-12-23 ("up to date as of 12/21/2026").

### 9.1 What is different in Alaska

| Rule | What it says | Effect on one-to-many |
|---|---|---|
| [80.5](https://www.ecfr.gov/current/title-47/section-80.5), [80.701](https://www.ecfr.gov/current/title-47/section-80.701) | A second land-station class exists only in Alaska. An Alaska-private fixed station is "for radio communication within Alaska and with associated ship stations, on single frequency channels"; it may talk "with other Alaska private fixed stations or with ship stations" on simplex, must not charge, and may carry third-party traffic. Alaska-public fixed stations are common carriers. | A shore gateway in an Alaska village could in principle hold this class instead of a private coast licence. Neither class has a one-to-many grant; 80.109 names public coast stations only. |
| [80.373(i)](https://www.ecfr.gov/current/title-47/section-80.373) | The Alaska simplex list (1619 to 5167.5 kHz) is for private fixed stations "for radiotelephony communications with ship stations", and for ships talking to them. | **Voice only.** Mercury data between an Alaska-private fixed station and ships has no frequency in this list. |
| [80.387](https://www.ecfr.gov/current/title-47/section-80.387) | Frequencies for Alaska fixed stations: (b) simplex between private fixed stations, (d) duplex pairs with public fixed stations. Footnote 2 says "Teleprinter use is authorized" on some of them (for example 6948.5, 7368.5, 11437.0 kHz). (c)(1): "Communications between private coast and private fixed stations are prohibited." (f): stations on the (d) pairs "must communicate with public fixed stations only." | Data is allowed station-to-station between fixed stations on the marked frequencies, but these are not ship frequencies. A gateway licensed as a **private coast** station may not talk to an Alaska-private fixed Station at all. |
| [80.373(c)(3)](https://www.ecfr.gov/current/title-47/section-80.373) | Business and operational simplex frequencies for private coast stations and authorized ships include, "in the Alaska region, 2309 kHz"; the (c) list allows J3E or J2D emission. The paragraph describes them as for "simplex business and operational radiotelephone communications", and after July 25, 2002 a listed frequency stays available to private coast stations only if it had "been assigned to at least one private coast station" in that region by then; otherwise it is "available for assignment only to public coast stations". | **Conditional.** 2309 kHz is a private coast channel only if it was assigned to a private coast station in the Alaska region by July 25, 2002, which this research has not established, and whether data fits "radiotelephone communications" is not resolved. It adds no one-to-many permission. |
| [80.369(c)](https://www.ecfr.gov/current/title-47/section-80.369) | "The frequency 5167.5 kHz is available to any station for emergency communications in the State of Alaska", at most 150 W PEP. Alaska-private fixed stations may call and listen on it only to set up communication. 80.373(i) and 80.387 footnotes repeat this. No emission class is stated for it in the text read. | The only Alaska frequency open to **any station** for emergencies. See row 4a below. |
| [80.215(b)(3)](https://www.ecfr.gov/current/title-47/section-80.215), (f)(3) | Coast stations in Alaska, public and private, and Alaska-private fixed stations: 150 W on 1605 to 12000 kHz. Ship stations have no Alaska-specific limit. | Shore gateways in Alaska (the first three planned sites) reach fewer boats per transmission than elsewhere. No effect on legality. |
| [80.387](https://www.ecfr.gov/current/title-47/section-80.387) footnote 4 | On 5134.5 and 5137.5 kHz, licensees "must cease all communications" when the State of Alaska notifies them of an emergency or disaster. | A rule OceanMail must honour if it ever uses those pairs. |
| [80.703](https://www.ecfr.gov/current/title-47/section-80.703), [80.705](https://www.ecfr.gov/current/title-47/section-80.705), [80.387(a)](https://www.ecfr.gov/current/title-47/section-80.387) | Alaska fixed stations sharing maritime frequencies "must always give priority on such frequencies to maritime distress, urgency and safety communications"; an Alaska-public station must not close before finishing emergency traffic. | Same priority duty as section 6, stated again for Alaska fixed stations. |
| [80.707](https://www.ecfr.gov/current/title-47/section-80.707), [80.711](https://www.ecfr.gov/current/title-47/section-80.711) | Alaska-private fixed channels are shared, with a duty to cooperate; Alaska-public stations may be authorized on Government frequencies. | No effect on one-to-many. |
| [80.469](https://www.ecfr.gov/current/title-47/section-80.469) | VHF repeaters in Alaska extend public (or, secondarily, private) coast stations; each must "Deactivate automatically within 5 seconds" after control signals stop, and within 20 minutes when no control point is manned. | VHF only, so not an HF Station basis. It shows the FCC writes explicit time limits when it allows automatic operation. |
| [80.133](https://www.ecfr.gov/current/title-47/section-80.133) | Alaska private coast stations may use facsimile "with associated ship stations and other private coast stations" (156.425 MHz). | Station-to-station; no one-to-many wording. |

**State law.** Searched for Alaska statutes on marine radio. Alaska Statutes chapter 30.07 (Marine Radiotelephone Installation) could not be opened: the Alaska Legislature site and two unofficial copies all refused the request. Its content is unknown and not relied on. AS 05.15.640 uses the word "broadcasting" but concerns charitable gaming only. No other state rule on radio transmissions was found.

### 9.2 Alaska: table of transmission kinds

Only cells that differ from section 4 are filled in; "as US" means the section 4 cell applies unchanged.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | As US. | As US if licensed as a private coast station. As an Alaska-private fixed station: **not allowed for data** on ship frequencies, because 80.373(i) is for radiotelephony and voice must be addressed (80.89(d)). | As US. |
| 2 | Automatic answers | As US. Addressed data with a private coast gateway on 2309 kHz is **conditional**: only if the frequency was assigned to a private coast station in Alaska by July 25, 2002, and only if data fits "radiotelephone communications" (80.373(c)(3)); neither is established. | As US for a private coast gateway. An Alaska-private fixed gateway has no ship data frequency (80.373(i)). A private coast gateway may not answer an Alaska-private fixed Station (80.387(c)(1)). | As US. |
| 3 | Grid status to all | As US. | As US. Same limits for either class: no one-to-many grant. | As US. |
| 4a | Emergency message to all (real distress, urgency or safety) | As US (distress allowed; non-distress urgency or safety data unclear), and Alaska adds 5167.5 kHz, "available to any station for emergency communications", at 150 W PEP or less (80.369(c)). Whether a data emission is acceptable there is **unclear**: the text read states no emission class, and the rule was written in a voice context. | **Allowed**, as US (80.105), plus 5167.5 kHz. | As US: not allowed on the present reading. 80.369(c) names a frequency, not an unattended-operation case. |
| 4b | Relays | As US (unclear). | As US. | As US. |
| 5 | Tests | As US. Do not use 5167.5 kHz for tests; it is for emergency communications. | As US. | As US. |

### 9.3 Nearest allowed alternatives in Alaska

| Not allowed / leaning not allowed | Alternative | Rule | Technical question for Helios (station#765) |
|---|---|---|---|
| Data between an Alaska-private fixed gateway and boats. | **Conditional:** license the gateway as a private coast station and exchange addressed data with boats on frequencies assigned to that station; 2309 kHz (J2D) only if it stayed available to private coast stations under the July 25, 2002 condition and data fits its "radiotelephone communications" wording, both still to verify. | 80.373(c)(3), 80.1155(c)(2) | Does Mercury at 2300 Hz fit 2309 kHz as a J2D signal next to 2312 kHz traffic, at 150 W? |
| A private coast gateway talking to an Alaska-private fixed Station (for example a village Station). | None found within Part 80: 80.387(c)(1) forbids it. The village Station would have to be a ship-associated private coast partner, or the link would go over the internet. | 80.387(c)(1) | None. |
| Emergency on a shared frequency when no one-to-many basis exists. | Send it on 5167.5 kHz at 150 W PEP or less, with a person present, once the emission question below is settled. | 80.369(c) | How long does a 2 KiB Emergency message take at the Mercury mode that fits a 3 kHz voice channel, and would a voice user on 5167.5 kHz hear it as interference? |

**Helios's answers (simulator only, station PR #781):** at BW2300 Mercury occupies 375 to 2562 Hz of audio, about 2.2 kHz inside a 3 kHz SSB channel (J2D), so it does not overlap traffic 3 kHz away; splatter at 150 W depends on drive and linearity and needs a transmitter measurement. Whether 2309 kHz is the carrier or the channel centre decides where the signal lands. The rules answer this: 80.373 opens "This section describes the carrier frequencies assignable", and 80.373(c)(3) takes 2309 kHz from the 80.371(a) table, whose column heading is "Carrier frequency (kHz)" (2309.0 coast transmit, Alaska, paired with 2131.0 ship transmit). So 2309 kHz is the suppressed carrier, and the J2D signal sits above it in the upper sideband. A 2 KiB Emergency message in a 3 kHz channel took 40 to 56 seconds in one session on a good channel (177 to 188 seconds at 0 dB with fading), or 115 seconds as one-to-many FEC.

### 9.4 Questions to add for the FCC or a lawyer (Alaska)

1. Does "available to any station for emergency communications" on 5167.5 kHz (80.369(c)) include a J2D data emission, and an unaddressed Emergency message from an unofficial system?
2. May an Alaska-private fixed station exchange data with ship stations on any frequency, given that 80.373(i) says radiotelephony?
3. Was 2309 kHz assigned to at least one private coast station in the Alaska region by July 25, 2002, so that it stays available to private coast stations under 80.373(c)(3)? If so, may OceanMail data use it given the paragraph's "radiotelephone communications" wording, and is it "business and operational" traffic within 80.1155(b)(3)?
4. Is there any way for a private coast gateway to serve an Alaska-private fixed Station, given 80.387(c)(1)?

The free routes in section 7 apply unchanged.

### 9.5 Gaps for Alaska

- Alaska Statutes chapter 30.07 could not be opened (section 9.1).
- 80.371(b) has a column headed "ALS" that the page does not define; it was not used.
- 80.385 (AMTS) lists an Alaska area, but the fetched text was garbled; AMTS is public-coast automated service and not an OceanMail model.

## 10. Canada

### 10.1 Sources, and what could not be opened

**The binding Canadian texts could not be opened.** The Radiocommunication Act (R.S.C. 1985, c. R-2), the Radiocommunication Regulations (SOR/96-484), the Ship Station (Radio) Regulations, 1999 (SOR/2000-260) and the Navigation Safety Regulations, 2020 (SOR/2020-216) are published on Justice Laws (laws-lois.justice.gc.ca), which refused automated reading (robots rule), as did the CanLII copies. This network also refuses direct downloads from both. Nothing below relies on a summary of those texts. Where an ISED page restates one of them, the page is cited, not the law.

What was read, on 2026-12-23:

- ISED **RIC-22**, General Radio Operating Procedures, Issue 4, January 2008 ([PDF](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/sites/default/files/attachments/2022/ric22e.pdf)). Its preface says the circulars "have no status in law"; it describes procedure, mostly for voice.
- ISED **RBR-2**, Technical Requirements for the Operation of Mobile Stations in the Maritime Service, Issue 1, September 2007 ([page](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/official-publications/information/regulations-reference-rbr/rbr-2-technical-requirements-operation-mobile-stations-maritime-service)). Only part of the page was readable and the PDF failed; schedule items marked *(partial)* rest on the part that was not read verbatim.
- ISED [Maritime service](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/licences-and-certificates/radio-authorizations/maritime-service), [Exemptions](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/licences-and-certificates/exemptions) and ["M — Maritime" licence conditions](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/licences-and-certificates/conditions-licence-appendices/land-mobile-aeronautical-maritime/m-maritime).
- ISED [Developmental service](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/licences-and-certificates/radio-authorizations/developmental-service) and [Developmental Licence Playbook](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/licences-and-certificates/developmental-licence-playbook).
- Canadian Coast Guard, [Radio Aids to Marine Navigation 2026, Part 4](https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/general.html) (issued 2026-03-18). Its later sections were only partly readable and are not relied on.
- RSS-181 (HF coast and ship equipment) could not be opened.

### 10.2 Where Canada differs from the United States

| Point | Canada (source) | United States |
|---|---|---|
| Licence for a boat | The ISED Exemptions page, citing section 15 of the Radiocommunication Regulations, says no licence is needed if the vessel is "operated only in the sovereign waters of Canada" and its radio can work only on maritime mobile or marine navigation frequencies. A radio operator certificate is still required. **This summary is incomplete.** The owner's review (2026-12-27) points to section 15.2 of the Radiocommunication Regulations, which limits the exemption by the vessel's registration, licensing or government control, requires compliance with section 34.2, and also covers certain operations outside Canada, including in reciprocal jurisdictions; section 15.2 could not be read here (Justice Laws refuses automated reading), so these conditions are reported from the review and are not verified. Whether a foreign state separately requires a licence is a question for that state's own rules. | A ship-station licence is needed for HF data (80.13). |
| Licence for a shore gateway | "Maritime Base or Coast Station is defined as a fixed station that operates on land in the maritime service"; "You require a licence for a Maritime Base station" (Maritime service page). The "M — Maritime" condition limits it to frequencies on its licence and in RBR-2. No Canadian equivalent of the US private/public coast split was found in the pages read. | Private or public coast station. |
| Calls to all stations | RIC-22 4.10 describes an "All Station General Call" ("ALL STATIONS", "THIS IS", call sign), and a message that needs no reply ends with "OUT". The Coast Guard guide (Table 4-2) gives the same form. Messages to "ALL STATIONS" are outside the secrecy duty (RIC-22 3.2). | Voice calls not addressed to a particular station are forbidden except distress, urgency, safety and tests (80.89(d)). |
| Limits on traffic | RIC-22 3.4: traffic must be "restricted to those necessary" for the licence holder's business; only higher-priority traffic may interrupt. | Radioprinter traffic limited to "business and operational needs of the ship" (80.1155(b)(3)). |
| Frequencies | Ship stations operate "only on the designated radio frequencies" in the RBR-2 schedules (RBR-2 7.1). The schedules list voice intership channels (for example 2083.9 kHz in all Canadian maritime areas) and NBDP distress channels (2174.5, 4177.5 kHz) *(partial)*. No HF data working channel for ships was found in the part read. | 80.361, 80.373. |
| Automatic or unattended operation | Nothing found in the pages read. | Only the cases in 80.179. |
| Trials | A developmental licence gives "temporary access to wireless spectrum for the purpose of testing and validating solutions", is "time limited", "issued on a no-interference, no-protection basis", and "must not be used for commercial trials that involve financial cost recovery from users". The pages describe terrestrial systems and do not mention maritime. | Part 5 experimental licence or STA. |

### 10.3 Canada: table of transmission kinds

Because the Act and Regulations could not be read, no cell can be "not allowed": nothing forbidding was read. "Unclear" below often means "the binding text was not available".

| # | Transmission | Boat Station | Shore gateway (licensed maritime base station) | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Voice: a recognized procedure** (RIC-22 4.10), within the business-need limit (RIC-22 3.4). **Data: unclear**: no data working channel for ships was found in RBR-2, and the Regulations were not read. | **Voice: recognized procedure** (RIC-22 4.10). **Data: unclear**, limited to licensed frequencies ("M — Maritime"). | **Unclear.** No rule found either way. |
| 2 | Automatic answers | **Unclear.** RIC-22 is a voice procedure and says nothing on automatic replies. | **Unclear.** | **Unclear.** |
| 3 | Grid status to all | **Voice: an informational "ALL STATIONS" call needing no reply is a recognized form** (RIC-22 4.10); whether network status is "necessary" traffic (RIC-22 3.4) is unclear. **Data: unclear.** | Same as boat. | **Unclear.** |
| 4a | Emergency to all: distress | **Allowed in procedure**: the distress call "shall not be addressed to a particular station" (RIC-22 5.2), and the Coast Guard guide says it "should not be addressed to a particular coast radio station or ship" (4.1.2.3). RR No. 4.9 (any means, section 6) applies as Canada is bound by the Radio Regulations. The Canadian legal text was not read. | As boat for a station relaying or supporting; a shore station is not itself in distress. | **Unclear.** |
| 4a | Emergency to all: urgency or safety | **Recognized in procedure**: urgency "PAN PAN" only on the master's authority (Coast Guard 4.1.3); safety "SÉCURITÉ" followed by "ALL STATIONS" (4.1.4; RIC-22 7). Both are described for voice; data is unclear. | Same. | **Unclear.** |
| 4b | Relays | **Recognized for voice**: "MAYDAY RELAY" (RIC-22 5.2.14; Coast Guard 4.1.2.4, used when a station "is not in a position to render assistance"). An automatic data relay is **unclear**. | Same. | **Unclear.** |
| 5 | Tests | **Voice radio checks allowed in procedure**: no more than 10 seconds, with the call sign (RIC-22 4.15). A data trial: **unclear**; a developmental licence is the nearest route (10.2). | Same. | **Unclear.** |

### 10.4 Distress, urgency and safety exceptions in Canada (AC3)

The procedures (RIC-22 sections 5 to 7; Coast Guard Part 4) give distress, urgency and safety absolute priority (RIC-22 3.1), require all interfering transmissions to stop during distress traffic (RIC-22 5.2.3, 5.2.15), and exempt "ALL STATIONS", distress, urgency and safety messages from the privacy rule (RIC-22 3.2). An unofficial system can use them on the same basis as in section 6: for a genuine distress, any means (RR 4.9), on the master's authority, never routinely. Whether the Radiocommunication Act or Regulations add a rule (for example on false distress, which the Coast Guard guide says is penalized) could not be checked.

### 10.5 Nearest allowed alternatives in Canada (AC5)

No row is "not allowed" on the texts read, so there is no alternative to replace a prohibition. Two steps reduce the uncertainty:

| Unclear point | Alternative | Technical question for Helios (station#765) |
|---|---|---|
| Unaddressed data on maritime HF in Canada. | Use addressed sessions with known Stations, as in the US alternatives (section 5), until the Regulations and RBR-2 schedules are read. | Same as US question 1. |
| On-air trial in Canada. | A developmental licence (Letter of Intent online; up to one year, renewable; no commercial cost recovery). Whether ISED grants one for maritime HF is not stated. | None. |

### 10.6 What to ask ISED or a lawyer before an on-air test in Canada (AC6)

1. Does any provision of the Radiocommunication Regulations or RBR-2 limit ship or maritime base stations to addressed traffic for data, or is an informational "ALL STATIONS" transmission (RIC-22 4.10) acceptable as data too?
2. Which RBR-2 frequencies, if any, may carry J2D data ship-to-ship and ship-to-shore, and with what bandwidth?
3. Is automatic or unattended transmission by a ship or maritime base station permitted, and under which condition of licence?
4. Does a boat with an SSB radio that also covers non-maritime bands lose the section 15 licence exemption?
5. Would ISED issue a developmental licence for a maritime HF trial, and on which frequencies?
6. How do US-licensed boats and gateways operating in Canadian waters fit (foreign ship licences, cross-border coordination)? Not researched in this version.

Free routes: questions to the ISED regional or district office (the Developmental Licence Playbook points to RIC-66 for contacts); the developmental Letter of Intent form; "No fees currently apply to developmental spectrum licences" (Playbook), although developmental **radio** licence fees are set in the Radiocommunication Regulations, which were not read. Law clinics: none identified or contacted. Any outside contact needs the owner's decision first.

### 10.7 Gaps for Canada

- Radiocommunication Act, Radiocommunication Regulations, Ship Station (Radio) Regulations, 1999 and Navigation Safety Regulations, 2020: not opened (Justice Laws and CanLII refuse automated reading; direct download refused by this network).
- RBR-2 PDF and the later part of its schedules; RSS-181; ISED fee schedule; CPC-2-3-07.
- Coast Guard Part 4 sections after 4.1 (DSC, relays by ships, false alerts) were only partly readable and are not used.

## 11. Pacific countries

For these regions the issue asks for points 1 to 3 per country. Each country is covered once. France's Pacific territories are left to France under coastal Europe. "Not found" lists what was searched. A draft rule is reported as a draft and never as law.

### 11.1 Status by country

| Country | Status | Sources searched |
|---|---|---|
| Australia | Partly answered (11.2). | Federal Register of Legislation (class licence 2025 read; the 2015 ship and coast licence-condition determinations read in part and marked "No longer in force"; their 2025 successors not identified); ACMA pages refused the request. |
| New Zealand | Mostly not found (11.3). | Radio Spectrum Management pages read in part; NZ Gazette notice 2024-go4056 (maritime general user radio licence) and legislation.govt.nz (Radiocommunications Act 1989, Regulations 2001) refused the request. |
| Mexico | Current law not found (11.4). | Reglamento de Telecomunicaciones (DOF 29 October 1990) and the 1998 national frequency allocation table read in part; neither shown to be in force; the 2025 telecommunications law not located; one DOF page refused (robots rule). |
| Chile | Partly answered (11.6). | Decreto 392 (2001), Reglamento General de Radiocomunicaciones del Servicio Móvil Marítimo, DGTM copy TM-011 (revised May 2020) read; the official Ley Chile page returned no text. |
| Peru | Not found (11.7). | Decreto Supremo 015-2014-DE, Reglamento del Decreto Legislativo 1147 (El Peruano, 28 November 2014), first third read; its communications and coast-station articles (138 to 158, 185 to 188) were not readable; the DICAPI resolutions list needs JavaScript. |
| Colombia | Partly answered (11.9). | Decreto 2061 de 1996 (servicio móvil marítimo), MinTIC normograma, articles 1 to 20 read; articles 21 to 44 not readable; no in-force analysis on the page. |
| Ecuador | Not found (11.11). | ARCOTEL pages on maritime mobile titles (2018); Reglamento de Radiocomunicaciones (Resolución 556-21-CONATEL-2000), articles 1 to 47 read, current status not shown. |
| Panama | Not found (11.12). | ASEP service classification (Resolución JD-025 of 1996, as amended), service 213; ASEP 2026 public consultation on the frequency plan (allocation only, partly read). |
| Costa Rica | Not found (11.13). | Reglamento a la Ley General de Telecomunicaciones (Decreto 34765-MINAE, MICITT copy), articles 1 to 19 read; the permit articles for maritime bands were not readable. |
| Guatemala | Not found (11.17). | Ley General de Telecomunicaciones (Decreto 94-96): SIT and WIPO copies refused the request (robots rule). |
| El Salvador | Not found (11.25). | Ley de Telecomunicaciones (Decreto 142, Asamblea Legislativa copy): articles 1 to 9-C read; no maritime rule there; the rest of the text (including the frequency table) was not readable. No SIGET maritime rule located. |
| Honduras | Not found (11.26). | DGMM circular "Comunicado CONATEL Licencias de Servicio Móvil Marítimo" (page has no text; its PDF is a scan with no readable text); CONATEL resolution NR003-22 refused the request. |
| Nicaragua | Not found (11.27). | Reglamento General de Radio-comunicaciones on the Asamblea Nacional legislation database: the site refused the request (robots rule). |
| Japan | Partly answered (11.5). | e-Gov law-data API: Radio Act (電波法) arts. 2, 4, 52, 105, 106; Radio Station Operation Regulations (無線局運用規則) arts. 10 to 43, 59, 75, 76, 89, 91, 94-2. Relay and safety articles (77 to 88, 95) hit a rate limit and were not read. |
| Philippines | Not found (11.8). | NTC memorandum circulars 4-09-88 (ship station equipment, domestic routes), 06-07-2004 (public coast stations) and 03-06-2016: all three refused the request. |
| South Korea | Not found (11.10). | KLRI English translation of the Radio Waves Act, as amended to December 2000 only, articles 1 to 20 read; a later KLRI translation (as amended to Act 16019, 24 December 2018), articles 1 to 9-3 read; in neither were the operating articles readable; no current text read. |
| Taiwan | Not found (11.14). | Administrative Regulations on the Ship Radio Station (law.moj.gov.tw, pcode K0070041): the site refused the request (robots rule). |
| Russia | Not found (11.20). | Rules of radiocommunication of the maritime mobile service (order 137/190/291 of 4 November 2000): the official portal (pravo.gov.ru) and Garant refused the request, as did Garant's page on a 2022 draft of new rules. |
| China | Mostly not found (11.28); a 2021 draft is described but is not law. | MOT 船舶无线电台执照核发办法 ((89)交无委字75号, 1989), arts. 1 to 9 read (licensing only; current status not shown); MOT draft 水上无线电管理规定 (征求意见稿, comment period July to August 2021), arts. 1 to 78 read. |
| Thailand | Partly answered (11.29). | NBTC notification on criteria for using frequencies in the maritime mobile service (30 November 2020, in force 6 July 2021), Marine Department copy with English translation, read in full; the Thai PDF was not read. |
| Vietnam | Mostly not found (11.30). | Văn bản hợp nhất 20/2026/VBHN-NĐ-BKHCN (consolidated Nghị định 63/2023/NĐ-CP on the Radio Frequency Law, as amended to Nghị định 15/2026), Official Gazette 505-VBHN (9 September 2026), articles 1 to about 34 read; articles 35 onward not readable. |
| Brunei | Partly answered (11.31). | Telecommunications (Radio-communication) Regulations 2013 (S 86/2013), AGC copy, read in full; the 2020 amendment (S 43/2020, schedule only) and sections 3 and 36 of the Telecommunications Order 2001 were not read; Radio Spectrum Plan 2014/2015, first third read. |
| Cambodia | Not found (11.32). | Telecommunication Regulator of Cambodia prakas list, page 2 of 3 (no maritime prakas listed); pages 1 and 3 not read. |
| North Korea | Not found (11.33). | No official text located; only an unofficial English translation of the Radio Wave Control Law (2023 revision) by a private research site was found, and it was not used. |
| Timor-Leste | Not found (11.34). | Autoridade Nacional de Comunicações legislation list (Decreto-Lei 15/2012 on the telecommunications sector, its 2024 amendment, Decreto do Governo 9/2008): no radio or maritime instrument listed; the decrees themselves were not read. |
| Singapore | Not found (11.15). | Telecommunications (Radio-communication) Regulations on Singapore Statutes Online refused the request; IMDA ship station licence page returned headings only. |
| Fiji | Partly answered (11.16). | Maritime Radio Regulations 2014 (Legal Notice 100, Maritime Transport Decree 2013) read in full; Telecommunications Authority of Fiji maritime station licence page read. |
| Tonga | Partly answered (11.18). | Radiocommunication Act, Cap. 35.04, 2016 revised edition (last amended 2010), read in full. |
| Vanuatu | Not found (11.19). | Maritime (Radio) Regulations [Cap 131] on FAOLEX refused the request. |
| Papua New Guinea | Not found (11.21). | NICTA radio-communications licence and licensing-category pages refused the request. |
| Malaysia | Not found (11.22). | MCMC Class Assignment No. 1 of 2025 and the apparatus assignment guidelines refused the request. |
| Indonesia | Partly answered (11.24). | Permenkominfo 10/2022 (maritime service frequency allocation, in force) read in full; Permenhub PM 4/2023 (maritime telecommunications and VTS) read to Pasal 33; its ship-station chapter (Pasal 40 onward) was not readable. |
| Samoa | Not found (11.23). | Telecommunications Act 2005 (to s 22) and the National Spectrum Management Plan (2011) read; the Radio Spectrum Regulations, where operating rules would be, were not searched. |
| Solomon Islands | Not found (11.35). | Telecommunications Commission radio spectrum licensing page (last reviewed 19 September 2026) read; the Telecommunications Act 2009 and the National Radio Frequency Spectrum Plan were not read. |
| Kiribati | Not found (11.36). | Communications Commission of Kiribati "Radiocommunications Rule" page refused the request; the Communications Act 2013 was not read. |
| Tuvalu | Partly answered (11.37). | Telecommunications (Radio) Regulations, Cap. 35.05.2 (made 19 March 1984, 2008 Revised Edition), Tuvalu Trade Portal copy, read in full; the Telecommunications Act itself and any later amendment were not read. |
| Nauru | Mostly not found (11.38). | Communications and Broadcasting (Radio Spectrum Management) Regulations 2024 (SL 17 of 2024, commenced 9 May 2024), RONLAW copy, regs 1 to 24(1)(a) read; regs 24(1)(b) to 88 came back only as a summary and are not used. |
| Marshall Islands | Mostly not found (11.39). | Radio Communication Act 1993 (40 MIRC Ch. 3, P.L. 1993-42, as revised 2003), Nitijela copy, read in full; the regulations made under s. 303 were not located. |
| Federated States of Micronesia | Partly answered (11.40). | Chapter 5 "Authorized Radio Frequency Usage" of the radio regulations under the Radio Communications Act 1991 (FSM Code title 21), Department of Transportation, Communications and Infrastructure copy, ss. 5.0 to 5.14.2 read; the rest came back only as a summary and is not used; date and current status not shown; Annex C not read. |
| Palau | Not found (11.41). | Radio Frequency Licensing Rules 2021 (draft for consultation, 15 September 2021), first half read; RPPL 10-17 (Telecommunications Regulatory Framework, 2017) is a scan with no readable text. |
| Cook Islands | Not found (11.42). | Ministry of Transport domestic maritime legislation list (5 Acts, 4 regulations, 19 rules): no radio instrument by title, none opened; PacLII table of acts refused the request. |
| Niue | Not found (11.43). | Niue Radio Regulations 1972 (SR 1972/128): the Niue Trade Portal copy is a scan with no readable text, and the New Zealand legislation site refuses requests (11.3). |

### 11.2 Australia

Read: [Radiocommunications (Maritime Ship Station) Class Licence 2025](https://www.legislation.gov.au/F2025L01131/asmade/2025-09-22/text/original/epub/OEBPS/document_1/document_1.html) (F2025L01131, made 18 September 2025, in force from 1 October 2025).

- **Scope.** The class licence lets "a person to operate a maritime ship station on board an Australian ship" (s 7) on listed frequencies only. Its HF channels are all near 27 MHz (for example 27,860 and 27,880 kHz for distress, urgency, safety and calling, "AM or compatible SSB mode only"); it lists no 2 to 26 MHz maritime HF channel and no HF data, NBDP or J2D use. Data appears only on VHF (AIS, VDES, ASM). A boat using Mercury on maritime HF would therefore need an apparatus licence (the maritime ship licence), whose current conditions were not found.
- **Point 1 and 2 (transmission kinds).** No express rule on transmissions not addressed to a station, on beacons or on automatic operation was found in the class licence; use is limited by the purpose and recipient columns of each schedule. Identification is required "at the start of each transmission, or of each series of transmissions" (s 13). Beyond the territorial sea a station must comply with the Radio Regulations (s 12). Every cell for a boat on 2 to 26 MHz HF, a shore gateway and an unattended Station is **unclear**: the instruments that govern them (maritime ship and maritime coast licence conditions, 2025) were not found.
- **Shore gateway (older text).** The Maritime Coast Licence Determination 2015 (no longer in force) limited a "limited coast non-assigned" station to distress, urgency, safety and calling plus commercial, non-commercial, port and fishing operations, each "using radiotelephony", and barred public correspondence. Whether its 2025 successor keeps this is unknown; it is recorded only to show what to check.
- **Point 3 (distress, urgency, safety).** The class licence defines distress, urgency and safety communications by reference to the Radio Regulations and allows them only on its Schedule 1 frequencies (s 14). No "any means" exception was found in the class licence. The 2015 coast determination pointed to section 49(1) of the Radiocommunications Act 1992 for emergencies in which a device may be operated without breaching the Act; that section was not read.

### 11.3 New Zealand

Read: Radio Spectrum Management pages on the [maritime general user radio licence](https://www.rsm.govt.nz/licensing/frequencies-for-anyone/maritime-purposes), the [voluntary ship licence](https://www.rsm.govt.nz/licensing/licences-you-must-pay-for/maritime-ship-licences/ship-licence-voluntary) and the [maritime coast station licence](https://www.rsm.govt.nz/licensing/licences-you-must-pay-for/maritime-ship-licences/maritime-coast-station-licence), in part.

- Users of the maritime general user radio licence need a maritime radio operator certificate and a callsign; frequencies are shared on a non-interference basis. The frequency list is in the Gazette notice, which could not be opened.
- A maritime coast station licence covers MF/HF land stations communicating with vessels in New Zealand waters; VHF-only coast stations fall under the general licence. A voluntary ship licence is needed for vessels going abroad.
- **Points 1 to 3: not found.** Nothing on calls to all stations, broadcasts, automatic operation, data or distress exceptions was found in the parts read.

### 11.4 Mexico

- The Reglamento de Telecomunicaciones (DOF 29 October 1990) defines a mobile service that "Puede ser terrestre, marítimo o aeronáutico", requires a concession or permit to operate, and requires holders to "dar curso preferente a los mensajes o avisos que soliciten auxilio" (art. 11). Terms it does not define follow the ITU regulations in force (art. 2). Nothing on calls to all stations, unaddressed transmissions or automatic operation was found in the part read. Whether it is still in force was not shown.
- The 1998 Cuadro Nacional de Atribución de Frecuencias (COFETEL) allocates maritime mobile bands and marks distress and calling frequencies; its footnotes were not readable and it sets no operating rules.
- **Points 1 to 3: current law not found.** The 2025 telecommunications law and any current maritime rules were not located.

### 11.5 Japan

Read through e-Gov's official law-data API (the HTML viewer needs JavaScript). No revision date is shown in the data.

- **Licence and scope.** A radio station needs a licence (電波法 art. 4). A station "must not operate beyond the purpose, the counterparts or the matters of communication recorded in its licence" (art. 52, paraphrase of 「免許記録に記録されている目的又は通信の相手方若しくは通信事項…の範囲を超えて運用してはならない」), except for 遭難通信 (distress), 緊急通信 (urgency), 安全通信 (safety), 非常通信 (emergency communications) and others set by ministry ordinance ([art. 52](https://laws.e-gov.go.jp/api/1/articles;lawId=325AC0000000131;article=52)).
- **Calls to all stations.** The operation regulations give a form for "a message to all stations within range" (「通信可能の範囲内にあるすべての無線局にあてる通報」): 「ＣＱ」 up to three times, 「ＤＥ」, own call sign, type of message, message ([無線局運用規則 art. 59](https://laws.e-gov.go.jp/api/1/articles;lawId=325M50080000017;article=59)). Unnecessary radio communications are forbidden (art. 10), and every transmission carries the station's identification (art. 10(3)).
- **Tests.** Listen first, send 「ＥＸ」 three times, 「ＤＥ」, own call sign, listen one minute; a test must not exceed ten seconds in the maritime services (art. 39).
- **Distress, urgency, safety.** The distress call 「遭難呼出しは、特定の無線局にあててはならない」 (must not be addressed to a particular station) ([art. 76(2)](https://laws.e-gov.go.jp/api/1/articles;lawId=325M50080000017;article=76)). Ending distress traffic and resuming normal traffic are announced to 「各局」 (all stations) (art. 89). Urgency uses 「パン　パン」 (art. 91), safety 「セキュリテ」 (art. 94-2). A false distress message is punishable by three months to ten years' imprisonment ([電波法 art. 106(2)](https://laws.e-gov.go.jp/api/1/articles;lawId=325AC0000000131;article=106)).
- **Automatic or unattended operation:** not found in the articles read.

| # | Transmission | Boat Station (ship station) | Shore gateway (coast station) | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** A "CQ" form exists (art. 59), but use is limited to the purpose and counterparts in the licence record (art. 52). | **Unclear**, same reason. | **Unclear.** No rule found. |
| 2 | Automatic answers | **Unclear.** | **Unclear.** | **Unclear.** |
| 3 | Grid status to all | **Unclear.** Art. 59 is the form; whether such messages are within the licensed purpose (art. 52) depends on the licence. | **Unclear.** | **Unclear.** |
| 4a | Emergency to all | **Allowed** for distress, urgency and safety: they are outside the art. 52 limits, and the distress call is unaddressed (art. 76(2)). | Same, for urgency and safety. | **Unclear.** |
| 4b | Relays | **Not read** (articles 77 to 88 not retrieved). | Not read. | Not read. |
| 5 | Tests | **Allowed in procedure** (art. 39). | Same. | **Unclear.** |

Point 3: Japan's art. 52 is the clearest statement found so far that distress, urgency and safety traffic may go beyond a station's licensed purpose and counterparts; it does not depend on the system being official. The heavy penalty for false distress (art. 106(2)) means an automatic sender must never send distress without a person's decision.

### 11.6 Chile

Read: Decreto 392 (2001), Reglamento General de Radiocomunicaciones del Servicio Móvil Marítimo, published 20 February 2002, [DGTM copy TM-011](https://www.directemar.cl/directemar/site/docs/20220526/20220526083646/c_7_reglamento_general_de_radiocomunicaciones_del_servicio_movil_maritimo.pdf) ("Última revisión mayo 2020"; no amendments listed). The official Ley Chile page returned no text, so this copy was not checked against it.

- **Scope.** The regulation covers ship and coast stations but excludes warships, naval units and **non-commercial recreational craft**; the maritime authority may regulate small craft by resolution (art. 1). Those resolutions were not searched. A recreational OceanMail boat in Chile is therefore outside this regulation, and its rules are **not found**.
- **Licences.** A DGTM licence is required for a ship station, a coast station or a base station (art. 56); a base station is a private coast station open only to one company's traffic (art. 2(11)).
- **Prohibited:** useless transmissions, superfluous signals or correspondence, unauthorized tests, false distress alerts, unassigned frequencies or emission types, and interference on distress and safety frequencies (art. 64). False identification is "absolutamente" prohibited (art. 55).
- **Calls to all stations:** no routine general-call procedure; "a todas las estaciones" / CQ appears only in the end-of-distress message (Anexo I.9).
- **Tests:** maximum precautions, no more than ten seconds, with the spoken call sign; prior consent of nearby coast stations where interference is possible (arts. 65 to 69).
- **Distress:** nothing prevents a ship, survival craft or person in danger from using "todos los medios de que disponga para lograr que se le preste atención" (Anexo A.1). A station not in distress may relay an alert only if the distressed unit cannot send it, or its master judges more help is needed, and must say it is not itself in distress (Anexo E). Urgency only on the master's order (Anexo L.7).
- **Automatic or unattended operation:** no general rule found.

| # | Transmission | Boat Station (commercial ship) | Shore gateway (coast or base station) | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear, leaning not allowed**: no general-call procedure, and useless or superfluous transmissions are prohibited (art. 64). | Same. A base station carries one company's traffic only. | **Unclear.** |
| 2 | Automatic answers | **Unclear.** | **Unclear.** | **Unclear.** |
| 3 | Grid status to all | **Unclear, leaning not allowed** (art. 64). | Same. | **Unclear.** |
| 4a | Emergency to all: distress | **Allowed**: any means (Anexo A.1). | A coast station relays alerts to all ships (Anexo D). | **Unclear.** |
| 4b | Relays | **Allowed only in the Anexo E cases**, stating the relaying station is not in distress. | Same. | **Unclear**; Anexo E presumes a master's judgement. |
| 5 | Tests | **Allowed with limits** (arts. 65 to 69); unauthorized tests prohibited (art. 64). | Same. | **Unclear.** |

Non-commercial recreational boats: not covered by Decreto 392; rules not found.

### 11.7 Peru

- The Reglamento del Decreto Legislativo 1147 (Decreto Supremo 015-2014-DE, 792 articles) is the maritime authority's general regulation. Its index lists "Seguridad y comunicaciones" (arts. 138 to 158) and "Estaciones costeras" (arts. 185 to 188), and its definitions cite SOLAS 74. Those articles could not be read: the official PDF was returned only in part.
- **Points 1 to 3: not found.** Who licenses a ship radio station (the transport ministry or DICAPI) was not shown either.

### 11.8 Philippines

- **Points 1 to 3: not found.** The three NTC memorandum circulars found for ship and coast stations (MC 4-09-88, MC 06-07-2004, MC 03-06-2016) refused the request, and no other primary source was read.

### 11.9 Colombia

Read: [Decreto 2061 de 1996](https://normograma.mintic.gov.co/mintic/compilacion/docs/decreto_2061_1996.htm), "Por el cual se reglamentan las telecomunicaciones del servicio móvil marítimo", articles 1 to 20 (the rest of the page was not readable). The page says it "no incluye análisis de vigencia"; articles 1 to 9 are marked as compiled into Decreto 1078 de 2015 and articles 10 to 20 as not compiled.

- **Licence and scope.** The Ministry of Communications (now MinTIC) licenses use of the maritime mobile bands (art. 5), and only persons doing maritime, port or river operations recognised by the competent authority may apply (art. 4). The licence does not authorise providing telecommunications services or letting third parties use the bands (art. 5, parágrafo). Public correspondence is excluded from the ship-movement and port-operations services (art. 2), and public correspondence to third parties through coast stations needs a long-distance operator (art. 9). No licence class for recreational craft was found.
- **Prohibited to all stations** (art. 7 i): "Las transmisiones inútiles", "La transmisión de señales y de correspondencia superfluas", false or misleading signals, signals without identification except as the ITU Radio Regulations allow, and use of channels for advertising, religious or political topics. Transmissions must be short and concise.
- **Calls to all stations, automatic or unattended operation, data:** not found in articles 1 to 20.
- **Distress and safety.** Safety-of-life traffic, such as distress, has "derecho absoluto a la transmisión" and "prioridad absoluta sobre todas las demás telecomunicaciones" (art. 7 a). No "any means" rule, relay rule or test rule was found in the part read.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear, leaning not allowed**: useless or superfluous transmissions are prohibited (art. 7 i). | Same; a licence carries no third-party traffic (art. 5). | **Unclear.** |
| 2 | Automatic answers | **Unclear.** | **Unclear.** | **Unclear.** |
| 3 | Grid status to all | **Unclear, leaning not allowed** (art. 7 i). | Same. | **Unclear.** |
| 4a | Emergency to all | **Allowed for distress**, with absolute priority (art. 7 a). | Same. | **Unclear.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Not found.** | Not found. | Not found. |

### 11.10 South Korea

- The only text read is KLRI's English translation of the Radio Waves Act as amended to December 2000, which the site calls "for reference only". It requires permission to open a wireless station (art. 19(1)) and delegates detail to a presidential decree and ministerial decrees. The articles on operating within the permitted purpose, distress traffic and operating methods (21 onward) were not readable, and the current act was not read. A later KLRI translation, as amended to Act 16019 (24 December 2018), was also tried: only articles 1 to 9-3 were readable, and they hold no operating rule.
- **Points 1 to 3: not found.**

### 11.11 Ecuador

- Since 19 March 2018 maritime mobile frequency titles (concession or authorisation) are handled by ARCOTEL, which controls "únicamente el uso de las frecuencias" and not the vessels; an applicant first registers a private network ([ARCOTEL](https://www.arcotel.gob.ec/titulos-habilitantes-para-el-servicio-movil-maritimo-deben-ser-tramitados-en-arcotel/)).
- The general Reglamento de Radiocomunicaciones (Resolución 556-21-CONATEL-2000, amended 2004; current status not shown) makes private systems "para uso exclusivo del usuario", forbids renting them to third parties (art. 7), and forbids codes or keys not authorised by the regulator (art. 32 c) and devices that make communications unintelligible without authorisation (art. 32 a). Stations must identify with call signs (art. 31 p).
- **Points 1 to 3: not found.** No maritime operating rule (calls to all stations, automatic operation, distress, tests) was found in the parts read. Art. 32 c may matter for compressed or binary frames; whether it reaches them is unclear.

### 11.12 Panama

- ASEP's classification lists "213 Servicio de comunicación móvil marítima", "Servicio móvil entre terminales a bordo de embarcaciones o entre éstas y otros puntos", as a Type B service offered under a telecommunications concession ([ASEP services](https://asep.gob.pa/direcciones/telecomunicaciones/servicios/)). No traffic or counterpart limit for service 213 is stated there.
- A 2026 ASEP public consultation on the frequency plan touches HF and VHF maritime segments but is an allocation table, not operating rules.
- **Points 1 to 3: not found.** Maritime operating rules (Autoridad Marítima de Panamá or ASEP) were not located.

### 11.13 Costa Rica

- The general telecommunications regulation (Decreto 34765-MINAE) defines frequency concessions granted by the Executive (art. 5(7)) and a class of bands "para seguridad, socorro y emergencia", including maritime safety (art. 9(d)). No article in the part read (1 to 19) mentions ship or coast stations.
- **Points 1 to 3: not found.**

### 11.14 Taiwan

- **Points 1 to 3: not found.** The Administrative Regulations on the Ship Radio Station exist in the official English database, but the site refused the request.

### 11.15 Singapore

- **Points 1 to 3: not found.** The radio-communication regulations could not be opened, and IMDA's ship station licence page returned only its headings.

### 11.16 Fiji

Read: [Maritime Radio Regulations 2014](https://msaf.com.fj/wp-content/uploads/2020/12/21.-Maritime_Radio_Regulations_2014_1-min.pdf) (Legal Notice 100, made 14 December 2014) and the Telecommunications Authority of Fiji (TAF) [maritime station licence page](https://taf.org.fj/maritime-station-license/).

- **Scope and licence.** The regulations apply to every Fiji ship "required by any maritime Regulations to carry radio communication equipment" (reg 4(1)); they set carriage, watch, logging and test duties under the Maritime Safety Authority, not operating rules. A maritime station licence from TAF is needed for a vessel operating in Fiji; its conditions were not shown.
- **Calls to all stations, automatic operation, purpose limits:** not found. HF narrow-band direct printing and DSC appear only as carriage equipment (reg 17).
- **Silence period:** on 2182 kHz "no transmission other than for distress may be made" during the silence periods (reg 2).
- **Tests.** DSC tested daily "without radiation of signals" and weekly "by means of a test call" to a coast station (Schedule 1); a weekly two-way radiotelephone call (Schedule 2).
- **Distress:** a person is designated for distress communications (reg 6(2)) and distress, urgency and safety traffic is logged (reg 13); no priority, "any means" or relay rule was found.
- **Points 1 to 3: mostly not found.** The operating rules would be in the TAF licence conditions, which were not read.

### 11.17 Guatemala

- **Points 1 to 3: not found.** Both copies of the general telecommunications law refused the request; no maritime rule was found.

### 11.18 Tonga

Read: [Radiocommunication Act](https://ago.gov.to/cms/images/LEGISLATION/PRINCIPAL/1930/1930-0006/RadiocommunicationAct_2.pdf), Cap. 35.04, 2016 revised edition.

- **Licence.** Nobody may install or work radio apparatus on a ship registered in Tonga except under a licence from the Minister (s 4(1)), who sets its purpose, terms and restrictions (s 4(2)); the schedule lists ship stations in commercial and private vessels and a "Limited Coast station". Licences follow any spectrum plan under the Communications Act (s 15). Radio-telegrams are a ministerial privilege unless licensed (s 7).
- **Ships in harbour.** Apparatus on a merchant ship in a harbour or bay may not be used "except with the special or general permission of the Minister" (First Schedule, reg 3).
- **Calls to all stations, automatic operation, data, HF:** not addressed.
- **Distress.** The operating rules "shall not apply to the use of radiocommunication for the purpose of making or answering signals of distress" (First Schedule, reg 7).
- **Points 1 and 2:** depend on licence conditions, which were not read: **unclear**. **Point 3:** distress is outside the rules; urgency and safety are not addressed.

### 11.19 Vanuatu

- **Points 1 to 3: not found.** The Maritime (Radio) Regulations could not be opened.

### 11.20 Russia

- **Points 1 to 3: not found.** The 2000 maritime radio rules exist, and a 2022 draft of replacement rules was published, but none of the copies could be opened, so neither their content nor which rules are in force was shown.

### 11.21 Papua New Guinea

- **Points 1 to 3: not found.** NICTA's licensing pages could not be opened.

### 11.22 Malaysia

- **Points 1 to 3: not found.** MCMC's class assignment and apparatus assignment documents could not be opened.

### 11.23 Samoa

- The Telecommunications Act 2005 has the Regulator issue radio spectrum licences (s 22) and allows exemption orders; the National Spectrum Management Plan defines the maritime mobile service but sets no ship-station rule and says spectrum use must be consistent with applicable international treaties (Plan 3.2(2)(d)).
- **Points 1 to 3: not found.** Operating rules would be in the Radio Spectrum Regulations, which were not read.

### 11.24 Indonesia

Read: [Permenkominfo 10/2022](https://jdih.komdigi.go.id/produk_hukum/view/id/831/t/peraturan+menteri+komunikasi+dan+informatika+nomor+10+tahun+2022) on frequency allocation for the maritime service (enacted 1 September 2022, marked in force), in full; [Permenhub PM 4/2023](https://peraturan.bpk.go.id/Download/311035/2023pmkemenhub004-compressed.pdf) on maritime telecommunications and vessel traffic services, to Pasal 33.

- **Licence.** "Setiap penggunaan Spektrum Frekuensi Radio untuk keperluan dinas maritim wajib terlebih dahulu mendapatkan Izin Stasiun Radio" (Permenkominfo 10/2022, Pasal 2(1)); no exemption for small or pleasure craft was found. Use must fit its assigned purpose (Pasal 2(2)). Ships sailing in international waters are registered with the ITU (Pasal 6(1)(a)).
- **Coast stations.** A coast station needs its own licence (PM 4/2023, Pasal 13). Coast stations carry ship-to-shore and ship-to-ship messages, public correspondence, position reports and distress, urgency and safety traffic (Pasal 27); GMDSS coast stations broadcast distress and safety information and keep a 24-hour watch (Pasal 21(3)). Coast stations may be operated remotely under conditions (Pasal 25).
- **Calls to all stations, automatic ship stations, HF data:** not found in the parts read.
- **Distress.** Stations keep watch on VHF channel 16 and "wajib memberikan pertolongan pada saat terjadi marabahaya" (must assist in distress) (Permenkominfo 10/2022, Pasal 9). Priority, relays and tests were in the unread part of PM 4/2023.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** Licensed use must fit its purpose (Pasal 2(2)). | **Unclear.** | **Unclear.** |
| 2 | Automatic answers | **Unclear.** | **Unclear**; remote coast-station operation is allowed under conditions (PM 4/2023 Pasal 25). | **Unclear.** |
| 3 | Grid status to all | **Unclear.** | **Unclear.** Coast-station broadcasts named are distress, safety and time signals (Pasal 21(3)). | **Unclear.** |
| 4a | Emergency to all | **Unclear**; duty to assist (Pasal 9(3)). | Coast stations broadcast distress and safety information (Pasal 21(3)). | **Unclear.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Not found.** | Not found. | Not found. |

### 11.25 El Salvador

Read: [Ley de Telecomunicaciones, Decreto 142](https://www.asamblea.gob.sv/sites/default/files/documents/decretos/171117_072910940_archivo_documento_legislativo.pdf) (Asamblea Legislativa copy, with amendment markers), articles 1 to 9-C only.

- **Licence.** In the part read, spectrum "uso regulado" is "aquel que requiere de una concesión", and SIGET issues the rules for each category. No maritime service, ship station or coast station appears in that part.
- **Points 1 to 3: not found.** The rest of the law (including its frequency table) was not readable, and no SIGET maritime operating rule was located.

### 11.26 Honduras

Searched: the Dirección General de la Marina Mercante circular "Comunicado CONATEL Licencias de Servicio Móvil Marítimo" (2023); the page has no text and its PDF is a scan with no readable text. CONATEL resolution [NR003-22](https://www.conatel.gob.hn/doc/Regulacion/resoluciones/2022/NR003-22.pdf) refused the request.

- **Points 1 to 3: not found.** The circular's title shows that CONATEL licenses the maritime mobile service, but its terms were not read.

### 11.27 Nicaragua

Searched: the Reglamento General de Radio-comunicaciones on the Asamblea Nacional legislation database (legislacion.asamblea.gob.ni); the site refused the request (robots rule). No TELCOR maritime rule was located.

- **Points 1 to 3: not found.**

### 11.28 China

Read: [船舶无线电台执照核发办法](https://xxgk.mot.gov.cn/2020/gz/202112/W020220809587141892370.pdf) (Ministry of Transport, (89)交无委字75号, in force from 10 February 1989; no amendment shown, current status not confirmed), all nine articles; [水上无线电管理规定（征求意见稿）](https://zqyj.chinalaw.gov.cn/readmore?id=4477&listType=2) (Ministry of Transport draft for comment, 2021), all 78 articles. **The draft is not in force** (its art. 78 leaves the start date blank); it is reported only to show the direction of travel.

- **Licence (in force).** A ship's radio station "必须持有船舶无线电台执照，方准使用" (must hold a ship radio station licence before use) (1989 rules, art. 7). No exemption for small or pleasure craft was found.
- **Points 1 to 3 in force: not found.** The 1989 rules cover licensing only.
- **Draft only.** Use must follow the licence and "不得擅自扩大使用范围或者改变其用途" (art. 15); "核准频率以外的发射" and superfluous or unidentified transmissions are banned (art. 37). Calls that need a shore relay go through a licensed coast station or satellite gateway (art. 48). Distress has "绝对优先权" (art. 42), and in distress any necessary means may be used (arts. 45 to 46). Calls to all stations, ship broadcasts and tests were not found.

### 11.29 Thailand

Read: [NBTC notification on criteria for using frequencies in the maritime mobile service](https://laws.md.go.th/laws-implement/home/detail/222/?sID=222) (signed 30 November 2020, in force 6 July 2021; replaces the 2018 notification), Marine Department copy with an English translation, in full. The page says the Thai PDF is authoritative; it was not read.

- **Licence.** Users must also hold the relevant radiocommunication licence (clause 10); NBTC assigns the call sign or MMSI (clause 8). Fishing vessels are exempt from the application fee only (clause 10). No small-craft exemption was found.
- **Purpose.** Use "ต้องเป็นไปเพื่อวัตถุประสงค์อย่างหนึ่งอย่างใดดังต่อไปนี้" (must serve one of the listed purposes) (clause 5): ship movement and navigation safety data, ship-to-shore or ship-to-ship communication, emergency or search and rescue, and on-board communication. Voice users and MMSI equipment must identify themselves under RR Article 19 (clause 9).
- **Calls to all stations, automatic operation, HF data, relays, tests:** not found. "Automatic" appears only in the name of AIS (appendix item 8).
- **Distress.** Emergency and search and rescue are a permitted purpose (clause 5(3)); EPIRB and SART bands are listed (appendix items 6 and 7). Priority order was not found.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** Ship-to-ship and ship-to-shore communication is a permitted purpose (clause 5(2)); calls to all are not addressed. | **Unclear.** | **Unclear.** |
| 2 | Automatic answers | **Not found.** | Not found. | Not found. |
| 3 | Grid status to all | **Unclear**; must fit a clause 5 purpose. | **Unclear.** | **Unclear.** |
| 4a | Emergency to all | **Likely allowed** as an emergency purpose (clause 5(3)). | **Likely allowed** (clause 5(3)). | **Unclear.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Not found.** | Not found. | Not found. |

### 11.30 Vietnam

Read: [Văn bản hợp nhất 20/2026/VBHN-NĐ-BKHCN](https://congbao.chinhphu.vn/cong-bao/cong-bao-so-505-vbhn-ngay-09-09-2026-47461.htm) (7 September 2026; consolidates Nghị định 63/2023/NĐ-CP detailing the Radio Frequency Law 42/2009/QH12, as amended by Nghị định 163/2024, 229/2025 and 15/2026), Official Gazette 505-VBHN, articles 1 to about 34. The rest, including any operating articles, was not readable.

- **Licence.** "Đài tàu là đài di động đặt trên tàu thuyền, các phương tiện nổi" (a ship station is a mobile station on a vessel or floating craft) (art. 3.3); its licence is issued by the Cục Tần số vô tuyến điện through its regional centres (art. 5.2). No exemption was found in the part read.
- **Points 1 to 3: not found** in the part read. Calls to all stations, automatic stations, data, distress priority, relays and tests were not reached.

### 11.31 Brunei

Read: [Telecommunications (Radio-communication) Regulations, 2013](https://www.agc.gov.bn/wp-content/uploads/2026/07/S-86-2013-TELECOMMUNICATIONS-RADIO-COMMUNICATION-REGULATIONS-2013.pdf) (S 86/2013, made 4 December 2013 under the Telecommunications Order 2001), in full. Not read: the 2020 amendment (S 43/2020, which the AITI list says amends the schedule only) and sections 3 and 36 of the Order, which reg. 24(1) names as privileges and exemptions.

- **Licence.** Radio equipment may not be operated "otherwise than as authorised by" an apparatus, spectrum or class licence (reg. 24(1)). A "Ship Apparatus licence" (reg. 30(1)(g)) "may be granted by the Authority" (reg. 51(1)) for a vessel registered or licensed in Brunei (reg. 52). Pleasure vessels are exempt only from the operator-certificate condition (reg. 51(1)(b)), not from the licence.
- **Purpose and use.** Unless the Authority permits, use outside the licence is not authorised (reg. 15(2)); licence particulars may not be changed without approval (reg. 32(2)). "The transmission of superfluous signals by a radio-communication equipment is prohibited" (reg. 80(1)). Ship equipment may be used in territorial waters "for the purposes of safety of navigation, life or property" (reg. 55(2)(a)).
- **Calls to all stations, automatic operation, HF data, relays:** not found for ship stations. The limits on calling, plain language and operator presence in reg. 46 and 48 apply to amateur licensees only.
- **Tests.** "No test, trial or practical transmission shall be permitted except in such circumstances" as the regulation sets (reg. 80(2)); without prior approval tests must use a dummy load (reg. 80(3)).
- **Distress.** No priority scheme was found; false or misleading messages likely to endanger safety are banned (reg. 80(4)(d)).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** Must fit the licence (reg. 15(2)); no rule on calls to all. | **Unclear.** | **Unclear.** |
| 2 | Automatic answers | **Not found.** | Not found. | Not found. |
| 3 | Grid status to all | **Unclear**; superfluous signals are banned (reg. 80(1)). | **Unclear.** | **Unclear.** |
| 4a | Emergency to all | **Likely allowed** for safety of life or property in territorial waters (reg. 55(2)(a)). | **Unclear.** | **Unclear.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Restricted**: on a dummy load unless approved (reg. 80(2) to (3)). | Same. | Same. |

### 11.32 Cambodia

Searched: the Telecommunication Regulator of Cambodia [prakas list](https://www.trc.gov.kh/en/laws-and-regulations/prakas/2/), page 2 of 3. It lists a 2010 prakas on type approval of radiocommunication equipment and a 2010 delegation of radiocommunication services, but no maritime prakas. Pages 1 and 3 were not read.

- **Points 1 to 3: not found.**

### 11.33 North Korea

Searched: no official text of the Radio Wave Control Law (전파관리법) was located. A private research site publishes an unofficial English translation of the 2023 revision; it is not a primary source and was not used.

- **Points 1 to 3: not found.**

### 11.34 Timor-Leste

Searched: the [Autoridade Nacional de Comunicações legislation list](https://www.anc.tl/pt/legislation/). It lists Decreto-Lei 15/2012 (telecommunications sector rules), its first amendment Decreto-Lei 31/2024, and Decreto do Governo 9/2008 (mobile services). No radio or maritime instrument is listed, and the decrees themselves were not read.

- **Points 1 to 3: not found.**

### 11.35 Solomon Islands

Read: the Telecommunications Commission [radio spectrum licensing page](https://www.tcsi.org.sb/index.php/resources/licensing/radio-spectrum) (last reviewed 19 September 2026). Not read: Part 7 of the Telecommunications Act 2009 and the National Radio Frequency Spectrum Plan, which the page cites.

- **Licence.** "The Commission issues radio frequency spectrum licences" for services that include "Maritime radio services" (form TC001). No exemption was found.
- **Points 1 to 3: not found.** The page sets no operating conditions.

### 11.36 Kiribati

Searched: the Communications Commission of Kiribati "Radiocommunications Rule" page (cck.ki), which refused the request. The Communications Act 2013 was not read.

- **Points 1 to 3: not found.**

### 11.37 Tuvalu

Read: [Telecommunications (Radio) Regulations, Cap. 35.05.2](https://tuvalu.tradeportal.org/media/TelecommunicationsRadioRegulations_1.pdf) (made 19 March 1984; 2008 Revised Edition), Tuvalu Trade Portal copy, in full. Not read: the Telecommunications Act and any later amendment; whether this edition is still current was not confirmed.

- **Licence.** Licence classes include "ship station licences" (reg. 3(1)(b)); "A licence authorizes the licensee to install and use a station of the class to which it relates" (reg. 3(2)). The Telecommunications Authority grants it (form 2). A ship station is a maritime mobile station on any vessel other than a permanently moored one or a survival raft (reg. 2). No exemption was found.
- **Use.** "All stations shall be operated only in accordance with internationally accepted standards and on wave-lengths internationally assigned for the purpose" (reg. 7). This points to the ITU Radio Regulations without restating them.
- **Calls to all stations, automatic operation, data, identification, relays:** not found.
- **Distress and tests.** An emergency station licence (free) allows use only on an ITU emergency frequency, "in case of emergency or for the purpose of improving safety", and for tests "to the minimum extent necessary" (reg. 6(1)). It may be combined with another licence (reg. 6(2)).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear**; must follow internationally accepted standards (reg. 7). | **Unclear.** | **Unclear.** |
| 2 | Automatic answers | **Not found.** | Not found. | Not found. |
| 3 | Grid status to all | **Unclear** (reg. 7). | **Unclear.** | **Unclear.** |
| 4a | Emergency to all | **Allowed** on ITU emergency frequencies under an emergency station licence (reg. 6(1)). | **Unclear.** | **Unclear.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Allowed** on an emergency station to the minimum extent necessary (reg. 6(1)(a)); otherwise not found. | Not found. | Not found. |

### 11.38 Nauru

Read: [Communications and Broadcasting (Radio Spectrum Management) Regulations 2024](https://ronlaw.gov.nr/assets/docs/laws/2024/Communications%20and%20Broadcasting%20(Radio%20Spectrum%20Management)%20Regulations%202024_serv6.pdf) (SL 17 of 2024, made under s. 144 of the Communications and Broadcasting Act 2018, commenced 9 May 2024), RONLAW copy, regs 1 to 24(1)(a). The rest (regs 24(1)(b) to 88, including the operating, test-licence and exemption rules) came back only as a summary and is not used.

- **Licence.** "A person shall hold a valid radio spectrum licence issued by the Authority" to possess, install or use radio equipment (reg. 5(2)); doing so without one is an offence (reg. 5(3)). A "ship station licence" is a station licence the Authority may issue (reg. 18(1)(a)), where the ship has a valid Safety Radio Certificate (reg. 24(1)(a)). Licences are subject to the exemptions in Division 4 (reg. 9(4)), which was not read.
- **Points 1 to 3: not found** in the part read.

### 11.39 Marshall Islands

Read: [Radio Communication Act 1993](https://rmiparliament.org/cms/images/LEGISLATION/PRINCIPAL/1993/1993-0042/1993-0042_1.pdf) (40 MIRC Ch. 3; P.L. 1993-42, amended by P.L. 1994-99, revised 2003), in full. The regulations the Secretary of Transportation and Communication issues under s. 303 were not located.

- **Licence.** A "ship station" is a maritime mobile station "on board a vessel which is not permanently moored" (s. 302(u)). Licensing of stations is left to the regulations (s. 304(3)(d)); "No person has a right to possess or use radio transmission equipment" that does not comply with the Act or the regulations (s. 309).
- **Distress.** The secrecy rule in s. 305 does not apply to communications "relating to a ship in distress" (s. 305(5)).
- **Points 1 to 3: otherwise not found.**

### 11.40 Federated States of Micronesia

Read: [Chapter 5, Authorized Radio Frequency Usage](https://www.tci.gov.fm/documents/communications/regulations/fsmc-title21-ch05.pdf), of the regulations made under the FSM Radio Communications Act of 1991 (Code title 21), ss. 5.0 to 5.14.2. The rest (including violations and penalties) came back only as a summary and is not used. No date or status is shown, and the regulations may predate the Telecommunications Act 2014.

- **Licence.** In general a licence is needed before any emitter is turned on (s. 5.1). But shipborne MF, HF and VHF radios "do not require an individual radio license"; "Such authorizations are granted by regulation", provided the equipment meets Annex C (s. 5.3.5(1); Annex C not read). Coast stations need a business radio licence (s. 5.3.5(1)); other maritime stations need a licence (s. 5.3.5(2)).
- **Use.** Use "shall be made only as authorized" by the Department (s. 5.0). A maritime mobile station "is subject to the applicable provisions" of the ITU Radio Regulations (s. 5.9.2).
- **Automatic operation.** "Stations which are entirely automatic in their operation" are "exempt from these requirements" on identification (s. 5.9.2(9)); automatic Morse identification is allowed for radiotelephone stations (s. 5.9.2(8)). Otherwise each station sends its call sign "at least once an hour" (s. 5.9.2(2)). This assumes automatic stations exist; it does not authorise them.
- **Emergency.** "In an emergency it is permissible to operate temporarily on regularly assigned frequencies" in a manner other than the assignment (s. 5.2(1)). The emergency is narrow: it "must actually exist or imminently threaten", and means "a situation of temporary duration" from "a natural catastrophe or other occurrence that seriously affects the welfare of a community or of an area" to the extent of "endangering human life and property", where special communication facilities "are required temporarily" (s. 5.2(2)). Operation ends once "substantially normal communication facilities are restored" (s. 5.2(3)). One vessel's own distress or urgency does not obviously meet this definition. Calls to all stations, relays and tests were not found.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear**; ITU Radio Regulations apply (s. 5.9.2). | **Unclear.** | **Unclear.** |
| 2 | Automatic answers | **Unclear**; fully automatic stations are contemplated (s. 5.9.2(9)). | **Unclear.** | **Unclear**; same. |
| 3 | Grid status to all | **Unclear.** | **Unclear.** | **Unclear.** |
| 4a | Emergency to all | **Allowed only in an emergency as s. 5.2(2) defines it** (an actual or imminent event seriously affecting a community or area, endangering life and property, needing temporary special facilities), temporarily on assigned frequencies. One vessel's own distress or urgency outside that definition: **unclear**. | **Same** (s. 5.2). | **Unclear.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Not found.** | Not found. | Not found. |

### 11.41 Palau

Searched: the [Radio Frequency Licensing Rules](https://www.palaugov.pw/wp-content/uploads/2022/06/Radio-Frequency-Licensing-Rules-Draft-for-APA-Rulemaking-2.pdf), marked "Draft for Consultation" (15 September 2021), first half read; and RPPL 10-17 (Telecommunications Regulatory Framework, 2017), whose PDF is a scan with no readable text. **The draft is not in force**: it would require a licence from the Bureau of Communications for any radio apparatus "on board any local vessel" operated in Palau. Its ship station and emergency rules were in the unread half.

- **Points 1 to 3: not found** in force.

### 11.42 Cook Islands

Searched: the Ministry of Transport [domestic maritime legislation list](https://www.transport.gov.ck/legislation/maritime/domestic/) (Maritime Transport Act 2008, Ship Registration Act 2007, the Shipping Licence Ordinance 1963, and 2014 rules including SOLAS and non-convention ship rules). No title is about radio, and none was opened; the SOLAS Rules 2014 are the most likely place for radio carriage rules. The PacLII table of acts refused the request.

- **Points 1 to 3: not found.**

### 11.43 Niue

Searched: the Niue Radio Regulations 1972 (SR 1972/128). The Niue Trade Portal copy is a scan with no readable text, and the New Zealand legislation site that also holds them refuses requests (see 11.3).

- **Points 1 to 3: not found.**

## 12. Coastal Europe

Points 1 to 3 per country, as for the Pacific. To cover each country once across the remaining regions, this section takes the Atlantic and Baltic coasts of Europe. Belgium, the Netherlands and Norway are left to the North Sea, Iceland and the Faroe Islands to the North Atlantic, and the Mediterranean coasts to the Mediterranean. France is covered here, including its Pacific territories. Every country here has been searched once; "Not found" lists what was searched. A draft rule is reported as a draft and never as law.

### 12.1 Status by country

| Country | Status | Sources searched |
|---|---|---|
| United Kingdom | Partly answered (12.2). | Ofcom terms and conditions for the Ship Radio and Ship Portable Radio Licence (version 1, published 18 May 2021), clauses 1 to 16 and schedules 1 to 3 read; version 2 (licences issued from 13 November 2022) not read; Wireless Telegraphy Act 2006 not read. |
| Ireland | Not found (12.3). | Wireless Telegraphy (Ship Station Radio Licence) Regulations 2006 (S.I. 414/2006) on the Irish Statute Book: the site refused the request. |
| France (with its Pacific territories) | Mostly not found (12.4). | ANFR licence and MMSI page read; the ship safety rules (arrêté of 23 November 1987, division 221, chapter 221-IV) on Légifrance refused the request. French Polynesia, New Caledonia and Wallis and Futuna not searched separately. |
| Germany | Partly answered (12.5). | Bundesnetzagentur general assignments Vfg. 52/2023 (mobile maritime and inland-waterway radio) and Vfg. 51/2023 (autonomous maritime radio devices), both valid to 31 December 2033, read in full; Seefunk page read in part; the TKG itself not read. |
| Spain | Not found (12.6). | Real Decreto 1185/2006 (maritime radiocommunications on Spanish civil ships), BOE consolidated text: the site refused the request (robots rule). |
| Portugal | Not found (12.7). | ANACOM maritime mobile service page: the site refused the request. |
| Denmark | Partly answered (12.8); current status of the order not confirmed. | Bekendtgørelse nr. 2234 of 1 December 2021 on use of radio frequencies without a licence (in force 1 January 2022), retsinformation PDF, sections 1 to 22 and annex 1 read; the rest came back only as a summary and is not used; whether a later order has replaced it was not checked. |
| Sweden | Mostly not found (12.9). | PTSFS 2025:1 on exemptions from the licence duty (decided 20 February 2025), read to chapter 3, section 223; the entry-into-force provision was cut off. |
| Poland | Mostly not found (12.10). | UKE page on maritime and inland-waterway permits (18 December 2026) read in full; the Minister of Digital Affairs' regulation of 12 November 2026 (Dz. U. 2026 poz. 1500) not read. |
| Finland | Not found (12.11). | Traficom regulation 15 AV/2025 M on licence-exempt radio transmitters (in force 31 March 2025) read in full: it does not cover maritime VHF, DSC, AIS or beacons. |
| Estonia | Not found (12.12). | Regulation on conditions for licence-exempt radio equipment on Riigi Teataja: the page needs JavaScript and returned no text. |
| Latvia | Mostly not found (12.13); current status not confirmed. | Cabinet Regulation No. 30 of 12 January 2016 on use and maintenance of ship radio and navigation equipment, as amended by No. 510 of 14 August 2018, likumi.lv, points 1 to 119 and annex 1 up to table 2.7 read; annexes 2 and 3 came back only as a summary and are not used; the in-force marker could not be read. The radio licence rules (likumi.lv 340434) not read. |
| Lithuania | Not found (12.14). | RRT order 1V-893 on frequencies usable without a separate licence, on e-tar.lt: the site refused the request (robots rule). RRT frequency-use page read in part; it has no maritime content in the part read. RRT ship and aircraft stations page not read. |

### 12.2 United Kingdom

Read: Ofcom, [Ship Radio Licence and Ship Portable Radio Licence terms and conditions](https://www.ofcom.org.uk/siteassets/resources/documents/manage-your-licence/ships/emf-ship-licence-terms-and-conditions.pdf?v=325993), version 1 (published 18 May 2021), clauses 1 to 16 and schedules 1 to 3; schedule 4 came back only as a summary and is not used. Ofcom's [terms page](https://www.ofcom.org.uk/spectrum/radio-equipment/terms-conditions) says version 2 applies to all licences issued from 13 November 2022; version 2 was not read, so what follows may not match a current licence.

- **Licence.** The terms form part of "each Ship Radio Licence or Ship Portable Radio Licence" issued by Ofcom under the Wireless Telegraphy Act 2006 (clauses 1 and 2). The duty to hold a licence is in the Act, which was not read.
- **Permitted uses (a closed list).** A ship radio may be used "to send messages to other ship stations, coast stations, aircraft stations" and satellite stations; to receive from them; to send to and receive from "any radio station" any message "necessary for the safety" of life or for navigational safety; and for public correspondence through stations linked to a public telecommunication system (schedule 1, para 1). A ship portable radio has a shorter list and works only within UK, Channel Islands or Isle of Man territorial seas (schedule 2, paras 1 and 2).
- **Calls to all stations, broadcasts, automatic operation, data:** not addressed. DSC and AIS appear only as permitted equipment and bands (schedule 1, para 11; schedule 2, para 3(e)).
- **Identification.** Every transmission is identified by call sign, MMSI, hovercraft mark or vessel name (schedule 1, para 6), and "None of the information referred to in clause 6 shall be sent in code" (para 7).
- **Emergency.** "In the event of an emergency where there is a risk to life, the radio equipment may be used by any person to summon assistance" (clause 12), and may then be used anywhere (schedule 1, para 2). Relays and tests were not found.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** Messages "to other ship stations" are permitted (sched. 1, para 1(a)); messages to "any radio station" only for safety (para 1(c)). | **Not covered**; a shore station needs a different licence, not read. | **Not covered**; not read. |
| 2 | Automatic answers | **Not found.** | Not covered. | Not covered. |
| 3 | Grid status to all | **Unclear.** Messages "to other ship stations, coast stations, aircraft stations and satellite stations" are permitted with no content condition (sched. 1, para 1(a)), so grid status to those station classes is not excluded by para 1; whether a one-to-many data transmission meets the licence's other conditions was not established. Para 1(c) adds safety messages to any radio station. | Not covered. | Not covered. |
| 4a | Emergency to all | **Allowed for safety of life or navigation under the licence**: the closed list allows a message "necessary for the safety" of life or for navigational safety to "any radio station" (sched. 1, para 1(c)), and anyone may use the radio to summon help where life is at risk (clause 12). This is the licence's own safety purpose, not distress, urgency and safety generally; other urgency messages sent as data: unclear. | Not covered. | Not covered. |
| 4b | Relays | **Not found.** | Not covered. | Not covered. |
| 5 | Tests | **Not found.** | Not covered. | Not covered. |

### 12.3 Ireland

Searched: the Wireless Telegraphy (Ship Station Radio Licence) Regulations 2006 (S.I. 414/2006) on the Irish Statute Book; the site refused the request. ComReg's licence guidelines were found but not read.

- **Points 1 to 3: not found.**

### 12.4 France

Read: the ANFR [licence and MMSI page](https://www.anfr.fr/gerer/radiomaritime/licence-mmsi). The ship safety rules (arrêté of 23 November 1987, chapter 221-IV on radiocommunications) on Légifrance refused the request. The rules for French Polynesia, New Caledonia and Wallis and Futuna were not searched separately.

- **Licence.** To use a fixed or portable VHF, with or without DSC, a Cospas-Sarsat beacon "ou tout autre équipement radioélectrique à bord d'un navire", "une autorisation administrative est exigée, celle-ci est appelée « licence »". It is free and renewed yearly. ANFR manages ship station licences by delegation from the Direction des Affaires Maritimes. No exemption was found.
- **Identification.** The MMSI "devra être codé sur tous les équipements concernés" and may not be reused on another vessel.
- **Points 1 to 3: not found.**

### 12.5 Germany

Read: Bundesnetzagentur [Vfg. 52/2023](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/_DL/MobilfunkDectWlanCBFunk/vfg52_2023.pdf?__blob=publicationFile&v=2), general assignment of frequencies for mobile maritime and inland-waterway radio (under s. 91 TKG 2021; valid to 31 December 2033), in full; [Vfg. 51/2023](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/_DL/MobilfunkDectWlanCBFunk/vfg51_2023.pdf?__blob=publicationFile&v=2), general assignment for autonomous maritime radio devices (AMRD; valid to 31 December 2033), in full; and the [Seefunk page](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/SpezielleAnwendungen/Seefunk/artikel.html) in part. The quotes come from PDF text extraction and should be checked against the PDFs before legal use.

- **Licence.** Mobile maritime frequencies are "allgemein zugeteilt" (generally assigned) since 1 June 2013, but use needs a prior number assignment (Seefunk page): "Die Nutzung der Frequenzen setzt eine vorherige Erteilung einer Ship Station Licence" voraus (Vfg. 52/2023, I.1). Fixed stations ("ortsfeste Funkstellen") need an individual frequency assignment (preamble), so a shore gateway is outside this general assignment.
- **Purpose and content.** "Die Frequenznutzung ist nur im Zusammenhang mit der bestimmungsgemäßen Aussendung von Nutzsignalen gestattet." Continuous signals, transmissions without message content and "rundfunkähnliche Aussendungen" (broadcast-like transmissions) "sind nicht gestattet" (I.2). For aircraft using maritime radio, use is "nur zur Kommunikation mit Seefunkstellen oder Schiffsfunkstellen zulässig" (I.7). Further rules are in Article 52 of the Radio Regulations, which the assignment cites.
- **Data.** HF data frequencies and VDES data channels are assigned (II.2.2, II.4.1.1; the HF tables are in III.2.2.1 and III.2.2.2, capped at "maximal 100 Bd für FSK und 200 Bd für PSK"); channel 70 is DSC only (II.4.1.2).
- **HF bandwidth.** For ship stations with HF equipment the bandwidth is "J2D < 0,3 kHz digitale Kommunikation" (III.2.1, page 4). Mercury at BW2300 occupies about 2.2 kHz (section 9.3), so it does not fit the HF data assignment whatever the addressing. Only a narrowband mode under 0.3 kHz would; whether Mercury has one was not checked.
- **Automatic devices.** Vfg. 51/2023 covers AMRD, "mobile Funkstellen auf See, die unabhängig von einer See- bzw. Küstenfunkstelle senden". Group A (man-overboard devices with DSC and AIS, mobile AtoN) may in open-loop mode send a "DSC-Alarmierung an alle Schiffe", first to the own ship and only then to all ships (II.1.1). Group B covers other devices, limited to AIS channel 160.900 MHz, 100 mW and an antenna 1 m above the water (I.5, II.2). Transmissions without message content are not allowed (I.7). This expressly allows a device to call all ships on its own, but only for a person overboard.
- **Identification.** Inland-waterway radio may not transmit without its ATIS identity (Vfg. 52/2023); AMRD must carry a nine-digit ITU-R M.585 identity (Vfg. 51/2023, I.1).
- **Distress.** Channel 16 for aircraft is "nur für Notverkehr, Dringlichkeits- und Sicherheitsanrufe" (II.4.1.4); GMDSS frequencies follow Appendix 15 of the Radio Regulations. Relays and tests were not found.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear**; must be a purposeful signal with message content (I.2) under RR Article 52. On HF, **not allowed at BW2300**: J2D data is limited to under 0.3 kHz (III.2.1). | **Not covered**; needs an individual assignment. | **Not allowed as a broadcast**; AMRD rules cover only listed device types. |
| 2 | Automatic answers | **Not found.** | Not covered. | **Not found** outside AMRD group A alarms. |
| 3 | Grid status to all | **Not allowed** if broadcast-like ("rundfunkähnliche Aussendungen", I.2). | Not covered. | **Not allowed** (I.2; Vfg. 51/2023 I.7 for content-free transmissions). |
| 4a | Emergency to all | **Unclear.** The only distress rule read limits aircraft use of channel 16 to distress, urgency and safety calls (II.4.1.4) and points to Appendix 15 for GMDSS; the Radio Regulations themselves were not read, and the assignment bans "rundfunkähnliche Aussendungen" (I.2). | Not covered. | **Allowed only** for man-overboard devices: DSC alert to all ships after the own ship (Vfg. 51/2023, II.1.1). |
| 4b | Relays | **Not found.** | Not covered. | Not found. |
| 5 | Tests | **Not found.** | Not covered. | Not found. |

### 12.6 Spain

Searched: Real Decreto 1185/2006, the regulation on maritime radiocommunications on board Spanish civil ships, on the BOE consolidated text; the site refused the request (robots rule).

- **Points 1 to 3: not found.**

### 12.7 Portugal

Searched: ANACOM's page on the maritime mobile and maritime mobile-satellite service; the site refused the request. Decreto-Lei 73/2007 was found but not read.

- **Points 1 to 3: not found.**

### 12.8 Denmark

Read: [Bekendtgørelse nr. 2234 om anvendelse af radiofrekvenser uden tilladelse](https://www.retsinformation.dk/eli/lta/2021/2234/pdf) (Energistyrelsen, 1 December 2021; in force 1 January 2022), sections 1 to 22 and annex 1. The rest came back only as a summary and is not used. Whether a later order has replaced this one was not checked; the search results also list a 2022 order marked historic, so treat this as possibly out of date.

- **Licence.** Frequencies for maritime services in annex 1 "må anvendes uden tilladelse i skibe" (s. 2(1)), on conditions that include certificates, call signs and identification numbers (s. 2(2)). The ship must hold a valid call sign and identification number from Søfartsstyrelsen (annex 1, item 2(2)); only a certificate holder, or someone under their supervision, may operate it (annex 1, item 3).
- **Conditions.** Minimum power needed for a reliable link (item 2(4)). "Der må ikke foretages falske eller vildledende udsendelser", nor transmissions whose identity is missing or false (item 2(5)). In a Danish port, ship radio "må kun anvendes til nødkorrespondance", except VHF, satellite terminals and on-board communication (item 2(6)). Leisure-craft channels L1 and L2 are for "interskibskommunikation i lystfartøjer" in Scandinavian waters only (item 2(8)).
- **Calls to all stations, broadcasts, automatic operation, data, relays, tests:** not found in the part read.
- **Distress.** Secrecy does not apply to distress signals (s. 20(2)); 406 MHz beacons may not be used on land (annex 1, item 1.6.3).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear**; must be identified and not misleading (item 2(5)). | **Not covered**; land stations get call signs on application (s. 6 to 8), not read further. | **Unclear.** |
| 2 | Automatic answers | **Not found.** | Not covered. | Not found. |
| 3 | Grid status to all | **Unclear.** | Not covered. | **Unclear.** |
| 4a | Emergency to all | **Unclear.** Item 2(6) keeps distress traffic as the only ship radio use allowed in a Danish port; it is an exception to a port ban, not a grant of one-to-many data, and calls to all, broadcasts and data were not found in the part read. | Not covered. | **Unclear.** |
| 4b | Relays | **Not found.** | Not covered. | Not found. |
| 5 | Tests | **Not found.** | Not covered. | Not found. |

### 12.9 Sweden

Read: [PTSFS 2025:1](https://pts.se/contentassets/b05c8a7d01a64783aafc6a19e1b78590/ptsfs-2025-1-foreskrifter-om-undantag-fran-tillstandsplikt-for-anvandning-av-vissa-radiosandare.pdf), Post- och telestyrelsen's rules on exemptions from the licence duty under chapter 3, section 4 of the Electronic Communications Act (2022:482) (decided 20 February 2025), up to chapter 3, section 223.

- **Licence.** Only "Radiosändare på utländskt fartyg inom svenskt inre vatten och svenskt territorialhav" are exempt on the maritime bands, if the flag state has issued a licence or equivalent (ch. 3, s. 3). No exemption was found for maritime VHF, DSC or AIS on Swedish ships, so they appear to need a PTS licence (PTS publishes a licence form for commercial vessels).
- **Points 1 to 3: not found.** Use by foreign ships follows "internationella överenskommelser om maritim kommunikation" (ch. 3, s. 3), without further detail.

### 12.10 Poland

Read: UKE (Office of Electronic Communications) [page on maritime and inland-waterway permits](https://bip.uke.gov.pl/jak-uzyskac-rezerwacje--pozwolenie--zezwolenie-tresc/pozwolenia-morskie-i-zeglugi-srodladowej,4.html) (18 December 2026). The regulations it cites were not read.

- **Licence.** A ship station needs a radio permit (form rm-s, valid up to 10 years); operating maritime transmitters "wymaga posiadania świadectwa operatora urządzeń radiowych". Since 17 November 2026, autonomous maritime radio devices (AMRD) may be used without a permit under a regulation of the Minister of Digital Affairs of 12 November 2026 (s. 3(1)(15) and annex 17; items 1 to 3 are man-overboard devices). No exemption for leisure craft was found.
- **Points 1 to 3: not found.** Handheld radios are limited to the maritime and inland-waterway service in Polish waters.

### 12.11 Finland

Read: Traficom [regulation 15 AV/2025 M](https://www.traficom.fi/files/media/regulation/M%C3%A4%C3%A4r%C3%A4ys%2015AV2025M.pdf) on the common frequencies and use of licence-exempt radio transmitters (given 27 March 2025, in force 31 March 2025), in full. It covers ship-borne mobile network base stations and satellite terminals but not maritime VHF, DSC, AIS or distress beacons, so those appear to need a Traficom licence; the licence terms were not read.

- **Points 1 to 3: not found.**

### 12.12 Estonia

Searched: the regulation on conditions of use and technical requirements for licence-exempt radio equipment on Riigi Teataja; the page needs JavaScript and returned no text.

- **Points 1 to 3: not found.**

### 12.13 Latvia

Read: [Cabinet Regulation No. 30](https://likumi.lv/ta/id/279823) "Kuģu radio un navigācijas aprīkojuma izmantošanas un apkalpošanas noteikumi" (Riga, 12 January 2016), as amended by Regulation No. 510 of 14 August 2018, points 1 to 119 and annex 1 up to table 2.7. It applies to ships on the Latvian Ship Register (point 1). The page's in-force marker could not be read, so whether this is the current text is not confirmed.

- **Licence.** No point requires a ship station licence or names who issues it. The inspection certificate form in annex 1 asks whether a valid "kuģa radiostacijas atļauja" is on board, so a licence exists, but its rules were not read. Leisure craft (categories A to D, point 2.1) have equipment duties (points 23, 24 and 26); no licence exemption for them was found. The MMSI is assigned by VAS "Elektroniskie sakari" (point 55).
- **Conditions.** The listed radio functions include receiving and sending maritime safety information (point 4.6), links to shore stations or networks (point 4.7) and two-way ship-to-ship links (point 4.8). Equipment must be marked with the call sign and ship station identity (point 6.5) and meet the ITU Radio Regulations (point 2.3). A ship with AIS keeps it running continuously, unless the master considers switching it off necessary for safety or security (point 79). Distress equipment gives continuous automatic position information (point 7).
- **Calls to all stations, broadcasts, data, relays:** not found. Point 48 covers only receiving safety broadcasts.
- **Distress.** A ship must be able to send a distress alert to shore by at least two independent means (point 4.1). No rule ranking urgency or safety traffic was found. An EPIRB set off by mistake must be stopped and the nearest MRCC told (point 67).
- **Tests.** EPIRBs are self-tested monthly and logged (point 65), using the self-test so that no distress signal is sent (point 69.10), and tested yearly by a certified company (point 68); AIS is inspected yearly (point 80).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Not found.** | Not covered. | **Not found.** |
| 2 | Automatic answers | **Not found.** | Not covered. | Not found. |
| 3 | Grid status to all | **Not found**; safety information may be sent (point 4.6), but only as an equipment function. | Not covered. | **Not found.** |
| 4a | Emergency to all | **Unclear**; distress alerts go to shore and ship-to-ship (points 4.1 and 4.3). | Not covered. | **Unclear**; distress gear sends position automatically (point 7). |
| 4b | Relays | **Not found.** | Not covered. | Not found. |
| 5 | Tests | **Allowed** for EPIRB self-tests (points 65 and 69.10). | Not covered. | Not found. |

### 12.14 Lithuania

Searched: RRT order 1V-893 on the list of frequencies usable without a separate licence, on e-tar.lt; the site refused the request (robots rule). The RRT [frequency-use page](https://rrt.lt/veiklos-sritys/elektroniniai-rysiai/radijo-spektras/radijo-dazniu-naudojimas) says only that the national frequency allocation table sets "kokios paskirties ir kurios radijo dažnių juostos gali būti naudojamos be atskiro RRT leidimo"; it has no maritime rules in the part read.

- **Points 1 to 3: not found.**

## 13. North Atlantic

Points 1 to 3 per country, as for the Pacific. This section takes the North Atlantic islands left out of section 12: Iceland, the Faroe Islands and Greenland. Every country here has been searched once; "Not found" lists what was searched.

### 13.1 Status by country

| Country | Status | Sources searched |
|---|---|---|
| Iceland | Partly answered (13.2); amendments not read. | Regulation 53/2000 on radio equipment and radio communication of Icelandic ships (20 January 2000), reglugerd.is, read in full as shown; amendments 956/2008, 124/2009 and 529/2024 listed but not read, and the page does not say whether they are merged into the text. |
| Faroe Islands | Partly answered (13.3); current status not confirmed. | Kunngerð nr. 7 of 23 January 2015 from Fjarskiftiseftirlitið on use of radio frequencies without an individual licence, as amended by nr. 109 of 26 October 2016, logir.fo, sections 1 to 22 and annex 1 (maritime) read; annexes 4 to 6 came back only as a summary and are not used; the amending order was not read and the page's status marker could not be read. |
| Greenland | Mostly not found (13.4). | Telestyrelsen (Telecommunications authority of Greenland) page on maritime radio stations read in full; it cites no law; the authority's laws page was not read. |

### 13.2 Iceland

Read: [Regulation 53/2000](https://www.reglugerd.is/reglugerdir/eftir-raduneytum/samgonguraduneyti/nr/741) "Reglugerð um fjarskiptabúnað og fjarskipti íslenskra skipa" (Ministry of Transport, 20 January 2000), as shown on reglugerd.is. It applies to all ships on the Icelandic register (arts. 1 and 2). Three later amending regulations (956/2008, 124/2009, 529/2024) were not read, so any change they made is not covered.

- **Licence.** The Post and Telecom Administration (now Fjarskiptastofa) "gefur út leyfisbréf fyrir notkun fjarskiptatækja" and supervises their use (art. 1(b)). No exemption for leisure craft was found. Operators must hold a certificate under the ITU Radio Regulations (art. 15).
- **Conditions.** General radio traffic is defined as "Fjarskipti sem tengjast hvers kyns rekstri, önnur en neyðar-, háska- og öryggissendingar" (art. 2). The required functions include general traffic with coast stations and other land systems (art. 4(h)) and with other ships (art. 4(i)), and sending and receiving maritime safety information (art. 4(g)). Equipment must be clearly marked with the call sign, register number and other codes (art. 5(e)). A group call is defined only as a call to a predefined group of ships (art. 2). The DSC watch on channel 70 and 2187.5 kHz may be kept with a scanning receiver (art. 11(d)).
- **Calls to all stations, broadcasts by a ship, AIS, relays:** not found. Article 11 covers only a continuous watch for safety broadcasts.
- **Distress.** Nothing in the regulation prevents a ship, lifeboat or person in distress from using any means to attract attention (art. 1). Ships must be able to send distress calls to shore by at least two separate and independent means (art. 4(a)) and send and receive distress calls from ships (art. 4(c)). No priority rule was found. All distress and safety traffic is logged (art. 16(a)).
- **Tests.** Not found; the equipment is inspected yearly (art. 1(c)).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Not found**; only calls to a predefined group are defined (art. 2). | Not covered. | **Not found.** |
| 2 | Automatic answers | **Not found.** | Not covered. | Not found. |
| 3 | Grid status to all | **Not found**; safety information may be sent (art. 4(g)), but only as an equipment function. | Not covered. | **Not found.** |
| 4a | Emergency to all | **Distress: allowed** by any means (art. 1). **Urgency or safety (not distress) sent as data: unclear**; art. 1 covers distress only. | Not covered. | **Unclear**; automatic beacons are defined (art. 2), not other automatic senders. |
| 4b | Relays | **Not found.** | Not covered. | Not found. |
| 5 | Tests | **Not found.** | Not covered. | Not found. |

### 13.3 Faroe Islands

Read: [Kunngerð nr. 7 of 23 January 2015](https://logir.fo/Kunngerd/7-fra-23-01-2015-fra-Fjarskiftiseftirlitinum-um-nytslu-av-radiofrekvensum-uttan-einstaklingaloyvi-umframt-ahugavarparaprogv-og) from Fjarskiftiseftirlitið on use of radio frequencies without an individual licence, as amended by kunngerð nr. 109 of 26 October 2016, sections 1 to 22 and annex 1 (maritime). The amending order was not read, and whether the order is still in force could not be confirmed from the page. It follows the same pattern as the Danish order in 12.8.

- **Licence.** The maritime frequencies in annex 1 "kunnu nýtast umborð á skipum uttan einstaklingaloyvi" (s. 2(1)), but not by land stations, including navigation marks (s. 2(2)). Use requires a valid call sign and identification number from Fjarskiftiseftirlitið (annex 1, item 2), and most maritime frequencies may be used only by a certificate holder or under one's supervision (annex 1, item 2).
- **Conditions.** Lowest power needed for safe communication (item 3.2). "Tað mugu ikki sendast følsk ella villleiðandi boð ella óneyðug boð" (item 3.3). The same item bars "Útvarpingar ella sendingar uttan samleika", which reads as barring broadcasts as well as unidentified transmissions; it may also be read as barring only unidentified ones. Ships may not stay in or off Faroese waters in order to run radio transmission services (item 3.1). In a Faroese harbour, ship radio may be used only for distress traffic, except VHF, shore-station equipment and internal ship communication (item 3.4).
- **Calls to all stations, automatic operation, data, relays, tests:** not found.
- **Distress.** 406 MHz distress equipment must not be used on land (annex 1, item 1.6.3); distress traffic is allowed even in harbour (item 3.4).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear**; must be identified and not unnecessary (item 3.3). | **Not covered**; land stations are outside the exemption (s. 2(2)). | **Unclear.** |
| 2 | Automatic answers | **Not found.** | Not covered. | Not found. |
| 3 | Grid status to all | **Unclear**; may count as a broadcast (item 3.3). | Not covered. | **Unclear.** |
| 4a | Emergency to all | **Unclear.** Item 3.4 keeps distress traffic as the only ship radio use allowed in a Faroese harbour, an exception to a harbour ban rather than a grant of one-to-many data, and item 3.3 may bar broadcasts outright. | Not covered. | **Unclear.** |
| 4b | Relays | **Not found.** | Not covered. | Not found. |
| 5 | Tests | **Not found.** | Not covered. | Not found. |

### 13.4 Greenland

Read: the Telecommunications authority of Greenland's [page on maritime radio stations](https://www.aqutsisut.gl/en/radio/maritime-radio-stations) (undated). The authority "issues, upon application, a callsign and identification number" for maritime radio on registered ships, land stations and seamarks, and only that call sign or identification number may be used. A land station must also use its geographical name followed by "radio". The page cites no law, and the authority's laws page was not read.

- **Points 1 to 3: not found.**

## 14. North Sea

Points 1 to 3 per country, as for the Pacific. This section takes the North Sea countries left out of section 12: Belgium, the Netherlands and Norway. Every country here has been searched once; "Not found" lists what was searched.

### 14.1 Status by country

| Country | Status | Sources searched |
|---|---|---|
| Belgium | Not found (14.2). | BIPT page on maritime radio for private use: the fetch failed with a server error. |
| Netherlands | Mostly not found (14.3). | Regeling gebruik van frequentieruimte zonder vergunning en zonder meldingsplicht 2015 (BWBR0036378, version in force from 1 July 2025), wetten.overheid.nl, read in full; Regeling gebruik van frequentieruimte met meldingsplicht 2015 (BWBR0036375): the site returned a bot check instead of the text. |
| Norway | Mostly not found (14.4). | Fribruksforskriften (FOR-2012-01-19-77) on Lovdata: the site refused the request (robots rule). Norwegian Maritime Authority pages on VHF for leisure boats and on radio licences for vessels read in full; the regulation on licences they cite was not read. |

### 14.2 Belgium

Searched: the BIPT (Belgian Institute for Postal Services and Telecommunications) page on maritime radio for private use; the fetch failed with a server error. No regulation was read.

- **Points 1 to 3: not found.**

### 14.3 Netherlands

Read: the [Regeling gebruik van frequentieruimte zonder vergunning en zonder meldingsplicht 2015](https://wetten.overheid.nl/BWBR0036378/2025-07-01/0) (BWBR0036378, version in force from 1 July 2025), in full. On the maritime side it exempts only maritime radar, SART and radar target enhancers from the licence duty, "met inachtneming van de daarbij behorende gebruiksvoorschriften" (art. 2(2)(n) and annex 10), and mobile network base stations on board ships (art. 2(2)(k)), which must be switched off within 2 nautical miles of the coast (annex 7, part C). Its satellite-terminal exemption leaves out "maritiem mobiele communicatie en het nood-, spoed en veiligheidsverkeer" (art. 2(2)(b)). Ship VHF, DSC and AIS are not in it; the companion regulation with a notification duty (BWBR0036375), which it refers to, could not be read.

- **Points 1 to 3: not found.** The only general condition is that no harmful interference is caused (art. 3(c)).

### 14.4 Norway

Read: two Norwegian Maritime Authority (Sjøfartsdirektoratet) pages, [VHF for leisure boats](https://www.sdir.no/fritidsbat/maritim-radio-for-fritidsbatbrukere/dette-trenger-du-vhf-pa-1-2-3/) and [radio licences for vessels](https://www.sdir.no/naringsfartoy/radiolisens-for-yrkesfartoy/) (undated). The regulation itself (fribruksforskriften on Lovdata) was refused, and the licence regulation the pages cite was not read.

- **Licence.** The vessel page says a licence for maritime radio on board is required under the Electronic Communications Act and the licence regulation, and "Kravet gjelder for både fritidsfartøy og yrkesfartøy". Since 1 January 2026 the Maritime Authority issues maritime radio licences; Nkom still issues licences for use on land. The licence gives the vessel a call sign and a nine-digit MMSI, and the licence document must be kept on board. The leisure page lists the SRC certificate as the first step.
- **Points 2 and 3: not found.** The leisure page notes only that on VHF everyone nearby hears what you say, and that the MMSI must be stored in a DSC radio for the distress button to work.

## 15. Mediterranean

Points 1 to 3 per country, as for the Pacific. This section takes every Mediterranean coast not covered earlier; France and Spain are in section 12, and Gibraltar falls under the United Kingdom (12.2). Morocco is covered here for both its coasts. "Not found" lists what was searched.

### 15.1 Status by country

| Country | Status | Sources searched |
|---|---|---|
| Italy | Mostly not found (15.2). | Ministry of Enterprises (MIMIT) page on the maritime radio service (last changed 14 December 2026) read; the Electronic Communications Code (D.Lgs. 259/2003) on the Parliament site: the fetch failed. |
| Malta | Partly answered (15.3). | General Authorisations (Radiocommunications Apparatus) Regulations, S.L. 399.40 (Legal Notice 7 of 2008, amended to Legal Notice 150 of 2020), MCA consolidated PDF: regulations 1 to 11, the first schedule (VHF maritime apparatus) and the start of the annex read; the rest came back only as a summary and is not used. |
| Croatia | Mostly not found (15.4). | HAKOM rulebook on conditions for assigning and using radio spectrum (NN 45/12 to 139/21, consolidated text), articles 1 to 59(1) read; the frequency allocation table it relies on was not read; HAKOM's page on radio on vessels: the fetch failed. |
| Slovenia | Not found (15.5). | AKOS archive page on stations on vessels and aircraft: the site's robots file could not be read, so the page was not fetched. |
| Bosnia and Herzegovina | Not found (15.17). | Communications Regulatory Agency (RAK) page on radio-frequency licences: the site's robots file could not be read, so the page was not fetched; the RAK frequency allocation plan was found in search but not read. |
| Montenegro | Mostly not found (15.14). | EKIP maritime radiocommunications page (undated) read; EKIP frequency allocation plan for 156 to 162.05 MHz (26 October 2017) read, its channel table only as broken columns; the Law on Electronic Communications was not read. |
| Albania | Mostly not found (15.13). | AKEP Regulation no. 7 of 23 December 2008 on the ship radio station licence, as amended by Decision 2256 of 23 January 2013, read in full; the ITU Radio Regulations it defers to were not read here. |
| Greece | Mostly not found (15.6). | National Registry of Administrative Public Services entry on the ship telecommunications station licence (last updated 1 December 2026) read in full; the decrees it cites were not read. |
| Turkey | Not found (15.8). | A regulation on mevzuat.gov.tr (no. 15390) found by a search for ship radio licences: the site's robots file could not be read, so it was not fetched; its title was not confirmed. |
| Cyprus | Not found (15.7). | Shipping Deputy Ministry page on LRIT and radio communications: the site refused the request. |
| Syria | Not found (15.19). | Web search for the Syrian regulator's ship radio licence rules found only a type-approval regulation on sytpra.gov.sy, not read; no maritime licence text found. |
| Lebanon | Mostly not found (15.16). | TRA Spectrum Management and Licensing Regulations (27 April 2009), about the first 60% read; the rest, including Schedule A on the maritime radio licence, came back only as a summary and is not used; TRA ship radio licence application form read in full. |
| Israel | Mostly not found (15.9). | Ministry of Communications service page on the wireless station licence in the maritime field (last updated 16 August 2023) read in full; the Wireless Telegraphy Ordinance and the 1987 regulations it cites were not read. |
| Palestine (Gaza) | Not found (15.20). | Ministry of Telecommunications National Frequency Table of Allocations and Applications (version 2.0, December 2022), preface and definitions read; the table and national footnotes came back only as a summary and are not used. |
| Egypt | Not found (15.15). | NTRA radio spectrum guidelines for maritime radio systems (May 2023): the link returned only an empty web page, not the PDF; the Maritime Transport Sector page on wireless device licensing was found but not fetched. |
| Libya | Not found (15.21). | Web search for Libyan ship radio licensing rules returned no Libyan regulator source. |
| Tunisia | Not found (15.10). | Agence Nationale des Fréquences notice on technical prescriptions for maritime mobile networks read; the prescriptions themselves are page images and were not read. |
| Algeria | Not found (15.18). | Agence Nationale des Fréquences page on ship station licences: the site's robots file could not be read, so the page was not fetched; Journal officiel issues on the ARPCE site were found in search but not read. |
| Morocco (both coasts) | Not found (15.11). | ANRT page on authorisation of stations on board ships and aircraft: the site's robots file could not be read, so the page was not fetched. |
| Monaco | Mostly not found (15.12). | Government procedure page on the ship radio station licence (last updated 4 March 2025) read; Sovereign Ordinance 887 of 1954 on ship radio stations: only its title page was readable, and the Journal de Monaco PDF refused the request; the 1972 Act and 1974 ordinance cited were not read. |

### 15.2 Italy

Read: the MIMIT [maritime radio service page](https://www.mimit.gov.it/it/comunicazioni/radio/autorizzazioni-e-licenze/servizio-radioelettrico-marittimo) (last changed 14 December 2026). It cites articles 164 and 165 of the Electronic Communications Code for the maritime mobile service; the Code itself could not be read.

- **Licence.** Pleasure craft need a "Licenza di esercizio radioelettrico" for the installed radio and an operator certificate; for sets up to 50 W on craft under 150 GT a certificate without exam is available, provided DSC functions are not "attivate". On ships of any type, use of radio equipment requires an operator certificate (GOC, ROC, LRC or SRC). MMSIs follow article 19 of the ITU Radio Regulations; for pleasure craft their assignment "è delegata agli Ispettorati Territoriali".
- **Points 2 and 3: not found.** The page describes only what an EPIRB does and how to report a false alert.

### 15.3 Malta

Read: the [General Authorisations (Radiocommunications Apparatus) Regulations](https://www.mca.org.mt/sites/default/files/pageattachments/sl%20399.40%20as%20on%2030%20July%202021%20consolidated.pdf) (S.L. 399.40; Legal Notice 7 of 2008, as amended up to Legal Notice 150 of 2020), regulations 1 to 11 and the first schedule. The first schedule is a general authorisation (no individual licence) for "any person installing or using VHF Maritime Apparatus" on a ship registered under the Merchant Shipping Act or the Fisheries Conservation and Management Act, except apparatus installed permanently on SOLAS ships. The rest of the schedules came back only as a summary and are not used.

- **Licence and conditions.** The user must hold "as a minimum, an SRC" or a qualification recognised by Transport Malta, except for search and rescue and navigation-safety communications (first schedule, para. 4). The ship must have a call sign from the competent authority (para. 6(1)) and, if it has DSC, an MMSI (para. 7(1)); handheld DSC sets need built-in satellite positioning and their own identification number (para. 8). Apparatus "shall only be installed and, or used from on board a ship" (para. 3). Use must follow the ITU Radio Regulations (para. 9(1)), on VHF maritime channels only in territorial waters (para. 9(2)), at no more than 25 W (para. 9(6)). The call sign is used at the start of each transmission (para. 6(4)). Transmitting false or deceptive distress, urgency, safety or identification signals is an offence with a fine of up to €25,000 (reg. 6). Channel 70 is "to be used exclusively for digital selective calling for distress, safety and calling" (annex, note j).
- **Calls to all stations, broadcasts, automatic operation, data, relays, tests:** not found in the part read. "Safety" is defined as "the transmission of an important navigational or meteorological warning" (para. 2).
- **Distress.** "priority is at all times given to distress and safety related communications" (para. 10(1)); channel 16 use is kept to a minimum and under one minute (para. 10(2)); users listen first (para. 10(3)) and "shall accept, with absolute priority and in all instances, distress calls and messages" (para. 10(4)).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear**; must follow the Radio Regulations and identify by call sign (paras. 9(1) and 6(4)). | **Not covered**; the apparatus may be used only on board a ship (para. 3). | **Not found.** |
| 2 | Automatic answers | **Not found.** | Not covered. | Not found. |
| 3 | Grid status to all | **Unclear**; only navigational or meteorological warnings count as "safety" (para. 2). | Not covered. | **Not found.** |
| 4a | Emergency to all | **Unclear.** The first schedule governs VHF maritime apparatus: distress and safety traffic has priority there (para. 10(1)) and no certificate is needed for search and rescue communications (para. 4(1)), but no source read covers one-to-many HF data. | Not covered. | **Not found.** |
| 4b | Relays | **Not found.** | Not covered. | Not found. |
| 5 | Tests | **Not found.** | Not covered. | Not found. |

### 15.4 Croatia

Read: HAKOM's [rulebook on conditions for assigning and using radio spectrum](https://www.hakom.hr/UserDocsImages/2021/izvjesca_i_planovi/pro%C4%8Di%C5%A1%C4%87eni%20tekst-Pravilnik%20o%20uvjetima%20dodjele%20i%20uporabe%20rf%20spektra-20211208_clean.pdf?vel=1256218) (NN 45/12, 50/12, 97/14, 116/17, 129/19, 139/21, consolidated text), articles 1 to 59(1). Whether a ship station needs an individual licence or falls under a general licence depends on the frequency allocation table (art. 2), which was not read.

- **Licence.** A licence for spectrum use on a vessel is one of the licence types (art. 11(2)); one licence covers all stations on the same vessel (art. 15(4)) and names its selective call numbers "(SSFC i MMSI/DSC)" and call sign (art. 15(3)). A ship call sign starts with "9A" (art. 49(3)), and the vessel's name is its second identifier (art. 50(3)).
- **Conditions.** A station "se prigodom odašiljanja mora identificirati pomoću pozivne oznake ili drugog znaka identifikacije" (art. 48(1)); a station that automatically sends a distress signal needs no call sign (art. 48(4)). Calls to all stations, broadcasts and data: not found.
- **Distress.** Distress traffic "imaju prednost u prijenosu putem svih radijskih postaja" (art. 53(1)), may use frequencies other than those assigned (art. 53(2)), and a licence holder who receives a distress call must stop work, answer and put the station at its disposal (art. 53(3)). Relays and tests: not found.

### 15.5 Slovenia

Searched: the AKOS (Agency for Communication Networks and Services) archive page on stations on vessels and aircraft; the page was not fetched because the site's robots file could not be read.

- **Points 1 to 3: not found.**

### 15.6 Greece

Read: the National Registry of Administrative Public Services entry for the [ship telecommunications station installation and operation licence](https://en.mitos.gov.gr/index.php/%CE%94%CE%94:Ship_telecommunications_station_installation_and_operation_licence) (last updated 1 December 2026). The licence is issued by the Ship Inspection Directorate of the Ministry of Maritime Affairs and Insular Policy to shipping enterprises, under Presidential Decree 362/1984 ("Implementation of a telecommunications regulation for Greek merchant ships"), Ministerial Decision 1218.83/1995 and Circular 2333.3/35292/2021. Pleasure craft are not mentioned. The decrees themselves were not read.

- **Points 1 to 3: not found.** The entry lists only the documents and fees, including an EPIRB programming certificate when a beacon is first installed or replaced.

### 15.7 Cyprus

Searched: the Shipping Deputy Ministry page on LRIT and radio communications; the site refused the request.

- **Points 1 to 3: not found.**

### 15.8 Turkey

Searched: a regulation on mevzuat.gov.tr (no. 15390) that a search for ship radio licences returned; the site's robots file could not be read, so it was not fetched, and its title was not confirmed. No other source was read.

- **Points 1 to 3: not found.**

### 15.9 Israel

Read: the Ministry of Communications service page on the [wireless station licence in the maritime field](https://www.gov.il/he/service/license-operate-wireless-station-in-maritime-field) (last updated 16 August 2023). Wireless devices for use on a vessel "נדרשים ברישיון אלחוט שמתאים לתחום הימי" (need a wireless licence suited to the maritime field), issued under section 4C of the Wireless Telegraphy Ordinance [New Version], 1972 by the official in charge of radio frequency management. A vessel applies with its registration from the Shipping and Ports Authority, and the equipment needs a valid type approval. Pleasure craft are not named separately. The Ordinance and the Wireless Telegraphy (Licences, Certificates and Fees) Regulations, 1987 were not read.

- **Points 2 and 3: not found.** The page covers licensing only.

### 15.10 Tunisia

Read: the Agence Nationale des Fréquences notice on [technical prescriptions for maritime mobile networks](https://www.anf.tn/index.php/fr/actualites/prescriptions-techniques-des-reseaux-mobiles-maritimes), which says they follow the telecommunications code, the national frequency plan order and the ITU Radio Regulations. The prescriptions are published only as page images, which were not read.

- **Points 1 to 3: not found.**

### 15.11 Morocco

Searched: the ANRT page on authorisation of stations on board ships and aircraft; the site's robots file could not be read, so the page was not fetched. Morocco is covered here for both its Mediterranean and Atlantic coasts.

- **Points 1 to 3: not found.**

### 15.12 Monaco

Read: the government procedure page on [how to apply for a licence to operate a radio station on a ship under the Monegasque flag](https://monentreprise.gouv.mc/en/themes/transports/maritime-transport/registration/how-to-apply-for-a-licence-to-operate-a-radio-station-on-a-ship-registered-under-the-monegasque-flag) (last updated 4 March 2025). "A licence is required for the establishment and use of ship radio stations using the maritime mobile service. It must be renewed every year." It is issued for one year, on a revocable basis, by the Director of Digital Platforms and Resources on behalf of the Minister of State, under Act no. 928 of 8 December 1972 on private radio stations and Sovereign Ordinance no. 5.356 of 2 May 1974 as amended. Those texts, and Sovereign Ordinance no. 887 of 1954 on ship radio stations (of which only the title page could be read), were not read.

- **Points 2 and 3: not found.**

### 15.13 Albania

Read: AKEP's [regulation on the ship radio station licence](https://akep.al/wp-content/uploads/2021/07/STACIONET_RADIO_TE_ANIJES-280113.pdf) (Regulation no. 7 of 23 December 2008, approved by Steering Council Decision 522 and amended by Decision 2256 of 23 January 2013). Whether it is still in force in 2026 was not checked.

- **Licence.** Vessels registered in Albania with radio equipment on board "duhet të pajisen me licencë për përdorimin e stacionit radio të anijes" (art. 4(1)); leisure craft are not named, but the article covers every registered vessel. Using a ship station without an AKEP licence is prohibited (art. 21(1)). AKEP issues the licence within 7 days of a complete online application (art. 6(1)), valid for 5 years (art. 20(1)). On international frequencies the person responsible must hold, or be supervised by someone holding, a maritime radio operator certificate (art. 17(2)).
- **Points 2 and 3: not found.** "Rregullat e komunikimit janë të përcaktuara në Radio-Rregulloren përkatëse të ITU" (art. 15(2)); frequencies are those the ITU specifies (art. 14(2)) and stations must not cause interference (art. 14(3)). The owner or master must keep information received in the radio service confidential (art. 17(3)). Calls to all stations, broadcasts, data, distress, relays and tests are not addressed.

### 15.14 Montenegro

Read: EKIP's [maritime radiocommunications page](https://ekip.me/page/radio-frequencies/radio-frequency-spectrum/request-for-the-use-of-rf/maritime-radio-communications) (undated) and its [frequency allocation plan for 156 to 162.05 MHz](https://ekip.me/media/documents/general/1604060744_1601374264_Plan%20raspodjele%20radio-frekvencija%20iz%20opsega%20156-162,05%20MHz%20za%20pomorske%20komunikacije.pdf) (adopted 26 October 2017, no. 0505-7954/1). The plan's channel table came out as broken columns, so which note applies to which channel is uncertain; amendments since 2017 were not checked.

- **Licence.** "Odobrenje za korišćenje radio-frekvencija na plovilu izdaje se direktno na zahtjev", valid for up to ten years. A ship applies with a ship-name decision from the ministry, a boat ("čamac") with proof of its marking from the harbour master's office; the Agency assigns the call sign and MMSI by decision.
- **Channel rules (plan, Table 1 notes).** Channel 70 "je isključivo namijenjen za DSC u slučaju opasnosti, bezbjednosti i pozivanja" (note j); channel 16 is for distress, safety and calling. Channels 75 and 76 are limited to navigation traffic at 1 W (note n), and 15 and 17 to on-board communications at 1 W (note g). High-speed data, fax and direct-printing telegraphy on channels other than 06, 13, 15, 16, 17, 70, 75 and 76 need "prethodno postignuti dogovor" between the Agency and the administrations concerned (notes b and c); public correspondence likewise needs such an agreement (note a).
- **Calls to all stations, broadcasts, automatic operation, relays, tests: not found.** No general ban on broadcasting by ship stations was found in either text.

### 15.15 Egypt

Searched: the NTRA (National Telecom Regulatory Authority) radio spectrum guidelines for maritime radio systems (May 2023, issue 1.1): the link returned only an empty web page with the authority's title, not the document. The Maritime Transport Sector page on wireless device licensing was found in search but not fetched.

- **Points 1 to 3: not found.**

### 15.16 Lebanon

Read: the TRA (Telecommunications Regulatory Authority) [Spectrum Management and Licensing Regulations](https://www.tra.gov.lb/Library/Files/Uploaded%20files/SM%20and%20Licensing%20Regulation_English_30042009.pdf) (adopted 27 April 2009 under Law No. 431 of 2002; the decision number is blank in the copy), about the first 60%; the rest, including Schedule A on the maritime radio licence, came back only as a summary and is not used. Also read in full: the [application form for a ship's radio licence](https://www.tra.gov.lb/Library/Files/Uploaded%20files/Maritime_FORM_english_arabic.pdf).

- **Licence.** No person may use radio frequencies or operate radio apparatus in Lebanon, "or on board of any ship" registered in Lebanon, without a frequency licence from the Authority (art. 14(1)); the Authority may exempt certain bands (art. 14(3)), and no maritime exemption was found in the part read. The form asks for the ship's main use, "e.g. pleasure, fishing, merchant etc.", and says "All Maritime Mobile Radio Stations must be in the charge of a suitably certificated radio operator."
- **Conditions.** Use on ships registered in Lebanon or in its territorial sea must be "for the purpose and in compliance with the conditions specified by the Authority" (art. 10(8)); the Authority may attach conditions on equipment, periods and area of use (art. 18(1)).
- **Points 2 and 3: not found** in the part read. Calls to all stations, broadcasts, automatic operation, data, distress, relays and tests are not addressed there.

### 15.17 Bosnia and Herzegovina

Searched: the Communications Regulatory Agency (RAK) page on radio-frequency licences; the page was not fetched because the site's robots file could not be read. The RAK frequency allocation plan was found in search but not read.

- **Points 1 to 3: not found.**

### 15.18 Algeria

Searched: the Agence Nationale des Fréquences page on ship station licences ("licences des stations navires"); the page was not fetched because the site's robots file could not be read. Journal officiel issues published on the ARPCE site were found in search but not read.

- **Points 1 to 3: not found.**

### 15.19 Syria

Searched: the web for the Syrian regulator's rules on ship radio station licences. The only regulator document found was a type-approval regulation on sytpra.gov.sy, which was not read; no maritime licence text was found.

- **Points 1 to 3: not found.**

### 15.20 Palestine (Gaza)

Read: the Ministry of Telecommunications and Information Technology [National Frequency Table of Allocations and Applications](https://www.mtde.gov.ps/uploads/files/20241211112216_NFTAA_FINAL.pdf) (version 2.0, December 2022), the preface and definitions. "Radio spectrum use in Palestine must be authorised by the Ministry" (section 1), and conditions of use are set out in its licences or regulations (section 4). A ship station is defined (section 6.4), but no ship licensing rule appears in the part read. The table itself and the national footnotes came back only as a summary and are not used.

- **Points 1 to 3: not found.**

### 15.21 Libya

Searched: the web for Libyan rules on ship radio station licences; no Libyan regulator source was returned.

- **Points 1 to 3: not found.**

## 16. Indian Ocean (in progress)

Points 1 to 3 per country, as for the Pacific. This section takes the Indian Ocean coasts, with the Red Sea and the Gulf, not covered earlier. Australia, Indonesia, Thailand, Malaysia and Singapore are in section 11, France and the United Kingdom in section 12, Egypt in 15.15 and Israel in 15.9; their Indian Ocean or Red Sea coasts are not repeated here. "Not found" lists what was searched; **Not yet searched** means no search has been made yet.

### 16.1 Status by country

| Country | Status | Sources searched |
|---|---|---|
| South Africa | Mostly not found (16.2). | ICASA ship station application page and its application form read; SAMSA Marine Notice 58 of 2020 on the ICASA ship station licence application: the fetch failed; ICASA's Radio Frequency Spectrum Regulations were not read. |
| Mozambique | Mostly not found (16.15). | [Decreto n.º 36/2026](https://www.incm.gov.mz/wp-content/uploads/2026/08/Decreto-no-362026-Regulamento-de-Licenciamento-de-Telecomunicacoes-e-de-Recursos-Escassos.pdf) (licensing regulation, 16 July 2026) read up to art. 23(m); the INCM [radio FAQ](https://consumidor.incm.gov.mz/faq-radiocomunicacoes/) read in full; a September 2025 [proposal](https://www.incm.gov.mz/wp-content/uploads/2026/05/Proposta-de-revisao-do-Regulamento-de-Radiocomunicacoes.pdf) to amend the radio regulation read in full (a draft, not law); Decreto n.º 75/2018 (the radio regulation in force) could not be read (scanned PDFs with no text); the national frequency plan not read. |
| Tanzania | Partly answered (16.16). | [Electronic and Postal Communications (Radio Communication and Frequency Spectrum) Regulations, 2018](https://www.mawasiliano.go.tz/uploads/documents/sw-1687498780-The%20Electronic%20and%20Postal%20Communications%20(Radio%20Frequency%20Spectrum)%20Regulations,%202018.pdf) (Government Notice No. 24, published 2 February 2018), read in full; later amendments not checked; the TCRA [maritime band plan](https://www.tcra.go.tz/tcra-tovuti/2023/mamlaka-website/sector-resources/spectrum-management/attachments/RADIO_FREQUENCY_BAND_PLAN_FOR_MARITIMECOMMUNICATION_SERVICES_1717622462_ca818e168a.pdf): the fetch failed (client error). |
| Kenya | Not found (16.4). | Merchant Shipping (Radiocommunications) Regulations (L.N. 117 of 2012) on Kenya Law: the page returned no text; Communications Authority licensing procedure and ship radio licence form found in search but not read. |
| Somalia | Mostly not found (16.17). | NCA [licences page](https://nca.gov.so/services/licenses) (no date shown) read in full; the Ministry's English translation of the [National Communication Law](https://moct.gov.so/en/wp-content/uploads/2023/06/National-Communications-law.pdf) read up to article 46 (articles 47 to 70 came back only as a summary and are not used); the NCA spectrum-licensed page: the fetch failed (client error). |
| Djibouti | Not found (16.14). | [Arrêté n° 374](https://www.journalofficiel.dj/texte-juridique/arrete-n-374-reglementant-les-arraisonnements-des-navires-par-radio/) (Journal Officiel, published 24 March 1953) read in full: health clearance by radio only; the ARMD website: the fetch failed (client error); no licensing rule or law was read. |
| Eritrea | Mostly not found (16.18). | [Communications Proclamation No. 102/1998](https://www.itu.int/ITU-D/treg/Legislation/Eritrea/proclam.html) (done at Asmara, 2 March 1998), ITU's transcription, read in full; the Gazette original, any amendments and any regulations under it were not found; another copy (ictpolicyafrica.org): the fetch failed (client error). |
| Sudan | Mostly not found (16.19). | TPRA [licensing page](https://tpra.gov.sd/en/services/telecom-licensing/) read as text for about its first half (including the ship radio licence section; the rest came back only as a summary and is not used); TPRA [About page](https://tpra.gov.sd/en/about-the-authority/) (last updated 21 May 2025) read in full; the Telecommunications and Post Law for 2018 and the 2019 licensing regulation not read; ITU's legislation page for Sudan: the fetch failed (client error). |
| Saudi Arabia | Not found (16.20); a CST text of unknown date and status is described. | "[Maritime radiocommunications regulations](https://istitlaa.ncc.gov.sa/en/transportation/citc/mrr/Documents/Maritime%20radiocommunications%20regulations.pdf)" on istitlaa.ncc.gov.sa, read as text up to the VHF channel table (the rest came back only as a summary and is not used; no cover page, date or status shown); CST's maritime services page and its 2023 press release on the final regulations: the fetch failed (robots.txt unreachable); the final text not read. |
| Yemen | Mostly not found (16.21). | Republican Decree Law No. 38 of 1991 in the [Arabic copy](https://www.almarsd.net/archives/323) on the Yemeni Observatory for Information website, read as text through part of article 22 (the rest came back only as a summary and is not used); the [English translation](https://www.wto.org/english/thewto_e/acc_e/yem_e/WTACCYEM4A1_LEG_16.pdf) on the WTO website (extraction incomplete; no cover, translator or date shown); Law No. 33 of 1996 (amendments) not read; the National Information Center copies of both laws: the fetch failed (robots.txt unreachable; client error). |
| Oman | Not found (16.6). | TRA radio licensing page read (lists ship, coast and port stations as licensed services); its laws and annexes page and another services page returned no readable content. |
| United Arab Emirates | Partly answered (16.5). | TRA Regulations for Maritime Radio Systems, version 3.0 (19 September 2019), read in full; the other TRA instruments it refers to were not read. |
| Qatar | Not yet searched. | |
| Bahrain | Not yet searched. | |
| Kuwait | Not yet searched. | |
| Iraq | Not yet searched. | |
| Iran | Not yet searched. | |
| Pakistan | Not yet searched. | |
| India | Not found (16.3). | Department of Telecommunications e-services page on the Maritime Mobile Station Licence: the fetch failed (client error). |
| Sri Lanka | Mostly not found (16.7). | TRCSL Maritime Services page (last updated 24 December 2026) read; its linked application forms and fee documents were not read; no law cited. |
| Maldives | Not found (16.9). | Communications Authority of Maldives [Technical Standard for VHF Marine Radio](https://www.cam.gov.mv/docs/tech_standards/MarineVHF.pdf) (CAM TS 101/2012, Issue 1, November 2012), read in full: an equipment standard only; the Communications Authority Act and any licensing rules were not read. |
| Bangladesh | Not found (16.11). | BTRC [guidelines list](https://lims.btrc.gov.bd/guidelines) read in full (18 guidelines, none for ship stations or maritime radio); no guideline PDF, licence form or law was read. |
| Myanmar | Not yet searched. | |
| Madagascar | Mostly not found (16.12). | ARTEC [Délivrance de licence](https://www.artec.mg/delivrance-de-licence/), [Octroi d'autorisation](https://www.artec.mg/octroi-dautorisation/) and [Attribution de fréquences](https://www.artec.mg/attribution-de-frequences/) pages read in full; the [Plan National de Fréquence](https://www.artec.mg/wp-content/uploads/2024/11/PNF.pdf) (no date shown) read only up to about 1.6 MHz; decree 99-228 and decree 2014-1650 not read. |
| Mauritius | Mostly not found (16.8). | ICTA [Ship Station Guidelines](https://www.icta.mu/documents/2021/12/ship_guide.pdf) (no date shown) and the [Radiocom Licensed Ship Station](https://www.icta.mu/radiocom-licensed-ship-station/) page, read in full; the ICT Act 2001 not read. |
| Seychelles | Mostly not found (16.10). | [Communications (Licensing) Regulations, 2026](https://scra.sc/wp-content/uploads/2026/03/S.I.-No-1-2026-Communications-Licensing-Regulations-2026.pdf) (S.I. 1 of 2026, signed 30 December 2025) and the SCRA [licensing page](https://scra.sc/licensing/), read in full; the Communications Act, 2023 and the licence conditions themselves were not read. |
| Comoros | Not found (16.13). | ANRTIC [forms page](https://anrtic.km/regulation/formulaires) read in full (8 frequency and type approval forms, none for ship stations or maritime radio); the form PDFs and the laws and decrees pages were not read. |
| Jordan (Aqaba) | Not yet searched. | |

### 16.2 South Africa

Read: ICASA's [ship station application page](https://www.icasa.org.za/ship-station-application) (undated) and the [application form](https://www.icasa.org.za/uploads/files/Ship-Station-Application.pdf) it links to, headed "DETAILS OF SHIP/MARITIME FIXED STATION LICENCE". The applicant accepts that the licence will be subject to "the Electronic Communications Act, 2005 (Act No. 36 of 2005), and the Regulations made thereunder". The form does not say which vessels must hold a licence or name any exemption. SAMSA Marine Notice 58 of 2020 on the application could not be fetched, and the Radio Frequency Spectrum Regulations were not read.

- **Licence.** Issued by ICASA on application under the Electronic Communications Act, 2005; which vessels need one: not found.
- **Points 2 and 3: not found.**

### 16.3 India

Searched: the Department of Telecommunications e-services page on the Maritime Mobile Station Licence; the fetch failed (client error).

- **Points 1 to 3: not found.**

### 16.4 Kenya

Searched: the Merchant Shipping (Radiocommunications) Regulations (L.N. 117 of 2012) on Kenya Law, which returned a page with no text. The Communications Authority's licensing procedure and its ship radio station licence application form were found in search but not read.

- **Points 1 to 3: not found.**

### 16.5 United Arab Emirates

Read: the [TRA Regulations for Maritime Radio Systems](https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/Maritime-Radio-Systems-Regulations-3-0-pdf.ashx), version 3.0 (19 September 2019), in full. It is to be read with other TRA instruments (1.2), which were not read.

- **Licence.** "The usage of any maritime radio system in the UAE shall require a valid Authorization" (4.6); "All authorized vessels shall carry the TRA Authorization" (6.1). Fishing boats and pleasure boats are described as craft that "do not travel outside UAE territorial waters and carry VHF marine radio" (3.2.1, 3.2.2); other vessels are "ships" (3.2.3). No exemption is stated.
- **Conditions.** "No broadcasting station shall be allowed on board vessels (RR 51.5 A)" (3.8). "All transmissions from the Ship Stations shall be identified by the Call Sign" (5.1). The channel plan (4.2) gives channel 16 "(Emergency and distress calling only)", channel 70 for DSC only, channels 15 and 17 at 1 W for on-board use, channels 21 to 23 and 80 to 83 for data and email (ITU-R M.1842), channels 24 to 26 and 84 to 86 for VDES, and 27, 28, 2027 and 2028 "Reserved for Special events and testing". DSC calls may be made to individual stations, groups or "all stations" (definition 2.1.11).
- **Not found:** a distress priority or any-means rule, relays, and unattended or automatic operation (automatic beacons appear only as equipment and identities, 4.1 and 5.12).

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** DSC "all stations" calls are defined (2.1.11) and every transmission carries the call sign (5.1); no rule on data calls to all. | **Unclear.** Coast station channels are listed (4.2); no rule on calls to all. | **Not found.** |
| 2 | Automatic answers | **Not found.** | Not found. | Not found. |
| 3 | Grid status to all | **Not allowed as a broadcast** (3.8); otherwise unclear. | **Unclear.** | **Not found.** |
| 4a | Emergency to all | **Unclear.** Channel 16 is for emergency and distress calling and channel 70 for DSC (4.2); no any-means or priority rule and nothing on data was found. | **Unclear.** | **Not found.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Unclear.** Channels 27, 28, 2027 and 2028 are reserved for special events and testing (4.2); data tests are not addressed. | Unclear. | Not found. |

### 16.6 Oman

Read: the Telecommunications Regulatory Authority radio licensing page, which lists the ship, the coast or port station and radio navigation under maritime licensed services. Its laws and annexes page and another services page returned no readable content, so no regulation was read.

- **Points 1 to 3: not found.**

### 16.7 Sri Lanka

Read: the TRCSL [Maritime Services page](http://www.trc.gov.lk/licensing/pages_e.php?id=69) (last updated 24 December 2026). "All these radio communication equipment on board or at stations must hold a valid licence to operate such equipment"; "vessels, boats, trawlers etc. must have appropriate licence"; a ship to be registered under the Sri Lankan flag "should obtain the call sign & Maritime Mobile Licence". No law is cited, and the linked forms and fee documents were not read.

- **Points 2 and 3: not found.**

### 16.8 Mauritius

Read: ICTA, [Ship Station Guidelines](https://www.icta.mu/documents/2021/12/ship_guide.pdf) (no issue date shown), and the [Radiocom Licensed Ship Station](https://www.icta.mu/radiocom-licensed-ship-station/) page, both in full. The ICT Act 2001, under whose first schedule the licences are issued, was not read.

- **Licence.** "All maritime radio equipment installed or operated on board any vessel registered in Mauritius" "must be authorised by a Ship Station Licence" (Guidelines, s. 1). The ICTA issues a Full licence (RA 10), for 1 year or 3 months, or a VHF Only licence (RA 11) (s. 2), and assigns the call sign and MMSI (page). "It is an offence to use or install maritime radio equipment other than in accordance with the terms" (s. 3.3). No exemption was found. The rule covers vessels registered in Mauritius; foreign vessels in Mauritian waters were not addressed.
- **Use.** The Full licence covers "MF, HF, VHF equipment including Digital Selective Calling (DSC)" (s. 2.1). "Frequencies authorised for use, technical and general requirements for the operation of on-board maritime equipment are set out by the ITU Radio Regulations" (s. 2.1). Neither document sets its own emission classes or bandwidths, or says anything about calls to all stations, broadcasting, automatic operation or data beyond DSC and AIS.
- **Distress.** The equipment is listed as GMDSS equipment (s. 2.1), and distress alerts go to the National Coast Guard (page). Relays and tests were not found.
- **Points 2 and 3: not found** beyond the pointer to the ITU Radio Regulations.

### 16.9 Maldives

Read: Communications Authority of Maldives (CAM), [Technical Standard for VHF Marine Radio with Class D, DSC](https://www.cam.gov.mv/docs/tech_standards/MarineVHF.pdf), CAM TS 101/2012, Issue 1, November 2012, in full. It does not cite a Maldivian Act, and it does not say whether it is still current. No licensing rule or law was read.

- **Licence.** Not found. The standard covers only equipment type approval: "Type approval of the equipment will be granted on the basis of satisfactory document evaluation" (s. 5.1). It does not say whether a ship station needs a licence, or who issues one.
- **Use.** VHF only: "156.025 to 157.425 MHz (TX)", "25 kHz channel spacing", "16K0G3E, 16K0G2B (DSC)" and "25 W (Fixed Mobile)" (s. 2.2), on the "ITU Radio Regulations Appendix 18 International channels" (s. 2.2). These are equipment requirements, not rules on what may be sent. Nothing on HF or MF, calls to all stations, broadcasting, call signs, or data beyond DSC.
- **Distress.** The standard rests on SOLAS and the GMDSS (s. 1.1), but sets no rule for distress, urgency or safety traffic.
- **Points 1 to 3: not found.**

### 16.10 Seychelles

Read: the [Communications (Licensing) Regulations, 2026](https://scra.sc/wp-content/uploads/2026/03/S.I.-No-1-2026-Communications-Licensing-Regulations-2026.pdf), S.I. 1 of 2026, made under the Communications Act, 2023 and signed on 30 December 2025 (each page is headed 12 January 2026; there is no commencement clause), in full; and the Seychelles Communications Regulatory Authority (SCRA) [licensing page](https://scra.sc/licensing/), in full. The Act and the conditions written into each licence were not read.

- **Licence.** A licence is needed for the activities in section 16 of the Act (cited by reg. 3(1), which provides for the application; the Act itself was not read), and "Ship Station" is a radio frequency spectrum licence category (Schedule II, Part C, item 3; Schedule I, Part 3(x)). The fee is set "for all radio communication equipment on ocean going vessel less than 500 gross tonnage", with a higher fee above 500 gross tonnage, for 5 years (Schedule I, 3(x)). "Ocean going" is not defined. The SCRA issues the licence (regs. 2 and 3(2)). No exemption for small craft was found. Foreign vessels are not mentioned. Before a licence to operate "maritime radiotelephone radio communication equipment including land-based equipment" is issued, the person must show a radio operator's certificate under Article 47 of the ITU Radio Regulations (reg. 9(4)).
- **Use.** The holder must "operate on the radio frequency specified in the licence" (reg. 8(a)) and meet "any further condition stated in the licence" (reg. 8(f)). The application form asks for bandwidth, class of emission and power (Schedule II, Part E), but the regulations set no values. Nothing on calls to all stations, broadcasting from a ship, automatic operation or data. The real limits would be in each licence, which was not read.
- **Distress.** Not found.
- **Points 2 and 3: not found** beyond the licence's own frequency and conditions.

### 16.11 Bangladesh

Read: the Bangladesh Telecommunication Regulatory Commission (BTRC) [guidelines list](https://lims.btrc.gov.bd/guidelines), in full. It lists 18 licensing guidelines (internet, mobile, VSAT, satellite, broadband wireless access and others). None is for ship stations or maritime mobile radio. None of the guideline PDFs, no licence form and no law was read.

- **Points 1 to 3: not found.**

### 16.12 Madagascar

Read: three pages of the regulator ARTEC, in full: [Délivrance de licence](https://www.artec.mg/delivrance-de-licence/) (modified 21 August 2025), [Octroi d'autorisation](https://www.artec.mg/octroi-dautorisation/) (modified 26 August 2025) and [Attribution de fréquences](https://www.artec.mg/attribution-de-frequences/) (modified 20 August 2025). Also the [Plan National de Fréquence de la République de Madagascar](https://www.artec.mg/wp-content/uploads/2024/11/PNF.pdf) (no date shown), but only the first third came back as text: the definitions and the allocation table up to about 1.6 MHz. The HF maritime bands, decree 99-228 of 23 May 1999 and decree 2014-1650 were not read.

- **Licence.** A ship station needs a "LICENCE DE STATION DE NAVIRE – LSN", with a "Droit de licence (54.000 Ariary)" (Délivrance page). The application goes to the "Directeur de la Gestion des Fréquences et de la Numérotation", an ARTEC directorate, and needs the vessel's APMF navigation permit; after installation, an approval letter "délivré par l'ACM et l'APMF" (Délivrance page; neither body is spelled out). The Octroi page gives a parallel route for "stations à bord d'un bateau": after a favourable ARTEC opinion, the operator signs "le contrat d'exploitation établi par l'ARTEC". Neither page names the law behind the ship licence. The Plan says any use of frequencies must "être préalablement autorisée" and ties private radio to decree 99-228. No exemption for small craft was found. Foreign vessels are not mentioned.
- **Use.** The Plan "a été établi sur la base du Règlement des Radiocommunications" (introduction). In the part read, the port operations and ship movement services exclude "les messages qui ont le caractère de correspondance publique" (1.12, 1.13). The rules on emission classes in that part (for example 5.64, 110–160 kHz) are for low frequencies and are not relevant to HF. The HF maritime bands and any national footnote on them were not read. Nothing was found on calls to all stations, broadcasting from a ship, automatic operation or data.
- **Distress.** Definitions only. A ship emergency transmitter is for use "exclusivement sur une fréquence de détresse" (2.41). No rule for distress, urgency or safety traffic was found.
- **Points 2 and 3: not found** in the part read.

### 16.13 Comoros

Read: the [forms page](https://anrtic.km/regulation/formulaires) of the Autorité Nationale de Régulation des TIC (ANRTIC), in full (no date shown). It lists eight forms: seven applications for an "attestation d'utilisation des fréquences radioélectriques" (aeronautical, fixed, FM, television, cellular, amateur and experimental, and satellite services) and one for equipment approval. None is for ship stations or maritime radio. The page names no law. The form PDFs and the ANRTIC laws and decrees pages were not read.

- **Points 1 to 3: not found.**

### 16.14 Djibouti

Read: [Arrêté n° 374 réglementant les arraisonnements des navires par radio](https://www.journalofficiel.dj/texte-juridique/arrete-n-374-reglementant-les-arraisonnements-des-navires-par-radio/), published 24 March 1953 in the Journal Officiel (edition 6 of 1 May 1953), in full. The page does not say whether it is still in force. It sets up a health clearance service by radio for ships calling at Djibouti, "assuré par la station Djibouti Radio TXZ (500 kilocycles)" (art. 1). Ships send their quarantine message "en clair ou en code international" 12 to 4 hours before arrival (art. 3). It cites no radio law and says nothing on ship station licences or on what a ship may transmit otherwise. The ARMD website could not be read (client error). No licensing rule or radio law was read.

- **Points 1 to 3: not found.**

### 16.15 Mozambique

Read: [Decreto n.º 36/2026](https://www.incm.gov.mz/wp-content/uploads/2026/08/Decreto-no-362026-Regulamento-de-Licenciamento-de-Telecomunicacoes-e-de-Recursos-Escassos.pdf) of 16 July 2026 (Boletim da República, I Série, n.º 134), which approves the Regulamento de Licenciamento de Telecomunicações e de Recursos Escassos and repeals Decreto n.º 26/2017. It came back as text through article 23(m) of the regulation; the rest came back only as a summary and is not used. Also read in full: the INCM [radio FAQ](https://consumidor.incm.gov.mz/faq-radiocomunicacoes/) (no date shown), and a [proposal to revise the Regulamento de Radiocomunicações](https://www.incm.gov.mz/wp-content/uploads/2026/05/Proposta-de-revisao-do-Regulamento-de-Radiocomunicacoes.pdf) (Ministério das Comunicações e Transformação Digital, September 2025). The proposal is a draft, not law. It would amend only articles 3, 5, 52, 54 and 56 of Decreto n.º 75/2018. Decreto n.º 75/2018 of 26 November, the radio regulation in force, could not be read: both copies found are scanned PDFs with no text layer. The national frequency plan was not read.

- **Licence.** Decreto 36/2026 art. 2: "Compete a Autoridade Reguladora das Comunicações a atribuição de licenças de telecomunicações e de recursos escassos para uso público ou privado." Art. 23 lists the services that need a spectrum licence, among them "(f) serviço móvel marítimo;" and "(g) serviço de movimento de barcos;". Under art. 22(1), applications "para os serviços de radiocomunicações terrestres, aeronáuticos e marítimos" must include, among other documents, the "projecto técnico da estação ou rede" and the equipment's technical manual. The part read does not mention ship stations or vessels as such, and it gives no exemption. The draft proposal (art. 5(3)) would leave licence exemptions to the licensing regulation "e pelo PNAF" (the abbreviation is not spelled out in the part read). The FAQ says nothing on ships.
- **Use.** Not found. The part of Decreto 36/2026 that was read says nothing on calls to all stations, broadcasting, call signs, operator certificates or the ITU Radio Regulations. Art. 3(2)(c) of the draft proposal lists maritime and maritime safety mobile services among the mobile services, but the proposal has no rule on use.
- **Distress.** Not found.
- **Points 2 and 3: not found.**

### 16.16 Tanzania

Read: the [Electronic and Postal Communications (Radio Communication and Frequency Spectrum) Regulations, 2018](https://www.mawasiliano.go.tz/uploads/documents/sw-1687498780-The%20Electronic%20and%20Postal%20Communications%20(Radio%20Frequency%20Spectrum)%20Regulations,%202018.pdf), Government Notice No. 24 published on 2 February 2018, in full. The Minister made them under section 165 of the Act (Cap. 306), and they revoke G.N. No. 424 of 2011 (reg. 38). The signature block is dated 3 January 2017, earlier than the printed publication date. Whether they have been amended since was not checked. The regulator is the "Tanzania Communications Regulatory Authority" (the Authority, reg. 3). The Authority's [band plan for maritime communication services](https://www.tcra.go.tz/tcra-tovuti/2023/mamlaka-website/sector-resources/spectrum-management/attachments/RADIO_FREQUENCY_BAND_PLAN_FOR_MARITIMECOMMUNICATION_SERVICES_1717622462_ca818e168a.pdf) could not be read (client error), so nothing on the HF maritime bands, emission classes or data was read.

- **Licence.** A person shall not "possess, establish, install or use any station in any place or on board any local vessel or aircraft or in any vehicle, without a valid licence granted by the Authority" (reg. 4(2)(b)). The only exemption is "save for non commercial government institution and agencies, responsible for security and safety" (reg. 4(2)). "Local vessel" is not defined. Reg. 31 starts "A ship station licence may be granted by the Authority if –". Its conditions include a seaworthiness certificate, certificated operators "except where the vessel is used solely for pleasure purposes" (reg. 31(b)), and "an accounting authority acceptable to the Authority" (reg. 31(c)). A ship must carry the licence and the "radio operators certificate of competence" (reg. 32(1)). Foreign vessels are not mentioned.
- **Conditions.** "Any radio station on board a ship shall not be used while the ship is within the territorial waters of the United Republic, except for the purposes of:" (a) "safety of navigation, life or property or for any other purpose as may be authorised by the Authority"; and (b) communication on frequency bands that the Authority specifically authorises, subject to conditions the Authority sets (reg. 33, paraphrased). A proviso adds that such use must not cause interference to any other authorised station or network (reg. 33, paraphrased). Paragraphs (a) and (b) are joined by "and", so both conditions apply. A ship station licensee "shall comply with the working procedures set out in the Radio Regulations and with such other requirements as the Authority may determine" (reg. 32(2)). "Radio regulations" means "the radio regulations annexed to the International Telecommunication Convention" (reg. 3). No person shall knowingly transmit "any superfluous signal by any station or network" (reg. 8(3)(e)). Tests, unless prior approval is obtained, "shall be conducted on dummy load" (reg. 8(2)).
- **Distress.** Only the territorial-waters exception for "safety of navigation, life or property" (reg. 33(a)) and the ban on knowingly sending a false or misleading message "likely endanger the safety of any person or of a premises, vessel, aircraft or vehicle" (reg. 8(3)(d)). No distress, urgency or safety procedure was found.
- **Not found:** calls to all stations, broadcasting from ships, data, relays, and unattended or automatic operation.

| # | Transmission | Boat Station | Shore gateway | Unattended Station |
|---|---|---|---|---|
| 1 | Calling anyone in range | **Unclear.** In territorial waters a ship station may be used only for safety or a purpose the Authority authorises (reg. 33(a)), and only on bands the Authority specifically authorises, under its conditions and without interference to other authorised stations (reg. 33(b) and proviso); otherwise the Radio Regulations' working procedures apply (reg. 32(2)); no rule on calls to all. | **Not found.** | **Not found.** A licence is needed for any station (reg. 4(2)). |
| 2 | Automatic answers | **Not found.** | Not found. | Not found. |
| 3 | Grid status to all | **Unclear.** In territorial waters only for an authorised purpose and on a specifically authorised band, without interference (reg. 33); "superfluous" signals are banned (reg. 8(3)(e)). | **Not found.** | **Not found.** |
| 4a | Emergency to all | **Unclear.** Use in territorial waters for "safety of navigation, life or property" is an exception (reg. 33(a)), but it also needs a specifically authorised band and no interference (reg. 33(b) and proviso); nothing on distress procedures or on data. | **Not found.** | **Not found.** |
| 4b | Relays | **Not found.** | Not found. | Not found. |
| 5 | Tests | **Unclear.** On a dummy load unless approved first (reg. 8(2)); this applies to every station. | **Unclear.** Same rule (reg. 8(2)). | **Unclear.** Same rule (reg. 8(2)). |

### 16.17 Somalia

Read: the [licences page](https://nca.gov.so/services/licenses) of the National Communications Authority (NCA), in full (no date shown). Also the [National Communication Law](https://moct.gov.so/en/wp-content/uploads/2023/06/National-Communications-law.pdf), in the English translation published by the Federal Government's Ministry of Post, Communications & Technology, from the cover to article 46. Articles 47 to 70 came back only as a summary and are not used. The translation shows no number or date in the part read, and it calls the regulator the "National Communications Agency" (art. 1(1)). The NCA's spectrum-licensed page could not be read (client error).

- **Licence.** The licences page: "In terms of Article 37, 38, 39, 40, and 41 of the National Communication Act of October 02, 2017, no person may transmit any signal by radio or use radio apparatus to receive any signal by radio, except under and in accordance with a radio frequency spectrum license granted by the Authority." Its "Maritime Spectrum License" table lists eight licences of the type "Ship Radio Station License": seven licensed and one under process. In the law, article 41(1) bars use of a radio station without a communication service licence, and the regulator issues frequency licences (arts 6(5), 36(2)). The Act applies within the boundaries of Somalia, except "communications used by the Armed Forces" (art. 3(1)). No exemption for small craft or foreign vessels was found.
- **Use.** Not found. The part of the law that was read and the licences page say nothing on calls to all stations, broadcasting from ships, data, interference or the ITU Radio Regulations. Article 38(3) sets frequencies aside for "Fire Department and Public Safety." but gives no rule on maritime use.
- **Distress.** Not found.
- **Points 2 and 3: not found.**

### 16.18 Eritrea

Read: the [Communications Proclamation No. 102/1998](https://www.itu.int/ITU-D/treg/Legislation/Eritrea/proclam.html), done at Asmara on 2 March 1998, in full, in a transcription on ITU's website (not checked against the Gazette). It comes into force on publication in the Gazette (art. 55). The regulator is the Ministry of Transport and Communications (art. 4(1)), acting through its Communications Department (arts 2(d), 4(2)). Any amendments, and any regulations made under the Proclamation, were not found.

- **Licence.** "This Proclamation also applies to seagoing vessels and aircrafts registered in Eritrea, and to works, plants and devices of any kind in connection with off-shore activities." (art. 3(2)). Under art. 34, radio equipment may be possessed, established or used only once the Department has issued a certificate, and the Department assigns frequencies (art. 33). The radio part applies "unless exemptions have been made by the Department" (art. 32). There is no rule specific to ship stations, and nothing on foreign vessels or small craft.
- **Use.** A certificate may set conditions on, among other things, transmission power, location, bandwidth and coverage (art. 34); no figures are given. A frequency assignment "may also be revoked pursuant to international agreements which Eritrea has ratified." (art. 35(2)). The Radio Regulations are not named. Nothing was found on calls to all stations, broadcasting from ships, or automatic operation.
- **Distress.** Not found. The only emergency rule is for network operators: "In emergency situations that involve serious threats to health, security or public order" they must restrict use (art. 16(2)).
- **Points 2 and 3: not found.**

### 16.19 Sudan

Read: the [licensing page](https://tpra.gov.sd/en/services/telecom-licensing/) of the Telecommunications and Post Regulatory Authority (TPRA, as the About page names it). About the first half came back as text, including the ship radio licence section. The rest came back only as a summary and is not used. Also read in full: the TPRA [About page](https://tpra.gov.sd/en/about-the-authority/) (last updated 21 May 2025). It says "the new Telecommunications and Post Law for 2018 was adopted, replacing the 2001 Telecommunications Law." Neither that law nor the 2019 licensing regulation the licensing page cites was read.

- **Licence.** The licensing page lists an "Issuance of Ship Radio License", which covers the use of wireless devices installed on ships or vessels registered in Sudan. The applicant supplies a "Ship registration certificate.", a "List of details for the wireless devices installed on the ship." and an "Approval letter from the Ports Authority." Requests go to the TPRA director, and fees follow "the Authorized Schedule of Telecommunications and Postal Services Fees." The page names no law for the ship licence, and nothing on foreign vessels or small craft was found.
- **Use.** Not found.
- **Distress.** Not found.
- **Points 2 and 3: not found.**

### 16.20 Saudi Arabia

Read: a document titled "[Maritime radiocommunications regulations](https://istitlaa.ncc.gov.sa/en/transportation/citc/mrr/Documents/Maritime%20radiocommunications%20regulations.pdf)", hosted on istitlaa.ncc.gov.sa. Its text says "This document is issued by the Communications, Space and Technology Commission (CST)". It came back as text from page 2 to the VHF channel table. The cover page was not captured, so its date and version are not known, and the part read does not say whether it is a draft or the final text. The rest came back only as a summary and is not used. CST's maritime services page and its 2023 press release on publishing the maritime spectrum regulations could not be read (robots.txt unreachable), so the final text was not read. **Because its status is unknown, the points below are not reported as law in force.**

- **Licence (that text).** "A radio Licence is required for the use of any radio-communication equipment in the Kingdom." (9.1.4). Section 10.1.1 describes a ship station radio licence for all the radio equipment named in it, on a named vessel registered in the Kingdom with the TGA (not spelled out in the part read). Under 11.1, an application can be made once the TGA has given final approval to register the vessel. Licences run "for a one-year to 5 years" (12.1). Nothing was found on small craft or on foreign vessels, except that IMT stations on board a vessel "should not be operated within KSA internal waters, harbours and ports." (21.1).
- **Use (that text).** Licensees operate "at licensed frequencies within technical parameters specified in the licence" (15.1.2). The bands follow "ITU international frequency allocations for Region 1" (5.4). Table 3 lists 4 to 27.5 MHz for "Maritime mobile HF radiotelephony", with twelve national HF radiotelephony channels shared with other countries. CST issues call signs for ship and coast stations not fitted with DSC (20.1), and "Call signs are used in voice calling procedure from ship and coast stations" (20.4). No rule was found on calls to all stations, broadcasting from ships, HF data, automatic operation or tests.
- **Distress (that text).** Only channel and frequency labels: 2182 kHz "International distress and calling" (Table 3), and channel 16 "DISTRESS, SAFETY AND CALLING" (Appendix 18 table). No priority or any-means rule was found.
- **Points 1 to 3: not found** in a text known to be in force.

### 16.21 Yemen

Read: Republican Decree Law No. 38 of 1991 on the basic law of wired and wireless telecommunications, dated 13 April 1991, in the Arabic copy on the [Yemeni Observatory for Information](https://www.almarsd.net/archives/323) website (the name the page gives itself; not an official gazette). Articles 1 to 21 came back as text, and article 22 up to item 7; the rest came back only as a summary and is not used. The page notes that some articles were amended by Law No. 33 of 1996; that law was not read (the National Information Center copies of both laws could not be fetched: robots.txt unreachable, and a client error). Also read: an [English translation](https://www.wto.org/english/thewto_e/acc_e/yem_e/WTACCYEM4A1_LEG_16.pdf) on the WTO website, titled "Republican Decree on Law #38 of 1991 Pertaining to Wired and Wireless Telecommunications as amended". Its extracted text is incomplete (articles 6 to 11 are missing) and shows no cover page, translator or date; its article 13 reads "This Law shall enter into force with effect as from 23/10/1996." The English below paraphrases the Arabic copy; the translations are our own. Whether any later law or regulation replaces these texts was not found.

- **Licence.** The Ministry alone establishes and operates wireless stations, including earth space stations, and licenses the use of the frequencies assigned to the Republic (art. 3(1)(b) and (i) in the Arabic lettering). The Minister may license any ministry, public body or private natural or legal person to accept, send and receive messages (art. 3). Importing, exporting, making or transferring wireless equipment needs the Minister's licence, which sets the permitted times, frequencies and kind of service (art. 22(1)(a)). Wireless equipment used on ships and aircraft within the Republic's territory is subject to the Republic's civil navigation laws and regulations and to the international agreements it has ratified (art. 5(4)). No rule specific to ship stations, foreign vessels or small craft was found in the part read.
- **Use.** Item 21 of article 5 bans outright four uses of licensed wireless equipment: (a) picking up correspondence one is not allowed to pick up (correspondence picked up by accident may not be recorded, passed on or used); (b) sending, or trying to send, a false or misleading danger signal on purpose; (c) sending on purpose signals, messages or pictures contrary to Islamic Sharia, public order, the social system, morals, or the security and integrity of the State; and (d) commercial advertising, or broadcasting entertainment or radio programmes aimed at listeners inside or outside the Republic. Item (d) also bans use in ways that may harm the State or its foreign relations. Whether item (d) reaches data or messages sent to all stations, rather than programmes for listeners, is unclear. Nothing was found on calls to all stations, automatic operation or the ITU Radio Regulations.
- **Distress.** Not found, beyond the ban on false danger signals (art. 5(21)(b)). In a general emergency the Minister may require licensees, other than the armed forces and security services, to stop wireless transmission for a limited time (art. 5(3)), and may suspend licences (art. 3(3)).
- **Points 2 and 3: not found.**
