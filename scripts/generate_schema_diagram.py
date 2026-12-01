import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

def draw_schema_diagram():
    # Textbook-authentic style matching Elmasri & Navathe Fig 5.7 / Company Relational Schema
    # Dimensions: 22 x 14 inches, 300 DPI for generous corridor spacing
    fig, ax = plt.subplots(figsize=(22, 14), dpi=300)
    ax.set_xlim(0, 2200)
    ax.set_ylim(0, 1350)
    ax.axis('off')

    # Color Palette matching Elmasri & Navathe textbook schema style
    BORDER_COLOR = '#111827'
    TEXT_COLOR = '#111827'
    PK_CELL_BG = '#F1F5F9'    # Subtle gray fill for primary keys
    NORM_CELL_BG = '#FFFFFF'  # White for non-key attributes
    ARROW_COLOR = '#1E293B'

    # Title & Subtitle Header
    ax.text(1100, 1310, "REFERENTIAL INTEGRITY CONSTRAINTS DISPLAYED ON THE BLOOD BANK RELATIONAL SCHEMA",
            ha='center', va='center', fontsize=14, fontweight='bold', color=TEXT_COLOR)
    ax.text(1100, 1282, "Formal Relational Schema Representation with Underlined Primary Keys and Foreign Key Pointer Arcs (Elmasri & Navathe Notation)",
            ha='center', va='center', fontsize=10, fontstyle='italic', color='#475569')

    # Relations definition: (Name, Y-level, Attributes: [(name, is_pk)])
    # Vertical spacing: 125 units between tables
    relations = [
        {
            "name": "BLOOD_GROUPS",
            "y": 1180,
            "x": 60,
            "attrs": [("blood_group_id", True), ("group_name", False)]
        },
        {
            "name": "STAFF",
            "y": 1045,
            "x": 60,
            "attrs": [("staff_id", True), ("name", False), ("role", False), ("phone", False), ("email", False), ("password", False)]
        },
        {
            "name": "HOSPITALS",
            "y": 910,
            "x": 60,
            "attrs": [("hospital_id", True), ("name", False), ("address", False), ("contact", False), ("email", False), ("password", False), ("role", False)]
        },
        {
            "name": "DONORS",
            "y": 775,
            "x": 60,
            "attrs": [("donor_id", True), ("name", False), ("email", False), ("password", False), ("role", False),
                      ("age", False), ("gender", False), ("phone", False), ("address", False), ("blood_group_id", False), ("last_donation_date", False)]
        },
        {
            "name": "DONATIONS",
            "y": 640,
            "x": 60,
            "attrs": [("donation_id", True), ("donor_id", False), ("blood_group_id", False), ("donation_date", False), ("quantity", False), ("screening_status", False)]
        },
        {
            "name": "BLOOD_UNITS",
            "y": 505,
            "x": 60,
            "attrs": [("unit_id", True), ("donation_id", False), ("blood_group_id", False), ("collection_date", False), ("expiry_date", False), ("status", False)]
        },
        {
            "name": "BLOOD_REQUESTS",
            "y": 370,
            "x": 60,
            "attrs": [("request_id", True), ("hospital_id", False), ("blood_group_id", False), ("quantity_required", False), ("request_date", False), ("urgency", False), ("status", False)]
        },
        {
            "name": "ISSUES",
            "y": 235,
            "x": 60,
            "attrs": [("issue_id", True), ("request_id", False), ("unit_id", False), ("issued_by", False), ("issue_date", False)]
        }
    ]

    cell_h = 36
    font_sz = 9.0
    attr_coords = {}

    for rel in relations:
        y_top = rel["y"]
        y_mid = y_top - cell_h / 2
        y_bot = y_top - cell_h
        cur_x = rel["x"]

        # 1. Relation Name Label (bold, flush left above table)
        ax.text(cur_x, y_top + 15, rel["name"], fontsize=11, fontweight='bold', color=TEXT_COLOR, ha='left', va='bottom')

        # 2. Draw Table Attribute Cells
        for attr_name, is_pk in rel["attrs"]:
            # Compute width proportionally with padding
            attr_w = max(len(attr_name) * 8.6 + 22, 70)
            cell_bg = PK_CELL_BG if is_pk else NORM_CELL_BG

            # Cell rectangle
            rect = patches.Rectangle(
                (cur_x, y_bot), attr_w, cell_h,
                linewidth=1.2, edgecolor=BORDER_COLOR, facecolor=cell_bg, zorder=3
            )
            ax.add_patch(rect)

            # Cell text
            cx = cur_x + attr_w / 2
            t = ax.text(cx, y_mid, attr_name, ha='center', va='center', fontsize=font_sz, color=TEXT_COLOR, zorder=4)

            # Elmasri & Navathe standard: Underline Primary Key attributes
            if is_pk:
                t.set_fontweight('bold')
                txt_w = len(attr_name) * 5.8
                ax.plot([cx - txt_w / 2, cx + txt_w / 2], [y_mid - 8, y_mid - 8], color=BORDER_COLOR, linewidth=1.2, zorder=4)

            # Record coordinate for arrow routing
            attr_coords[(rel["name"], attr_name)] = {
                "cx": cx,
                "top": y_top,
                "bottom": y_bot,
                "w": attr_w
            }

            cur_x += attr_w

    # =========================================================================
    # ROUTING HELPERS FOR REFERENTIAL INTEGRITY ARROWS
    # =========================================================================

    # Helper A: Left-side or direct adjacent vertical step
    # For local relationships (e.g. adjacent table or nearby), routes down and then up into PK
    def draw_direct_fk_arrow(fk_rel, fk_attr, pk_rel, pk_attr, route_below_fk=-20, pk_entry_offset=-16, dst_x_offset=0):
        src = attr_coords[(fk_rel, fk_attr)]
        dst = attr_coords[(pk_rel, pk_attr)]

        src_x = src["cx"]
        src_bot = src["bottom"]
        dst_x = dst["cx"] + dst_x_offset
        dst_bot = dst["bottom"]

        mid_y = src_bot + route_below_fk
        entry_y = dst_bot + pk_entry_offset

        # Step 1: drop out of FK
        ax.plot([src_x, src_x], [src_bot, mid_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # Step 2: horizontal to dst_x
        ax.plot([src_x, dst_x], [mid_y, mid_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # Step 3: vertical up to entry_y
        ax.plot([dst_x, dst_x], [mid_y, entry_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # Step 4: point into bottom of PK
        ax.annotate(
            '',
            xy=(dst_x, dst_bot),
            xytext=(dst_x, entry_y),
            arrowprops=dict(
                arrowstyle='->',
                color=ARROW_COLOR,
                lw=1.2,
                mutation_scale=11
            ),
            zorder=6
        )

    # Helper B: Multi-step perimeter corridor routing (routed via right-side highway)
    # Each connection receives a UNIQUE corridor_x and UNIQUE route_below so no two lines share channels!
    def draw_corridor_fk_arrow(fk_rel, fk_attr, pk_rel, pk_attr, corridor_x, route_below_fk, pk_entry_y_offset=-18, dst_x_offset=0):
        src = attr_coords[(fk_rel, fk_attr)]
        dst = attr_coords[(pk_rel, pk_attr)]

        src_x = src["cx"]
        src_bot = src["bottom"]
        dst_x = dst["cx"] + dst_x_offset
        dst_bot = dst["bottom"]

        mid_y = src_bot + route_below_fk
        entry_y = dst_bot + pk_entry_y_offset

        # 1. Drop out from FK cell bottom
        ax.plot([src_x, src_x], [src_bot, mid_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # 2. Traverse right to designated corridor highway
        ax.plot([src_x, corridor_x], [mid_y, mid_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # 3. Traverse vertically along highway up to PK level
        ax.plot([corridor_x, corridor_x], [mid_y, entry_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # 4. Turn left into PK column
        ax.plot([corridor_x, dst_x], [entry_y, entry_y], color=ARROW_COLOR, linewidth=1.2, zorder=5)
        # 5. Point straight up into PK cell
        ax.annotate(
            '',
            xy=(dst_x, dst_bot),
            xytext=(dst_x, entry_y),
            arrowprops=dict(
                arrowstyle='->',
                color=ARROW_COLOR,
                lw=1.2,
                mutation_scale=11
            ),
            zorder=6
        )

    # =========================================================================
    # DRAW ALL 10 REFERENTIAL INTEGRITY ARROWS (ZERO OVERLAPPING PATHWAYS)
    # =========================================================================

    # 1. DONORS.blood_group_id -> BLOOD_GROUPS.blood_group_id
    # Corridor 1 (x=1840)
    draw_corridor_fk_arrow("DONORS", "blood_group_id", "BLOOD_GROUPS", "blood_group_id",
                           corridor_x=1840, route_below_fk=-16, pk_entry_y_offset=-16, dst_x_offset=-18)

    # 2. DONATIONS.donor_id -> DONORS.donor_id
    # Direct short vertical route between DONATIONS and DONORS
    draw_direct_fk_arrow("DONATIONS", "donor_id", "DONORS", "donor_id",
                          route_below_fk=-18, pk_entry_offset=-16, dst_x_offset=0)

    # 3. DONATIONS.blood_group_id -> BLOOD_GROUPS.blood_group_id
    # Corridor 2 (x=1890)
    draw_corridor_fk_arrow("DONATIONS", "blood_group_id", "BLOOD_GROUPS", "blood_group_id",
                           corridor_x=1890, route_below_fk=-28, pk_entry_y_offset=-24, dst_x_offset=-6)

    # 4. BLOOD_UNITS.donation_id -> DONATIONS.donation_id
    # Direct short vertical route between BLOOD_UNITS and DONATIONS
    draw_direct_fk_arrow("BLOOD_UNITS", "donation_id", "DONATIONS", "donation_id",
                          route_below_fk=-18, pk_entry_offset=-16, dst_x_offset=0)

    # 5. BLOOD_UNITS.blood_group_id -> BLOOD_GROUPS.blood_group_id
    # Corridor 3 (x=1940)
    draw_corridor_fk_arrow("BLOOD_UNITS", "blood_group_id", "BLOOD_GROUPS", "blood_group_id",
                           corridor_x=1940, route_below_fk=-28, pk_entry_y_offset=-32, dst_x_offset=6)

    # 6. BLOOD_REQUESTS.hospital_id -> HOSPITALS.hospital_id
    # Direct route upward between BLOOD_REQUESTS and HOSPITALS
    draw_direct_fk_arrow("BLOOD_REQUESTS", "hospital_id", "HOSPITALS", "hospital_id",
                          route_below_fk=-18, pk_entry_offset=-16, dst_x_offset=0)

    # 7. BLOOD_REQUESTS.blood_group_id -> BLOOD_GROUPS.blood_group_id
    # Corridor 4 (x=1990)
    draw_corridor_fk_arrow("BLOOD_REQUESTS", "blood_group_id", "BLOOD_GROUPS", "blood_group_id",
                           corridor_x=1990, route_below_fk=-30, pk_entry_y_offset=-40, dst_x_offset=18)

    # 8. ISSUES.request_id -> BLOOD_REQUESTS.request_id
    # Direct short vertical route between ISSUES and BLOOD_REQUESTS
    draw_direct_fk_arrow("ISSUES", "request_id", "BLOOD_REQUESTS", "request_id",
                          route_below_fk=-18, pk_entry_offset=-16, dst_x_offset=0)

    # 9. ISSUES.unit_id -> BLOOD_UNITS.unit_id
    # Corridor 5 (x=1740, inner corridor)
    draw_corridor_fk_arrow("ISSUES", "unit_id", "BLOOD_UNITS", "unit_id",
                           corridor_x=1740, route_below_fk=-28, pk_entry_y_offset=-16, dst_x_offset=0)

    # 10. ISSUES.issued_by -> STAFF.staff_id
    # Corridor 6 (x=1790)
    draw_corridor_fk_arrow("ISSUES", "issued_by", "STAFF", "staff_id",
                           corridor_x=1790, route_below_fk=-38, pk_entry_y_offset=-16, dst_x_offset=0)

    # -------------------------------------------------------------------------
    # Save High Res PNG and Vector SVG
    # -------------------------------------------------------------------------
    output_png = os.path.join(os.getcwd(), "docs", "blood_bank_schema_diagram.png")
    output_svg = os.path.join(os.getcwd(), "docs", "blood_bank_schema_diagram.svg")
    plt.tight_layout()
    plt.savefig(output_png, format='png', bbox_inches='tight', dpi=300)
    plt.savefig(output_svg, format='svg', bbox_inches='tight')
    plt.close()
    print(f"Relational Schema diagram successfully generated: {output_png}")

if __name__ == "__main__":
    draw_schema_diagram()
