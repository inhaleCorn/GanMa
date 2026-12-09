"""Deterministic Singapore benefits eligibility engine for GovBenefits, MediHealth, and CHAS."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import os
from typing import Any

from app.i18n import localize_benefits

# Official pages for each scheme, shown as "Open official website" in the
# "how to claim" screen. Only .gov.sg / chas.sg sites, so seniors can trust them.
OFFICIAL_LINKS: dict[str, str] = {
    "chas": "https://www.chas.sg",
    "cpf-life": "https://www.cpf.gov.sg/member/retirement-income",
    "cdc-vouchers": "https://go.gov.sg/cdcv",
    "govbenefits": "https://www.govbenefits.gov.sg",
    "pioneer": "https://www.moh.gov.sg/managing-expenses/schemes-and-subsidies/pioneer-generation-package",
    "merdeka": "https://www.moh.gov.sg/managing-expenses/schemes-and-subsidies/merdeka-generation-package",
    "majulah": "https://www.govbenefits.gov.sg/government-benefits-schemes/majulah-package/",
    "healthier-sg": "https://go.gov.sg/healthiersg",
    "medishield-life": "https://www.cpf.gov.sg/member/healthcare-financing/medishield-life",
    "silver-support": "https://www.cpf.gov.sg/member/retirement-income/government-support/silver-support-scheme",
}

# Silver Support Scheme quarterly payout (lower / higher household income band).
SILVER_SUPPORT_QUARTERLY: list[tuple[tuple[str, ...], int, int]] = [
    (("1-room", "2-room"), 540, 1080),
    (("3-room",), 430, 860),
    (("4-room",), 325, 650),
    (("5-room", "executive"), 215, 430),
]


def _next_annual_date(month: int, day: int, ref: date) -> str:
    candidate = date(ref.year, month, day)
    if candidate < ref:
        candidate = date(ref.year + 1, month, day)
    return candidate.strftime("%d %b %Y").lstrip("0")


def _next_month_year(month: int, ref: date) -> str:
    year = ref.year if ref.month <= month else ref.year + 1
    return date(year, month, 1).strftime("%b %Y")


def evaluate_benefits(
    profile: dict[str, Any],
    language: str = "en",
    ref_date: date | None = None,
) -> dict[str, Any]:
    """Compute eligible Singapore schemes across GovBenefits, MediHealth, and CHAS."""
    today = ref_date or datetime.now().date()
    next_year = today.year + 1
    preferred_clinic = (
        str(
            profile.get("preferred_clinic")
            or profile.get("clinic")
            or os.getenv("GANMA_DEFAULT_CLINIC", "Toa Payoh Polyclinic")
        ).strip()
        or "Toa Payoh Polyclinic"
    )
    next_checkup_due = (
        str(profile.get("next_checkup_date") or "").strip()
        or (today + timedelta(days=38)).strftime("%d %b %Y").lstrip("0")
    )

    age = _safe_int(profile.get("age"), 70)
    tier_raw = str(profile.get("tier", "")).lower()
    home_raw = str(profile.get("home", "")).lower()
    health_list = [str(h).lower() for h in (profile.get("health") or [])]

    is_pioneer = "pioneer" in tier_raw or age >= 77
    is_merdeka = (not is_pioneer) and ("merdeka" in tier_raw or 67 <= age < 77)
    is_small_flat = any(k in home_raw for k in ("1-room", "2-room", "3-room", "4-room", "hdb"))
    lives_in_hdb = ("hdb" in home_raw or "room" in home_raw or "executive" in home_raw) and not any(
        k in home_raw for k in ("condo", "private", "landed")
    )
    has_chronic = any(
        any(k in h for k in ("cholesterol", "blood pressure", "diabetes", "chronic", "hypertension", "heart"))
        for h in health_list
    )

    # --- CHAS tier ---
    if is_pioneer:
        chas_tier = "CHAS Pioneer Generation"
        chas_subsidy = "Up to $28.50–$50 off GP visits, up to $540/yr chronic care, plus dental subsidies"
        chas_color = "pioneer"
    elif is_merdeka:
        chas_tier = "CHAS Merdeka Generation"
        chas_subsidy = "Up to $23.50–$50 off GP visits, up to $520/yr chronic care, plus dental subsidies"
        chas_color = "merdeka"
    elif is_small_flat:
        chas_tier = "CHAS Blue"
        chas_subsidy = "Up to $18.50–$50 off GP visits, up to $500/yr chronic care, plus dental subsidies"
        chas_color = "blue"
    else:
        chas_tier = "CHAS Green / Orange"
        chas_subsidy = "Chronic care subsidies up to $300–$400/yr at CHAS GP clinics"
        chas_color = "green"

    chas_items: list[dict[str, Any]] = [
        {
            "id": "chas-card",
            "kind": "card",
            "category": "chas",
            "title": chas_tier,
            "subtitle": "GP & dental clinic subsidies",
            "eligible": True,
            "status_badge": "Eligible Now",
            "amount": chas_subsidy,
            "date_label": "Valid until",
            "date_value": f"31 Dec {next_year}",
            "rank_score": 96,
            "hotline": "1800 275 2427",
            "link": OFFICIAL_LINKS["chas"],
            "how_to_claim": [
                "Show your NRIC or CHAS card on your phone at any CHAS clinic or dental clinic.",
                "The clinic automatically deducts your CHAS subsidy from your bill.",
                "If you need a replacement card, call CHAS at 1800 275 2427.",
            ],
            "suggested_todo": {
                "title": "Check CHAS clinic subsidy at next GP visit",
                "due_date": "Next clinic visit",
                "where": "Nearest CHAS GP clinic",
            },
        },
        {
            "id": "chas-dental",
            "kind": "action",
            "category": "chas",
            "title": "CHAS Dental & Screening Subsidy",
            "subtitle": "Polishing, scaling, dentures & crowns",
            "eligible": is_pioneer or is_merdeka or is_small_flat,
            "status_badge": "Eligible Now" if (is_pioneer or is_merdeka or is_small_flat) else "Check Tier",
            "amount": "Up to $256.50 per dental procedure",
            "date_label": "Status",
            "date_value": "Active",
            "rank_score": 78,
            "hotline": "1800 275 2427",
            "link": OFFICIAL_LINKS["chas"],
            "how_to_claim": [
                "Visit a dental clinic displaying the CHAS sticker.",
                "Present your NRIC and CHAS / Pioneer / Merdeka card before payment.",
            ],
            "suggested_todo": {
                "title": "Book yearly CHAS dental check-up",
                "due_date": "This month",
                "where": "CHAS Dental Clinic",
            },
        },
    ]

    # --- GovBenefits ---
    gst_amount = "$450" if is_small_flat else "$250"
    ap_senior_bonus = "$300" if (age >= 55 and is_small_flat) else ("$200" if age >= 55 else "$0")
    gov_items: list[dict[str, Any]] = [
        {
            "id": "cpf-life",
            "kind": "auto",
            "category": "govbenefits",
            "title": "CPF LIFE Monthly Payout",
            "subtitle": "Lifelong monthly retirement income",
            "eligible": age >= 65,
            "status_badge": "Auto-Paid" if age >= 65 else "Starts at 65",
            "amount": "$500 / month" if age >= 65 else "Available from age 65",
            "date_label": "Next payout",
            "date_value": _next_annual_date(1, 1, today) if age >= 65 else f"Age 65 ({max(0, 65 - age)} yrs)",
            "rank_score": 99 if age >= 65 else 40,
            "hotline": "1800 227 1188",
            "link": OFFICIAL_LINKS["cpf-life"],
            "auto_note": "Paid into your bank account automatically",
            "how_to_claim": [
                "CPF LIFE pays directly into your PayNow-NRIC or linked bank account each month.",
                "To update your bank account or check payout dates, call CPF Board at 1800 227 1188.",
            ],
        },
        {
            "id": "cdc-vouchers",
            "kind": "action",
            "category": "govbenefits",
            "title": "CDC Vouchers",
            "subtitle": "For heartland hawkers, shops & supermarkets",
            "eligible": True,
            "status_badge": "Eligible Now",
            "amount": "$300",
            "date_label": "Claim from",
            "date_value": _next_annual_date(1, 3, today),
            "rank_score": 94,
            "hotline": "6225 5322",
            "link": OFFICIAL_LINKS["cdc-vouchers"],
            "how_to_claim": [
                "Go to go.gov.sg/cdcv and log in using Singpass (one member per household).",
                "Show the voucher QR code at participating hawker stalls, heartland shops, or supermarkets.",
                "Prefer paper vouchers? Bring your NRIC to your nearest Community Club for help.",
            ],
            "suggested_todo": {
                "title": "Claim $300 CDC Vouchers via Singpass or CC",
                "due_date": _next_annual_date(1, 3, today),
                "where": "go.gov.sg/cdcv or Community Club",
            },
        },
        {
            "id": "gst-voucher",
            "kind": "auto",
            "category": "govbenefits",
            "title": "GST Voucher – Cash",
            "subtitle": "Annual cost-of-living cash payout",
            "eligible": age >= 21,
            "status_badge": "Auto-Paid",
            "amount": gst_amount,
            "date_label": "Paid on",
            "date_value": _next_annual_date(8, 1, today),
            "rank_score": 91,
            "hotline": "1800 2222 888",
            "link": OFFICIAL_LINKS["govbenefits"],
            "auto_note": "Paid into your bank account automatically",
            "how_to_claim": [
                "Link your NRIC to PayNow with your bank so payouts arrive automatically.",
                "Call GovBenefits at 1800 2222 888 if you need to check your payout status.",
            ],
        },
        {
            "id": "ap-seniors-bonus",
            "kind": "auto",
            "category": "govbenefits",
            "title": "Assurance Package Seniors' Bonus",
            "subtitle": "Extra cash support for lower-income seniors",
            "eligible": age >= 55,
            "status_badge": "Auto-Paid" if age >= 55 else "Age 55+",
            "amount": ap_senior_bonus if age >= 55 else "From age 55",
            "date_label": "Paid in",
            "date_value": _next_month_year(2, today) if age >= 55 else "When 55",
            "rank_score": 86 if age >= 55 else 30,
            "hotline": "1800 2222 888",
            "link": OFFICIAL_LINKS["govbenefits"],
            "auto_note": "Credited automatically via PayNow-NRIC",
            "how_to_claim": [
                "No application needed if you have signed up for GST Voucher before.",
                "Check status at govbenefits.gov.sg with Singpass or call 1800 2222 888.",
            ],
        },
    ]

    # --- Silver Support Scheme (65+, HDB flat; CPF/MOM check the rest) ---
    silver_low, silver_high = 0, 0
    for flat_types, low, high in SILVER_SUPPORT_QUARTERLY:
        if any(ft in home_raw for ft in flat_types):
            silver_low, silver_high = low, high
            break
    silver_may_qualify = age >= 65 and lives_in_hdb
    if silver_may_qualify and silver_high:
        silver_amount = f"${silver_low:,}–${silver_high:,} every 3 months"
    elif silver_may_qualify:
        silver_amount = "$215–$1,080 every 3 months, depending on flat type"
    else:
        silver_amount = "For seniors 65+ living in HDB flats"
    gov_items.append(
        {
            "id": "silver-support",
            "kind": "auto",
            "category": "govbenefits",
            "title": "Silver Support Scheme",
            "subtitle": "Extra cash every 3 months for seniors with less savings",
            "eligible": silver_may_qualify,
            "status_badge": "May qualify" if silver_may_qualify else ("Age 65+" if age < 65 else "HDB flats only"),
            "amount": silver_amount,
            "date_label": "Paid",
            "date_value": "every 3 months",
            "rank_score": 88 if silver_may_qualify else 20,
            "hotline": "1800 227 1188",
            "link": OFFICIAL_LINKS["silver-support"],
            "auto_note": "No need to apply. CPF checks you every year and sends a letter in December.",
            "how_to_claim": [
                "No need to apply. CPF checks all Singaporeans aged 65 and above every year.",
                "You may qualify if your total CPF contributions by age 55 were $140,000 or less, and your household income is $2,300 or less per person each month.",
                "If you qualify, money is paid into your bank account every 3 months.",
                "Check your letter in December, or call CPF at 1800 227 1188.",
            ],
        }
    )

    # --- MediHealth ---
    pg_or_mg_title = (
        "Pioneer Generation Package"
        if is_pioneer
        else ("Merdeka Generation Package" if is_merdeka else "Majulah Package (Earn & Save / MediSave)")
    )
    medi_items: list[dict[str, Any]] = [
        {
            "id": "pg-mg-package",
            "kind": "card" if (is_pioneer or is_merdeka) else "auto",
            "category": "medihealth",
            "title": pg_or_mg_title,
            "subtitle": "MediSave top-ups & MediShield Life subsidies",
            "eligible": is_pioneer or is_merdeka or age >= 50,
            "status_badge": "Eligible Now" if (is_pioneer or is_merdeka or age >= 50) else "Age 50+",
            "amount": "$400–$900/yr MediSave top-up + 40–60% MediShield Life subsidy"
            if is_pioneer
            else ("$200/yr MediSave top-up + outpatient subsidies" if is_merdeka else "MediSave Bonus up to $1,500"),
            "date_label": "MediSave top-up",
            "date_value": "Every Jul",
            "rank_score": 95 if (is_pioneer or is_merdeka) else 72,
            "hotline": "1800 2222 888",
            "link": OFFICIAL_LINKS["pioneer" if is_pioneer else ("merdeka" if is_merdeka else "majulah")],
            "auto_note": "Top-up credited straight into your CPF MediSave",
            "how_to_claim": [
                "Top-ups are deposited automatically into your MediSave account each year.",
                "Show your Pioneer / Merdeka card at polyclinics and specialist outpatient clinics for extra 50% / 25% off subsidised bills.",
            ],
        },
        {
            "id": "healthier-sg",
            "kind": "action",
            "category": "medihealth",
            "title": "Healthier SG (Chronic & Screenings)",
            "subtitle": "Free health plan & subsidised 3-highs medication",
            "eligible": age >= 40 or has_chronic,
            "status_badge": "Eligible Now" if (age >= 40 or has_chronic) else "Age 40+",
            "amount": "Free recommended screenings + Healthpoints ($20 value) + Polyclinic-rate chronic meds",
            "date_label": "Recommended",
            "date_value": "Every 6 months",
            "rank_score": 92 if has_chronic else 82,
            "hotline": "1800 650 6060",
            "link": OFFICIAL_LINKS["healthier-sg"],
            "how_to_claim": [
                "Enrol with your regular polyclinic or Healthier SG GP clinic via HealthHub or Community Club.",
                "Bring your NRIC and CHAS card for subsidised 3-highs (cholesterol, blood pressure, diabetes) medicines.",
            ],
            "suggested_todo": {
                "title": "Healthier SG 6-month chronic check-up",
                "due_date": next_checkup_due,
                "where": preferred_clinic,
            },
        },
        {
            "id": "medishield-life",
            "kind": "auto",
            "category": "medihealth",
            "title": "MediShield Life + CareShield Support",
            "subtitle": "Protection for hospitalisation & long-term care",
            "eligible": True,
            "status_badge": "Auto-Covered",
            "amount": "Up to 60% premium subsidy + Additional Premium Support if needed",
            "date_label": "Coverage",
            "date_value": "Lifelong",
            "rank_score": 84,
            "hotline": "1800 222 3399",
            "link": OFFICIAL_LINKS["medishield-life"],
            "auto_note": "Premiums payable via MediSave automatically",
            "how_to_claim": [
                "Hospital stays in Class B2/C wards are automatically claimed through MediShield Life.",
                "Need help paying premiums or applying for CareShield? Call AIC at 1800 650 6060.",
            ],
        },
    ]

    all_items = gov_items + medi_items + chas_items
    for item in all_items:
        # Keep the English to-do title so the page can tell a reminder was
        # already added, whichever language the to-do was created in.
        if isinstance(item.get("suggested_todo"), dict):
            item["suggested_todo"]["en_title"] = item["suggested_todo"]["title"]
    eligible_items = [item for item in all_items if item.get("eligible")]
    ranked = sorted(eligible_items, key=lambda x: x.get("rank_score", 0), reverse=True)

    # Cash paid straight to the senior this year (MediSave top-ups and clinic
    # discounts are not counted: they are not money in hand).
    cash_parts: list[dict[str, Any]] = []
    if age >= 65:
        cash_parts.append({"id": "cpf-life", "amount": "$500 × 12", "value": 500 * 12})
    cash_parts.append({"id": "cdc-vouchers", "amount": "$300", "value": 300})
    if age >= 21:
        cash_parts.append({"id": "gst-voucher", "amount": gst_amount, "value": int(gst_amount.lstrip("$"))})
    if age >= 55:
        cash_parts.append({"id": "ap-seniors-bonus", "amount": ap_senior_bonus, "value": int(ap_senior_bonus.lstrip("$"))})
    yearly_cash = sum(part["value"] for part in cash_parts)

    result = {
        "summary": {
            "eligible_count": len(eligible_items),
            "action_count": sum(1 for item in eligible_items if item.get("kind") == "action"),
            "yearly_cash": yearly_cash,
            "yearly_cash_label": f"${yearly_cash:,}",
            "cash_parts": cash_parts,
            "chas_tier": chas_tier,
            "chas_color": chas_color,
            "annual_payouts": f"CDC $300 + GSTV {gst_amount}" + (f" + Seniors' Bonus {ap_senior_bonus}" if age >= 55 else ""),
            "monthly_payout": "$500 / month (CPF LIFE)" if age >= 65 else "Starts at age 65",
        },
        "categories": {
            "govbenefits": gov_items,
            "medihealth": medi_items,
            "chas": chas_items,
        },
        "ranked": ranked,
    }
    return localize_benefits(result, language)


def _safe_int(val: Any, default: int) -> int:
    try:
        return int(val)
    except (TypeError, ValueError):
        return default