"""Writes the practice maintenance manuals (PDF) used to test the assistant.
Run:  python docs/make_manuals.py     Output: docs/manuals/*.pdf
The limits here match the rules in server/predictor.py."""
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (ListFlowable, ListItem, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = Path(__file__).parent / "manuals"
OUT.mkdir(exist_ok=True)

base = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=base["Title"], fontSize=20, leading=24, alignment=0, spaceAfter=4)
SUB = ParagraphStyle("Sub", parent=base["Normal"], textColor=colors.HexColor("#5b6573"), spaceAfter=14)
H2 = ParagraphStyle("H2", parent=base["Heading2"], fontSize=14, spaceBefore=14, spaceAfter=6,
                    textColor=colors.HexColor("#1f4f99"))
P = ParagraphStyle("P", parent=base["Normal"], fontSize=10.5, leading=15, spaceAfter=6)
NOTE = ParagraphStyle("Note", parent=P, backColor=colors.HexColor("#fff4d6"), borderPadding=8,
                      spaceBefore=6, spaceAfter=12)


def bullets(items, numbered=False):
    return ListFlowable([ListItem(Paragraph(i, P), leftIndent=14) for i in items],
                        bulletType="1" if numbered else "bullet", leftIndent=14,
                        bulletFontSize=10 if numbered else 8)


def table(rows, widths):
    t = Table(rows, colWidths=[w * cm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4f99")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#c9ced6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f9")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    # wrap cell text so long cells break lines
    for r in range(len(rows)):
        for c in range(len(rows[r])):
            if isinstance(rows[r][c], str):
                style = ParagraphStyle("c", parent=P, fontSize=9.5, leading=12, spaceAfter=0,
                                       textColor=colors.white if r == 0 else colors.black,
                                       fontName="Helvetica-Bold" if r == 0 else "Helvetica")
                rows[r][c] = Paragraph(rows[r][c], style)
    return Table(rows, colWidths=[w * cm for w in widths], repeatRows=1, style=t._tblStyle) if False else _rebuild(rows, widths, t)


def _rebuild(rows, widths, old):
    t = Table(rows, colWidths=[w * cm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4f99")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#c9ced6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f9")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def zone_bar(title, zones, width=16.5 * cm, height=2.2 * cm):
    """A horizontal bar split into coloured zones. zones = [(label, share, colour)]"""
    d = Drawing(width, height)
    d.add(String(0, height - 11, title, fontName="Helvetica-Bold", fontSize=10))
    x = 0
    for label, share, colour in zones:
        w = width * share
        d.add(Rect(x, 14, w, 24, fillColor=colors.HexColor(colour), strokeColor=colors.white))
        d.add(String(x + w / 2, 22, label, fontName="Helvetica-Bold", fontSize=8.5,
                     fillColor=colors.white, textAnchor="middle"))
        x += w
    return d


def build(filename, title, code, story):
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(colors.HexColor("#6a7482"))
        canvas.drawString(2 * cm, 1.2 * cm, f"{code}  |  {title}  |  Practice manual for the Machine Assistant app")
        canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(str(OUT / filename), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm, title=title, author="Maintenance Department")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("wrote", filename)


# ---------------------------------------------------------------- MM-01 tool care
build("MM-01 Cutting Tool Care and Replacement.pdf", "Cutting Tool Care and Replacement", "MM-01", [
    Paragraph("Cutting Tool Care and Replacement", H1),
    Paragraph("Document MM-01  |  For operators, supervisors and maintenance staff", SUB),

    Paragraph("1. Purpose", H2),
    Paragraph("This manual explains when to inspect and replace the cutting tool on a machine. A worn tool is the most "
              "common cause of machine failure. It makes the machine work harder, raises the torque, creates heat and "
              "ruins the finish of the product. Following the limits in this manual prevents tool wear failure (TWF).", P),

    Paragraph("2. Tool wear limits", H2),
    Paragraph("Tool wear is the number of minutes the current tool has been cutting. The machine records it as the "
              "tool wear reading. Use the limits in the table.", P),
    zone_bar("Tool wear in minutes", [("0 to 199: Normal", 0.5, "#1a7f4b"), ("200-239: Inspect", 0.25, "#b36b00"),
                                       ("240+: Replace", 0.25, "#c0302b")]),
    Spacer(1, 6),
    table([["Tool wear", "Status", "What to do"],
           ["0 to 199 minutes", "Normal", "Keep working. Note the tool wear reading at the end of the shift."],
           ["200 to 239 minutes", "Inspect", "Inspect the tool at the next stop. Prepare a new tool. Plan the replacement."],
           ["240 minutes or more", "Replace now", "Replace the cutting tool within the current shift. Log the replacement."]],
          [4, 3, 9.5]),

    Paragraph("3. How to inspect a cutting tool", H2),
    bullets(["Stop the cutting and wait until the spindle has fully stopped.",
             "Look at the cutting edge under good light. Check for chips, cracks, rounded edges or a shiny worn strip.",
             "Run a fingernail gently along the side of the edge (never the cutting edge). A rough or stepped edge means wear.",
             "Check the tool holder for dirt, looseness or damage.",
             "If the edge is chipped or cracked, replace the tool even if the wear reading is below 200 minutes.",
             "Record the inspection result and the tool wear reading in the maintenance log."], numbered=True),

    Paragraph("4. How to replace a cutting tool", H2),
    bullets(["Stop the machine and apply lockout (see manual MM-04, section on lockout).",
             "Let the tool cool if the machine was running hot.",
             "Loosen the clamp and remove the old tool. Wear gloves. Used edges are sharp.",
             "Clean the tool seat with a dry cloth. Remove all dust and metal chips.",
             "Fit the new tool of the correct type, seat it fully and tighten the clamp to the correct torque.",
             "Remove the lockout and start the machine at low load.",
             "Reset the tool wear counter to 0 minutes. Update the machine in the app with the new tool wear reading.",
             "Run a test cut. Listen for unusual noise and check the surface finish before returning to normal production."],
            numbered=True),
    PageBreak(),

    Paragraph("5. Signs of a worn tool", H2),
    bullets(["Rough or burned surface finish on the product.",
             "Squealing, chattering or grinding noise while cutting.",
             "Torque rising above its normal value for the same job.",
             "The machine running hotter than usual.",
             "Burrs or sharp edges on the finished part.",
             "Metal chips that look blue or discoloured."]),

    Paragraph("6. Why late replacement is costly", H2),
    Paragraph("A tool kept beyond 240 minutes needs more torque to cut. High torque combined with high tool wear can "
              "lead to overstrain, which can damage the motor and the drive (see manual MM-03). A broken tool can also "
              "damage the product and the machine. Replacing a tool early is cheap. Repairing a machine is not.", P),
    Paragraph("Tip: if the machine in the app shows the status <b>Tool is worn out</b> or <b>Tool needs inspection</b>, "
              "follow this manual first.", NOTE),

    Paragraph("7. Record keeping", H2),
    Paragraph("After every inspection or replacement, record the date and time, the machine name, the tool wear reading "
              "before the change, the action taken and your name. A good record helps the next shift and helps find "
              "patterns, for example a machine that wears tools faster than others.", P),
])

# ---------------------------------------------------------------- MM-02 heat
build("MM-02 Cooling and Heat Management.pdf", "Cooling and Heat Management", "MM-02", [
    Paragraph("Cooling and Heat Management", H1),
    Paragraph("Document MM-02  |  For operators, supervisors and maintenance staff", SUB),

    Paragraph("1. Purpose", H2),
    Paragraph("A machine must be able to pass its heat to the air around it. If it cannot, it overheats and fails. This "
              "manual explains how to recognise a heat problem and how to fix it. This kind of failure is called "
              "heat dissipation failure (HDF).", P),

    Paragraph("2. The temperature gap", H2),
    Paragraph("The temperature gap is the process temperature minus the air temperature, both in kelvin (K). A healthy "
              "machine usually has a gap of about 10 K, because the process is hotter than the room and the cooling "
              "system carries the heat away.", P),
    Paragraph("<b>Rule:</b> if the temperature gap is below 8.6 K and the rotational speed is below 1380 rpm, the machine "
              "cannot shed its heat. Treat this as a heat dissipation failure risk and act at once.", NOTE),
    zone_bar("Temperature gap (process minus air)", [("Below 8.6 K at low speed: danger", 0.4, "#c0302b"),
                                                      ("8.6 K and above: normal", 0.6, "#1a7f4b")]),
    Spacer(1, 6),
    Paragraph("Example: air temperature 302.5 K and process temperature 310.0 K gives a gap of 7.5 K. If the machine is "
              "running at 1300 rpm, the gap is below 8.6 K and the speed is below 1380 rpm. This is a heat problem.", P),

    Paragraph("3. What to do when the machine cannot shed heat", H2),
    bullets(["Reduce the load or the feed rate to lower the heat the machine produces.",
             "Check the coolant level and the coolant flow. Top up if low.",
             "Clean the air vents and filters. Blocked vents are the most common cause.",
             "Check that the cooling fan turns freely and at full speed.",
             "Check the room. Hot, closed or dusty rooms make cooling harder. Open doors or improve ventilation.",
             "Watch the temperature gap for 15 minutes after the fix.",
             "If the gap does not recover, stop the machine and tell your supervisor."], numbered=True),
    PageBreak(),

    Paragraph("4. Cleaning the air vents", H2),
    bullets(["Stop the machine and apply lockout.",
             "Remove the vent cover or filter.",
             "Blow dust out with low-pressure air or vacuum it. Do not use water.",
             "Wipe the vent opening with a dry cloth.",
             "Refit the cover. Make sure nothing blocks the airflow, such as boxes or tools placed against the vent.",
             "Clean the vents at least once a week. Clean them daily in dusty areas."], numbered=True),

    Paragraph("5. Weekly cooling system checks", H2),
    table([["Item", "Check", "Frequency"],
           ["Coolant level", "Between minimum and maximum marks", "Daily"],
           ["Coolant condition", "Clear, no oil film, no bad smell. Replace every 3 months or sooner if dirty.", "Weekly"],
           ["Cooling fan", "Turns freely, no unusual noise", "Weekly"],
           ["Air vents and filters", "Clean and not blocked", "Weekly"],
           ["Hoses and pipes", "No leaks, cracks or loose clamps", "Monthly"]],
          [4, 9, 3.5]),

    Paragraph("6. When to stop immediately", H2),
    bullets(["Smoke, a burning smell or visible steam.",
             "The temperature gap stays below 8.6 K at low speed after the fixes above.",
             "The coolant has leaked or the coolant pump is not running.",
             "The machine casing is too hot to touch for more than a second."]),
    Paragraph("After stopping, apply lockout, tell your supervisor and record what you saw.", P),
])

# ---------------------------------------------------------------- MM-03 power
build("MM-03 Power and Overstrain Safety.pdf", "Power and Overstrain Safety", "MM-03", [
    Paragraph("Power and Overstrain Safety", H1),
    Paragraph("Document MM-03  |  For supervisors and maintenance staff", SUB),

    Paragraph("1. Purpose", H2),
    Paragraph("This manual covers two electrical and mechanical limits: the power the machine uses, and the overstrain "
              "limit that protects the motor and drive. Breaking either limit can cause power failure (PWF) or "
              "overstrain failure (OSF).", P),

    Paragraph("2. Power limits", H2),
    Paragraph("Power in watts is calculated as: <b>power = torque x speed x 2 x pi / 60</b>, with torque in newton "
              "metres (Nm) and speed in revolutions per minute (rpm).", P),
    Paragraph("Example: 40 Nm at 1500 rpm gives 40 x 1500 x 2 x 3.1416 / 60 = about 6,283 W. This is inside the safe range.", P),
    zone_bar("Power in watts", [("Under 3,500", 0.2, "#b36b00"), ("3,500 to 9,000 W: safe", 0.6, "#1a7f4b"),
                                 ("Over 9,000", 0.2, "#c0302b")]),
    Spacer(1, 6),
    table([["Power", "What it means", "Likely causes"],
           ["Below 3,500 W", "Machine is underloaded or slipping", "Loose or broken drive belt, tool not cutting, motor fault"],
           ["3,500 to 9,000 W", "Safe operating range", "None. Work normally."],
           ["Above 9,000 W", "Machine is overloaded", "Load too heavy, worn tool, jammed material, motor fault"]],
          [3.5, 5.5, 7.5]),

    Paragraph("3. What to do when power is outside the safe range", H2),
    bullets(["Stop the machine safely and apply lockout.",
             "Check the motor: noise, heat, vibration, loose mounting.",
             "Check the power supply: cables, plugs, fuses and the control panel. Only a qualified electrician may open electrical panels.",
             "Check the drive belt or coupling for slipping or damage.",
             "Review the load settings. Reduce the load to the recommended value for the job.",
             "Restart at low load and watch the power reading before returning to full production."], numbered=True),
    PageBreak(),

    Paragraph("4. Overstrain limit", H2),
    Paragraph("Overstrain happens when a worn tool is used with a high torque. To check, multiply the tool wear in minutes "
              "by the torque in newton metres. The result must stay below the limit for the product type.", P),
    table([["Product type", "Overstrain limit (tool wear x torque)", "Warning level (85 percent of the limit)"],
           ["L (low quality)", "11,000", "9,350"],
           ["M (medium quality)", "12,000", "10,200"],
           ["H (high quality)", "13,000", "11,050"]],
          [4, 6.5, 6]),
    Spacer(1, 6),
    Paragraph("Example: product type L, tool wear 200 minutes, torque 60 Nm gives 200 x 60 = 12,000. This is above the "
              "limit of 11,000 for type L. The machine is overstrained.", P),

    Paragraph("5. What to do when the machine is overstrained or close to it", H2),
    bullets(["Reduce the torque setting straight away.",
             "Replace the worn tool early (see manual MM-01). A fresh tool lowers the torque needed.",
             "Check that the material and feed rate match the job. Too heavy a cut raises torque.",
             "After the change, check that tool wear x torque is back below the warning level.",
             "Record the readings, the action and the result in the maintenance log."], numbered=True),

    Paragraph("6. Motor inspection checklist", H2),
    bullets(["Listen for grinding, humming or knocking.",
             "Feel the casing carefully (back of the hand). It should be warm, not too hot to hold.",
             "Check the mounting bolts and the coupling.",
             "Check that the cooling fins and fan are clean.",
             "Look for burn marks, melted insulation or a burning smell. If found, stop and call an electrician."]),
    Paragraph("Safety: never open electrical panels or touch motor wiring unless you are qualified and the machine is locked out.", NOTE),
])

# ---------------------------------------------------------------- MM-04 daily + emergency
build("MM-04 Daily Checks and Emergency Procedures.pdf", "Daily Checks and Emergency Procedures", "MM-04", [
    Paragraph("Daily Checks and Emergency Procedures", H1),
    Paragraph("Document MM-04  |  For all staff", SUB),

    Paragraph("1. Start-of-shift checklist", H2),
    bullets(["Check the Machines page in the app. Open any machine marked High risk or Medium risk first.",
             "Walk around the machine. Look for leaks, loose parts and anything blocking the air vents.",
             "Check the coolant level.",
             "Check the cutting tool for wear and damage. Note the tool wear reading.",
             "Listen to the machine at idle for unusual noise.",
             "Confirm that guards and emergency stop buttons are in place and working."], numbered=True),

    Paragraph("2. What the risk levels in the app mean", H2),
    table([["Risk level", "Meaning", "What to do"],
           ["High risk", "The model gives a failure chance of 30 percent or more, or a safety limit in manuals MM-01 to MM-03 is broken.",
            "Inspect the machine before continuing. Follow the manual for the issue shown. Tell your supervisor."],
           ["Medium risk", "Failure chance of 10 to 30 percent, or a reading is close to a limit.",
            "Inspect at the next stop. Prepare parts. Watch the readings."],
           ["Low risk", "Failure chance below 10 percent and no limit is close.", "Work normally. Do the usual checks."]],
          [3, 7, 6.5]),
    Paragraph("The risk comes from a computer model. It is a guide, not a guarantee. If something looks, sounds or smells "
              "wrong, stop and check, whatever the app says.", NOTE),
    PageBreak(),

    Paragraph("3. Emergency stop", H2),
    Paragraph("Press the red emergency stop button if there is smoke, fire, a burning smell, a person in danger, a loud "
              "bang, or a part that has broken or come loose.", P),
    bullets(["Press the emergency stop. Do not try to fix the machine while it is moving.",
             "Move away from the machine. If anyone is hurt, call for first aid at once.",
             "If there is a fire and it is small and safe to do so, use the correct extinguisher. Otherwise leave and raise the alarm.",
             "Tell your supervisor. Do not restart until a supervisor or maintenance staff say it is safe."], numbered=True),

    Paragraph("4. Lockout before any repair", H2),
    Paragraph("Lockout makes sure a machine cannot start while someone is working on it.", P),
    bullets(["Tell the people nearby that you are going to lock out the machine.",
             "Stop the machine using the normal stop.",
             "Switch off the power at the isolator and remove stored energy such as pressure or a raised part.",
             "Fit your own padlock and tag to the isolator. Only you hold the key.",
             "Try to start the machine to prove it cannot run. Then return the controls to off.",
             "When the work is finished, check that all tools are removed and guards are back, then remove your lock and tag."],
            numbered=True),

    Paragraph("5. Who to tell", H2),
    table([["Situation", "Tell"],
           ["Machine shows High risk or a limit is broken", "Your supervisor"],
           ["Injury, fire or smoke", "Emergency services and your supervisor"],
           ["Electrical fault or burning smell from wiring", "A qualified electrician and your supervisor"],
           ["Repeated faults on the same machine", "Maintenance supervisor, to plan a full service"]],
          [8, 8.5]),

    Paragraph("6. Quick reference: all limits", H2),
    table([["Item", "Limit", "Manual"],
           ["Tool wear", "Inspect at 200 minutes. Replace by 240 minutes.", "MM-01"],
           ["Temperature gap", "Below 8.6 K with speed below 1380 rpm is a heat failure risk.", "MM-02"],
           ["Power", "Safe range 3,500 to 9,000 W.", "MM-03"],
           ["Overstrain (tool wear x torque)", "Type L 11,000. Type M 12,000. Type H 13,000.", "MM-03"]],
          [5, 9.5, 2]),
])
