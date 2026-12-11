# Station interface mockup archive

Historical Station and Desktop interface concepts for design review. The screens use sample data and reflect the design at the time.

**Superseded.** These screens are not the current design. In particular, the "all OMail is public radio traffic" model and the delivery statuses shown predate the accepted encryption and evidence decisions (ADR-009, ADR-025). See the decisions in this repository for the current model.

**Redacted.** On 2026-12-11 (UTC), personal, vessel and device names in the September files were replaced with placeholders (Example Vessel, Partner Vessel, Alex, Casey, Pat Doe) in the HTML and JavaScript, and pixelated in both PNGs. The ZIP was rebuilt from the redacted files. Layout, sample positions and everything else are unchanged. The December files needed no redaction.

## September prototypes

Dates and times are UTC. "Recorded creation" is the original file's recorded creation time. "Redacted" is when the archived copy was redacted.

| Recorded creation (UTC) | Redacted (UTC) | Artifact |
| --- | --- | --- |
| 2026-09-01 22:30:44 | 2026-12-11 | [Light dashboard concept](2026-09-01/dashboard-light.png) |
| 2026-09-01 22:34:22 | 2026-12-11 | [Original HTML prototype](2026-09-01/index.html) |
| 2026-09-01 22:34:23 | 2026-12-11 | [Original prototype package (ZIP)](2026-09-01/oceanmail-ui-prototype.zip) |
| 2026-09-01 22:38:19 | 2026-12-11 | [OceanMail-UI-Prototype-v2.html](2026-09-01/OceanMail-UI-Prototype-v2.html) |
| 2026-09-01 23:13:16 | 2026-12-11 | [OceanMail-UI-Prototype-v3.html](2026-09-01/OceanMail-UI-Prototype-v3.html) |
| 2026-09-01 23:17:33 | 2026-12-11 | [OceanMail-UI-Prototype-v3-fixed.html](2026-09-01/OceanMail-UI-Prototype-v3-fixed.html) |
| 2026-09-02 00:23:27 | 2026-12-11 | [OceanMail-UI-Prototype-v4-tested.html](2026-09-02/OceanMail-UI-Prototype-v4-tested.html) |
| 2026-09-02 00:37:25 | 2026-12-11 | [OceanMail-UI-Prototype-v4.1.html](2026-09-02/OceanMail-UI-Prototype-v4.1.html) |
| 2026-09-02 00:39:41 | 2026-12-11 | [OceanMail-UI-Prototype-v4.2.html](2026-09-02/OceanMail-UI-Prototype-v4.2.html) |
| 2026-09-02 16:15:24 | 2026-12-11 | [Dark dashboard concept](2026-09-02/dashboard-dark.png) |
| 2026-09-02 16:20:34 | 2026-12-11 | [OceanMail-UI-Prototype-v5.1.html](2026-09-02/OceanMail-UI-Prototype-v5.1.html) |
| 2026-09-02 16:45:12 | 2026-12-11 | [OceanMail-UI-Prototype-v5.2.html](2026-09-02/OceanMail-UI-Prototype-v5.2.html) |

To preview an HTML prototype, open it locally in a browser. Keep the original prototype’s `app.js` and `styles.css` next to its `index.html`. The v5.2 map loads MapLibre and map tiles from external services.


## December Station and Thunderbird mockups

The shared design canvas records creation at 2026-12-04 21:36:05 UTC. The archive contains the [canvas manifest](2026-12-04/source/canvas.json) and the four source screens.

- [Station web UI · Overview](2026-12-04/source/Main.dc.html)
- [Station web UI · One message's evidence trail](2026-12-04/source/Evidence.dc.html)
- [Thunderbird · Station space](2026-12-04/source/DesktopStation.dc.html)
- [Thunderbird · Sent folder with OceanMail Status](2026-12-04/source/DesktopSent.dc.html)

The [Desktop mockup notes](https://github.com/OceanMail/oceanmail-desktop/blob/46931ab5f28e4bdc485e1d074a3eee4eb6339a9c/docs/design/mockups/2026-12-station-ui/README.md) document screen intent, review notes, and the evidence labels used in the mockups.
