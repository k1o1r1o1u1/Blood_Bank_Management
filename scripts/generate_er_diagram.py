import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def draw_er_diagram():
    # -------------------------------------------------------------------------
    # Canvas & Configuration
    # -------------------------------------------------------------------------
    # Dimensions: 26 x 19 inches at 300 DPI for pristine quality and massive spacing
    fig, ax = plt.subplots(figsize=(26, 19), dpi=300)
    ax.set_xlim(0, 2600)
    ax.set_ylim(0, 1900)
    ax.axis('off')

    # Styling Palette (Classic Academic Textbook Style)
    ENTITY_FILL = '#F8FAFC'
    REL_FILL = '#FFFFFF'
    ATTR_FILL = '#FFFFFF'
    PK_ATTR_FILL = '#EEF2F6'
    BORDER_COLOR = '#0F172A'
    TEXT_COLOR = '#0F172A'
    LINE_COLOR = '#1E293B'

    # Title & Subtitle Header
    ax.text(1300, 1845, "BLOOD BANK MANAGEMENT SYSTEM — CONCEPTUAL ER DIAGRAM",
            ha='center', va='center', fontsize=18, fontweight='bold', color=TEXT_COLOR)
    ax.text(1300, 1812, "Classical Elmasri & Navathe Notation: 1:N / M:N Cardinality Ratios & Single/Double Line Participation",
            ha='center', va='center', fontsize=11.5, fontstyle='italic', color='#475569')

    # Legend / Key in Top-Left Corner
    legend_box = patches.Rectangle((70, 1750), 330, 95, facecolor='#FFFFFF', edgecolor='#94A3B8', linewidth=1.0, zorder=2)
    ax.add_patch(legend_box)
    ax.text(80, 1825, "NOTATION KEY:", fontsize=9, fontweight='bold', color=TEXT_COLOR)
    ax.plot([80, 130], [1805, 1805], color=LINE_COLOR, linewidth=1.4)
    ax.text(138, 1805, "Single Line: Partial Participation", fontsize=8, va='center', color=TEXT_COLOR)
    ax.plot([80, 130], [1785, 1785], color=LINE_COLOR, linewidth=1.4)
    ax.plot([80, 130], [1781, 1781], color=LINE_COLOR, linewidth=1.4)
    ax.text(138, 1783, "Double Line: Total Participation", fontsize=8, va='center', color=TEXT_COLOR)
    ax.text(80, 1763, "Labels: 1, N (Cardinality Ratios)", fontsize=8, fontstyle='italic', color='#475569')

    # Helper: Entity Box
    def draw_entity(x, y, w, h, name):
        rect = patches.FancyBboxPatch(
            (x - w/2, y - h/2), w, h,
            boxstyle="square,pad=0",
            facecolor=ENTITY_FILL, edgecolor=BORDER_COLOR, linewidth=2.2, zorder=4
        )
        ax.add_patch(rect)
        ax.text(x, y, name, ha='center', va='center', fontsize=13, fontweight='bold', color=TEXT_COLOR, zorder=5)
        return (x, y, w, h)

    # Helper: Relationship Diamond
    def draw_relationship(x, y, w, h, name):
        pts = [[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]]
        poly = patches.Polygon(pts, closed=True, facecolor=REL_FILL, edgecolor=BORDER_COLOR, linewidth=1.8, zorder=4)
        ax.add_patch(poly)
        ax.text(x, y, name, ha='center', va='center', fontsize=10, fontweight='bold', color=TEXT_COLOR, zorder=5)
        return (x, y, w, h)

    # Helper: Attribute Oval
    def draw_attribute(x, y, w, h, name, is_pk=False):
        ellipse = patches.Ellipse(
            (x, y), w, h,
            facecolor=PK_ATTR_FILL if is_pk else ATTR_FILL,
            edgecolor=BORDER_COLOR, linewidth=1.3, zorder=4
        )
        ax.add_patch(ellipse)
        t = ax.text(x, y, name, ha='center', va='center', fontsize=9, color=TEXT_COLOR, zorder=5)
        if is_pk:
            t.set_fontweight('bold')
            text_len = len(name) * 5.8
            ax.plot([x - text_len/2, x + text_len/2], [y - 10, y - 10], color=BORDER_COLOR, linewidth=1.3, zorder=5)
        return (x, y)

    # Helper: Single or Double line between two points
    def draw_connection_line(p1, p2, is_total=False, label=None, label_pos=(0, 0)):
        x1, y1 = p1
        x2, y2 = p2
        dx = x2 - x1
        dy = y2 - y1
        length = np.hypot(dx, dy)

        if length == 0:
            return

        if not is_total:
            # Single line (Partial participation)
            ax.plot([x1, x2], [y1, y2], color=LINE_COLOR, linewidth=1.4, zorder=2)
        else:
            # Double line (Total participation)
            offset = 2.4
            perp_x = -dy / length * offset
            perp_y = dx / length * offset

            ax.plot([x1 + perp_x, x2 + perp_x], [y1 + perp_y, y2 + perp_y], color=LINE_COLOR, linewidth=1.3, zorder=2)
            ax.plot([x1 - perp_x, x2 - perp_x], [y1 - perp_y, y2 - perp_y], color=LINE_COLOR, linewidth=1.3, zorder=2)

        if label:
            lx = (x1 + x2) / 2 + label_pos[0]
            ly = (y1 + y2) / 2 + label_pos[1]
            ax.text(lx, ly, label, ha='center', va='center', fontsize=11, fontweight='bold',
                    bbox=dict(boxstyle='square,pad=0.2', facecolor='white', edgecolor='none', alpha=0.95), zorder=6)

    # Helper: Multi-segment orthogonal connection line (Single or Double)
    def draw_orthogonal_connection(points, is_total=False, label=None, label_idx=0, label_pos=(0, 0)):
        offset = 2.4
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i+1]
            dx = x2 - x1
            dy = y2 - y1
            length = np.hypot(dx, dy)
            if length == 0:
                continue

            if not is_total:
                ax.plot([x1, x2], [y1, y2], color=LINE_COLOR, linewidth=1.4, zorder=2)
            else:
                perp_x = -dy / length * offset
                perp_y = dx / length * offset
                ax.plot([x1 + perp_x, x2 + perp_x], [y1 + perp_y, y2 + perp_y], color=LINE_COLOR, linewidth=1.3, zorder=2)
                ax.plot([x1 - perp_x, x2 - perp_x], [y1 - perp_y, y2 - perp_y], color=LINE_COLOR, linewidth=1.3, zorder=2)

        if label:
            p1 = points[label_idx]
            p2 = points[label_idx + 1]
            lx = (p1[0] + p2[0]) / 2 + label_pos[0]
            ly = (p1[1] + p2[1]) / 2 + label_pos[1]
            ax.text(lx, ly, label, ha='center', va='center', fontsize=11, fontweight='bold',
                    bbox=dict(boxstyle='square,pad=0.2', facecolor='white', edgecolor='none', alpha=0.95), zorder=6)

    # =========================================================================
    # 1. ENTITY COORDINATES (3-Tier Spacious Grid Layout)
    # =========================================================================
    # Row 1 (Top, Y=1500): DONORS (Left), BLOOD_GROUPS (Center), STAFF (Right)
    # Row 2 (Middle, Y=950): DONATIONS (Left), BLOOD_UNITS (Center)
    # Row 3 (Bottom, Y=400): HOSPITALS (Left), BLOOD_REQUESTS (Center), ISSUES (Right)

    e_donors    = draw_entity(420,  1500, 160, 56, "DONORS")
    e_bg        = draw_entity(1300, 1500, 180, 56, "BLOOD_GROUPS")
    e_staff     = draw_entity(2180, 1500, 160, 56, "STAFF")

    e_donations = draw_entity(420,  950,  170, 56, "DONATIONS")
    e_units     = draw_entity(1300, 950,  180, 56, "BLOOD_UNITS")

    e_hosp      = draw_entity(420,  400,  170, 56, "HOSPITALS")
    e_requests  = draw_entity(1300, 400,  190, 56, "BLOOD_REQUESTS")
    e_issues    = draw_entity(2180, 400,  160, 56, "ISSUES")

    # =========================================================================
    # 2. RELATIONSHIPS WITH 1:N / M:N & SINGLE/DOUBLE LINES
    # =========================================================================

    # R1: DONORS (1, Partial) <MAKES> DONATIONS (N, Total)
    r_makes = draw_relationship(420, 1225, 130, 60, "MAKES")
    draw_connection_line((420, 1472), (420, 1255), is_total=False, label="1", label_pos=(24, 0))
    draw_connection_line((420, 1195), (420, 978),  is_total=True,  label="N", label_pos=(24, 0))

    # R2: DONORS (N, Total) <DONOR_BG> BLOOD_GROUPS (1, Partial)
    r_dbg = draw_relationship(860, 1500, 140, 60, "DONOR_BG")
    draw_connection_line((500, 1500), (790, 1500),   is_total=True,  label="N", label_pos=(0, 16))
    draw_connection_line((930, 1500), (1210, 1500),  is_total=False, label="1", label_pos=(0, 16))

    # R3: DONATIONS (1, Partial) <YIELDS> BLOOD_UNITS (1, Partial)
    r_yields = draw_relationship(860, 950, 130, 60, "YIELDS")
    draw_connection_line((505, 950), (795, 950),   is_total=False, label="1", label_pos=(0, 16))
    draw_connection_line((925, 950), (1210, 950),  is_total=False, label="1", label_pos=(0, 16))

    # R4: BLOOD_GROUPS (1, Partial) <CLASSIFIES> BLOOD_UNITS (N, Total)
    # Connected straight down between Center columns
    r_class = draw_relationship(1300, 1225, 140, 60, "CLASSIFIES")
    draw_connection_line((1300, 1472), (1300, 1255), is_total=False, label="1", label_pos=(26, 0))
    # Double line enters TOP of BLOOD_UNITS at (1300, 978) - NO ATTRIBUTE IN WAY!
    draw_connection_line((1300, 1195), (1300, 978),  is_total=True,  label="N", label_pos=(26, 0))

    # R5: BLOOD_GROUPS (1, Partial) <REQUESTS_BG> BLOOD_REQUESTS (N, Total)
    # Routed cleanly through right-side corridor at X=1720, completely separate from any other lines!
    r_req_bg = draw_relationship(1720, 1080, 150, 60, "REQUESTS_BG")
    # From BG (1390, 1500) -> (1720, 1500) -> (1720, 1110)
    draw_orthogonal_connection([(1390, 1500), (1720, 1500), (1720, 1110)], is_total=False, label="1", label_idx=0, label_pos=(0, 16))
    # From Diamond (1720, 1050) -> (1720, 425) -> BLOOD_REQUESTS (1395, 425)
    # Enters BLOOD_REQUESTS at Y=425 (top-right face), separated from FULFILLED_BY
    draw_orthogonal_connection([(1720, 1050), (1720, 425), (1395, 425)], is_total=True, label="N", label_idx=1, label_pos=(0, 16))

    # R6: HOSPITALS (1, Partial) <RAISES> BLOOD_REQUESTS (N, Total)
    r_raises = draw_relationship(860, 400, 130, 60, "RAISES")
    draw_connection_line((505, 400), (795, 400),   is_total=False, label="1", label_pos=(0, 16))
    draw_connection_line((925, 400), (1205, 400),  is_total=True,  label="N", label_pos=(0, 16))

    # R7: BLOOD_REQUESTS (1, Partial) <FULFILLED_BY> ISSUES (1, Total)
    # Enters BLOOD_REQUESTS at (1395, 385) (lower-right face), perfectly separated from REQUESTS_BG
    r_fulfills = draw_relationship(1760, 385, 150, 60, "FULFILLED_BY")
    draw_connection_line((1395, 385), (1685, 385), is_total=False, label="1", label_pos=(0, 16))
    draw_connection_line((1835, 385), (2100, 385), is_total=True,  label="1", label_pos=(0, 16))

    # R8: BLOOD_UNITS (1, Partial) <DISPENSED_IN> ISSUES (1, Total)
    # Routed orthogonally through clean quadrant corridor at Y=680
    # From BLOOD_UNITS bottom-right corner (1390, 930) -> (1880, 930) -> (1880, 710)
    r_disp = draw_relationship(1880, 680, 150, 60, "DISPENSED_IN")
    draw_orthogonal_connection([(1390, 930), (1880, 930), (1880, 710)], is_total=False, label="1", label_idx=0, label_pos=(0, 16))
    # From Diamond (1880, 650) -> (1880, 428) -> ISSUES (2100, 428)
    draw_orthogonal_connection([(1880, 650), (1880, 428), (2100, 428)], is_total=True, label="1", label_idx=1, label_pos=(0, 16))

    # R9: STAFF (1, Partial) <DISPATCHED_BY> ISSUES (N, Total)
    # Placed on vertical corridor between STAFF and ISSUES at X=2180
    r_disp_by = draw_relationship(2180, 950, 150, 60, "DISPATCHED_BY")
    draw_connection_line((2180, 1472), (2180, 980), is_total=False, label="1", label_pos=(26, 0))
    draw_connection_line((2180, 920),  (2180, 428), is_total=True,  label="N", label_pos=(26, 0))

    # =========================================================================
    # 3. ATTRIBUTE OVALS (Clear of all relationship paths!)
    # =========================================================================

    # --- DONORS (420, 1500) Attributes ---
    donor_attrs = [
        ((110, 1690), (105, 42), "donor_id", True),
        ((250, 1720), (95,  40), "name", False),
        ((380, 1730), (100, 40), "email", False),
        ((510, 1710), (105, 40), "password", False),
        ((100, 1610), (85,  38), "role", False),
        ((90,  1530), (80,  38), "age", False),
        ((90,  1450), (85,  38), "gender", False),
        ((100, 1370), (90,  38), "phone", False),
        ((220, 1360), (95,  38), "address", False),
        ((350, 1350), (145, 42), "last_donation_date", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in donor_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (420, 1500))

    # --- BLOOD_GROUPS (1300, 1500) Attributes ---
    # Placed above entity (Y: 1660)
    bg_attrs = [
        ((1220, 1660), (130, 42), "blood_group_id", True),
        ((1380, 1660), (110, 40), "group_name", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in bg_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (1300, 1500))

    # --- STAFF (2180, 1500) Attributes ---
    staff_attrs = [
        ((2060, 1700), (100, 42), "staff_id", True),
        ((2190, 1720), (90,  40), "name", False),
        ((2320, 1710), (90,  40), "role", False),
        ((2460, 1610), (90,  38), "phone", False),
        ((2470, 1520), (90,  38), "email", False),
        ((2450, 1430), (100, 38), "password", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in staff_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (2180, 1500))

    # --- DONATIONS (420, 950) Attributes ---
    donation_attrs = [
        ((120, 1050), (115, 42), "donation_id", True),
        ((110, 970),  (120, 40), "donation_date", False),
        ((120, 890),  (95,  38), "quantity", False),
        ((230, 840),  (135, 40), "screening_status", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in donation_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (420, 950))

    # --- BLOOD_UNITS (1300, 950) Attributes ---
    # COMPLETELY MOVED AWAY FROM TOP CENTER to avoid CLASSIFIES line!
    # Placed on upper-left diagonal, lower-left, and bottom-right
    unit_attrs = [
        ((1120, 1050), (105, 42), "unit_id", True),
        ((1120, 960),  (120, 40), "collection_date", False),
        ((1120, 870),  (110, 40), "expiry_date", False),
        ((1250, 840),  (95,  38), "status", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in unit_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (1300, 950))

    # --- HOSPITALS (420, 400) Attributes ---
    hosp_attrs = [
        ((120, 510), (115, 42), "hospital_id", True),
        ((240, 540), (90,  40), "name", False),
        ((360, 540), (95,  40), "address", False),
        ((100, 410), (95,  38), "contact", False),
        ((100, 330), (90,  38), "email", False),
        ((100, 250), (90,  38), "password", False),
        ((230, 230), (85,  38), "role", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in hosp_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (420, 400))

    # --- BLOOD_REQUESTS (1300, 400) Attributes ---
    # Moved strictly below BLOOD_REQUESTS so none sit above or to right!
    req_attrs = [
        ((1080, 260), (115, 42), "request_id", True),
        ((1220, 235), (140, 40), "quantity_required", False),
        ((1380, 235), (115, 40), "request_date", False),
        ((1510, 260), (95,  38), "urgency", False),
        ((1150, 510), (95,  38), "status", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in req_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (1300, 400))

    # --- ISSUES (2180, 400) Attributes ---
    issues_attrs = [
        ((2100, 260), (105, 42), "issue_id", True),
        ((2260, 250), (110, 40), "issue_date", False),
    ]
    for (ax_x, ax_y), (aw, ah), name, is_pk in issues_attrs:
        draw_attribute(ax_x, ax_y, aw, ah, name, is_pk)
        draw_connection_line((ax_x, ax_y), (2180, 400))

    # -------------------------------------------------------------------------
    # Save High Res PNG and Vector SVG
    # -------------------------------------------------------------------------
    output_png = os.path.join(os.getcwd(), "docs", "blood_bank_er_diagram.png")
    output_svg = os.path.join(os.getcwd(), "docs", "blood_bank_er_diagram.svg")
    plt.tight_layout()
    plt.savefig(output_png, format='png', bbox_inches='tight', dpi=300)
    plt.savefig(output_svg, format='svg', bbox_inches='tight')
    plt.close()
    print(f"Classical ER diagram generated: {output_png}")

if __name__ == "__main__":
    draw_er_diagram()
