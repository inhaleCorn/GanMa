"""Multilingual localization helpers (en, zh, ms, ta) for GanMa backend responses."""

from __future__ import annotations

import copy
import re
from typing import Any

SUPPORTED_LANGUAGES = ("en", "zh", "ms", "ta")


def normalize_lang(language: str | None) -> str:
    lang = (language or "en").strip().lower()
    return lang if lang in SUPPORTED_LANGUAGES else "en"


# Exact phrase translations for deterministic benefits, hotlines, and common labels.
PHRASE_MAP: dict[str, dict[str, str]] = {
    "zh": {
        "Eligible Now": "现在符合资格",
        "Check Tier": "查看等级",
        "Auto-Paid": "自动发放",
        "Auto-Covered": "自动保障",
        "Active": "有效",
        "Lifelong": "终身有效",
        "Soon": "近期",
        "Recently": "最近",
        "One-time": "一次性",
        "Every 6 months": "每6个月一次",
        "Every Jul": "每年7月",
        "Feb 2027": "2027年2月",
        "When 55": "满55岁时",
        "This month": "本月",
        "Next clinic visit": "下次看诊时",
        "Starts at 65": "65岁起开始",
        "Age 55+": "55岁及以上",
        "Age 50+": "50岁及以上",
        "Age 40+": "40岁及以上",
        "Valid until": "有效期至",
        "Status": "状态",
        "Next payout": "下次发放",
        "Claim from": "领取日期",
        "Paid on": "发放日期",
        "Paid in": "发放月份",
        "MediSave top-up": "保健储蓄填补",
        "Recommended": "建议频率",
        "Coverage": "保障期限",
        "CHAS Pioneer Generation": "CHAS 建国一代卡",
        "CHAS Merdeka Generation": "CHAS 立国一代卡",
        "CHAS Blue": "CHAS 蓝卡",
        "CHAS Green / Orange": "CHAS 绿卡 / 橙卡",
        "GP & dental clinic subsidies": "普通科及牙科诊所津贴",
        "Up to $28.50–$50 off GP visits, up to $540/yr chronic care, plus dental subsidies": "家庭诊所每次最高减 $28.50–$50，慢性病每年最高 $540，另加牙科津贴",
        "Up to $23.50–$50 off GP visits, up to $520/yr chronic care, plus dental subsidies": "家庭诊所每次最高减 $23.50–$50，慢性病每年最高 $520，另加牙科津贴",
        "Up to $18.50–$50 off GP visits, up to $500/yr chronic care, plus dental subsidies": "家庭诊所每次最高减 $18.50–$50，慢性病每年最高 $500，另加牙科津贴",
        "Chronic care subsidies up to $300–$400/yr at CHAS GP clinics": "CHAS家庭诊所慢性病每年最高 $300–$400 津贴",
        "Show your NRIC or CHAS card on your phone at any CHAS clinic or dental clinic.": "在任何CHAS诊所或牙科诊所出示身份证或手机上的CHAS卡。",
        "The clinic automatically deducts your CHAS subsidy from your bill.": "诊所会自动从您的账单中扣除CHAS津贴。",
        "If you need a replacement card, call CHAS at 1800 275 2427.": "如需补办卡，请致电 CHAS 热线 1800 275 2427。",
        "Check CHAS clinic subsidy at next GP visit": "下次看家庭医生时确认CHAS诊所津贴",
        "Nearest CHAS GP clinic": "附近的CHAS家庭诊所",
        "CHAS Dental & Screening Subsidy": "CHAS 牙科与检查津贴",
        "Polishing, scaling, dentures & crowns": "洗牙、抛光、假牙与牙冠津贴",
        "Up to $256.50 per dental procedure": "每项牙科治疗最高津贴 $256.50",
        "Visit a dental clinic displaying the CHAS sticker.": "前往贴有CHAS标志的牙科诊所。",
        "Present your NRIC and CHAS / Pioneer / Merdeka card before payment.": "付款前出示身份证及CHAS/建国/立国一代卡。",
        "Book yearly CHAS dental check-up": "预约每年一次的CHAS牙科检查",
        "CHAS Dental Clinic": "CHAS 牙科诊所",
        "CPF LIFE Monthly Payout": "CPF LIFE 终身入息",
        "Lifelong monthly retirement income": "终身每月退休入息",
        "$500 / month": "每月 $500",
        "$500 / month (CPF LIFE)": "每月 $500（CPF LIFE）",
        "Available from age 65": "满65岁起领取",
        "Paid into your bank account automatically": "自动汇入您的银行账户",
        "CPF LIFE pays directly into your PayNow-NRIC or linked bank account each month.": "CPF LIFE 每月会自动汇入您绑定的 PayNow-NRIC 或银行账户。",
        "To update your bank account or check payout dates, call CPF Board at 1800 227 1188.": "如需更换银行账户或查询发放日期，请致电公积金局 1800 227 1188。",
        "CDC Vouchers": "社理会邻里购物券（CDC）",
        "For heartland hawkers, shops & supermarkets": "可用于小贩中心、邻里商店及超市",
        "Go to go.gov.sg/cdcv and log in using Singpass (one member per household).": "前往 go.gov.sg/cdcv 并使用 Singpass 登录（每户由一位家人领取）。",
        "Show the voucher QR code at participating hawker stalls, heartland shops, or supermarkets.": "在参与计划的小贩摊位、邻里商店或超市出示购物券二维码。",
        "Prefer paper vouchers? Bring your NRIC to your nearest Community Club for help.": "想领纸本购物券？请携带身份证前往邻近民众俱乐部求助。",
        "Claim $300 CDC Vouchers via Singpass or CC": "通过 Singpass 或民众俱乐部领取 $300 CDC 购物券",
        "go.gov.sg/cdcv or Community Club": "go.gov.sg/cdcv 或民众俱乐部",
        "GST Voucher – Cash": "消费税补助券 — 现金",
        "Annual cost-of-living cash payout": "年度生活费现金补助",
        "Link your NRIC to PayNow with your bank so payouts arrive automatically.": "请将身份证号码绑定银行 PayNow，补助金便会自动到账。",
        "Call GovBenefits at 1800 2222 888 if you need to check your payout status.": "如需查询发放进度，请致电 GovBenefits 热线 1800 2222 888。",
        "Assurance Package Seniors' Bonus": "定心与援助配套 — 乐龄花红",
        "Extra cash support for lower-income seniors": "给予年长者的额外现金补助",
        "From age 55": "55岁起",
        "Credited automatically via PayNow-NRIC": "通过 PayNow-NRIC 自动入账",
        "No application needed if you have signed up for GST Voucher before.": "若您曾登记过消费税补助券，则无需再次申请。",
        "Check status at govbenefits.gov.sg with Singpass or call 1800 2222 888.": "可用 Singpass 登录 govbenefits.gov.sg 查询，或致电 1800 2222 888。",
        "Pioneer Generation Package": "建国一代配套",
        "Merdeka Generation Package": "立国一代配套",
        "Majulah Package (Earn & Save / MediSave)": "共同前进配套（保健储蓄花红）",
        "MediSave top-ups & MediShield Life subsidies": "保健储蓄填补与终身健保保费津贴",
        "$400–$900/yr MediSave top-up + 40–60% MediShield Life subsidy": "每年 $400–$900 保健储蓄填补 + 40–60% 终身健保津贴",
        "$200/yr MediSave top-up + outpatient subsidies": "每年 $200 保健储蓄填补 + 门诊津贴",
        "MediSave Bonus up to $1,500": "最高 $1,500 保健储蓄花红",
        "Top-up credited straight into your CPF MediSave": "填补金额直接存入您的公积金保健储蓄账户",
        "Top-ups are deposited automatically into your MediSave account each year.": "每年填补金额都会自动存入您的保健储蓄账户。",
        "Show your Pioneer / Merdeka card at polyclinics and specialist outpatient clinics for extra 50% / 25% off subsidised bills.": "在综合诊疗所和专科门诊出示建国/立国一代卡，可享额外 50% / 25% 折扣。",
        "Healthier SG (Chronic & Screenings)": "健康SG（慢性病与体检）",
        "Free health plan & subsidised 3-highs medication": "免费健康计划及“三高”药物津贴",
        "Free recommended screenings + Healthpoints ($20 value) + Polyclinic-rate chronic meds": "免费建议体检 + 健康积分（价值$20）+ 综合诊疗所同等药费",
        "Enrol with your regular polyclinic or Healthier SG GP clinic via HealthHub or Community Club.": "通过 HealthHub 或民众俱乐部向您的常去综合诊疗所或健康SG家庭诊所报名。",
        "Bring your NRIC and CHAS card for subsidised 3-highs (cholesterol, blood pressure, diabetes) medicines.": "携带身份证和CHAS卡领取享有津贴的“三高”（高胆固醇、高血压、糖尿病）药物。",
        "Healthier SG 6-month chronic check-up": "健康SG 每6个月慢性病复诊",
        "Toa Payoh Polyclinic": "大巴窑综合诊疗所",
        "MediShield Life + CareShield Support": "终身健保与终身护保支援",
        "Protection for hospitalisation & long-term care": "住院及长期护理保障",
        "Up to 60% premium subsidy + Additional Premium Support if needed": "保费最高津贴 60%，有需要时可申请额外保费援助",
        "Premiums payable via MediSave automatically": "保费可通过保健储蓄自动扣除",
        "Hospital stays in Class B2/C wards are automatically claimed through MediShield Life.": "入住 B2 或 C 级病房的费用将自动通过终身健保索赔。",
        "Need help paying premiums or applying for CareShield? Call AIC at 1800 650 6060.": "若缴付保费有困难或想申请终身护保，请致电 AIC 热线 1800 650 6060。",
        # Hotlines
        "Ambulance / Fire": "救护车 / 消防",
        "Police": "警察",
        "Non-emergency ambulance": "非紧急救护车",
        "Not urgent, but need a ride to hospital": "情况不紧急，但需要送往医院",
        "AIC & Silver Generation Office": "护联中心（AIC）与银发族办事处",
        "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.": "协助居家护理、疗养、乐龄中心及各项补助。提供英语、华语、马来语、淡米尔语服务。",
        "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm": "周一至周五 上午8:30–晚上8:30 · 周六 上午8:30–下午4:00",
        "CPF Board": "公积金局（CPF）",
        "CPF LIFE payouts": "CPF LIFE 终身入息查询",
        "CHAS": "社保援助计划（CHAS）",
        "CHAS card, clinic subsidies": "CHAS卡与诊所津贴",
        "GovBenefits": "政府补助热线（GovBenefits）",
        "GST Voucher, Pioneer Generation": "消费税补助券、建国一代配套",
        "Claiming and using vouchers": "购物券领取与使用说明",
        "ComCare": "社区关怀基金（ComCare）",
        "Short of money for daily needs": "日常开销面对困难时求助",
        "ScamShield Helpline": "反诈骗热线（ScamShield）",
        "Not sure if a call or message is a scam": "不确定电话或短信是不是诈骗",
        "Samaritans of Singapore": "新加坡援人协会（SOS）",
        "Feeling down and need to talk · 24 hours": "心情低落需要倾诉 · 24小时服务",
    },
    "ms": {
        "Eligible Now": "Layak Sekarang",
        "Check Tier": "Semak Tahap",
        "Auto-Paid": "Dibayar Automatik",
        "Auto-Covered": "Dilindungi Automatik",
        "Active": "Aktif",
        "Lifelong": "Seumur hidup",
        "Soon": "Tidak lama lagi",
        "Recently": "Baru-baru ini",
        "One-time": "Sekali sahaja",
        "Every 6 months": "Setiap 6 bulan",
        "Every Jul": "Setiap Julai",
        "Feb 2027": "Feb 2027",
        "When 55": "Umur 55 tahun",
        "This month": "Bulan ini",
        "Next clinic visit": "Lawatan klinik seterusnya",
        "Starts at 65": "Bermula umur 65",
        "Age 55+": "Umur 55+",
        "Age 50+": "Umur 50+",
        "Age 40+": "Umur 40+",
        "Valid until": "Sah sehingga",
        "Status": "Status",
        "Next payout": "Bayaran seterusnya",
        "Claim from": "Tuntut mulai",
        "Paid on": "Dibayar pada",
        "Paid in": "Dibayar pada",
        "MediSave top-up": "Tokokan MediSave",
        "Recommended": "Disyorkan",
        "Coverage": "Perlindungan",
        "CHAS Pioneer Generation": "CHAS Generasi Perintis",
        "CHAS Merdeka Generation": "CHAS Generasi Merdeka",
        "CHAS Blue": "CHAS Biru",
        "CHAS Green / Orange": "CHAS Hijau / Jingga",
        "GP & dental clinic subsidies": "Subsidi klinik GP & pergigian",
        "Up to $28.50–$50 off GP visits, up to $540/yr chronic care, plus dental subsidies": "Potongan sehingga $28.50–$50 di klinik GP, sehingga $540/thn penjagaan kronik, serta subsidi pergigian",
        "Up to $23.50–$50 off GP visits, up to $520/yr chronic care, plus dental subsidies": "Potongan sehingga $23.50–$50 di klinik GP, sehingga $520/thn penjagaan kronik, serta subsidi pergigian",
        "Up to $18.50–$50 off GP visits, up to $500/yr chronic care, plus dental subsidies": "Potongan sehingga $18.50–$50 di klinik GP, sehingga $500/thn penjagaan kronik, serta subsidi pergigian",
        "Chronic care subsidies up to $300–$400/yr at CHAS GP clinics": "Subsidi penjagaan kronik sehingga $300–$400/thn di klinik GP CHAS",
        "Show your NRIC or CHAS card on your phone at any CHAS clinic or dental clinic.": "Tunjukkan NRIC atau kad CHAS di telefon anda di mana-mana klinik atau klinik pergigian CHAS.",
        "The clinic automatically deducts your CHAS subsidy from your bill.": "Klinik akan menolak subsidi CHAS daripada bil anda secara automatik.",
        "If you need a replacement card, call CHAS at 1800 275 2427.": "Jika perlukan kad gantian, hubungi CHAS di 1800 275 2427.",
        "Check CHAS clinic subsidy at next GP visit": "Semak subsidi klinik CHAS pada lawatan GP seterusnya",
        "Nearest CHAS GP clinic": "Klinik GP CHAS terdekat",
        "CHAS Dental & Screening Subsidy": "Subsidi Pergigian & Saringan CHAS",
        "Polishing, scaling, dentures & crowns": "Pembersihan, penskaleran, gigi palsu & korona",
        "Up to $256.50 per dental procedure": "Sehingga $256.50 bagi setiap rawatan pergigian",
        "Visit a dental clinic displaying the CHAS sticker.": "Kunjungi klinik pergigian yang memaparkan pelekat CHAS.",
        "Present your NRIC and CHAS / Pioneer / Merdeka card before payment.": "Kemukakan NRIC dan kad CHAS / Perintis / Merdeka sebelum membuat bayaran.",
        "Book yearly CHAS dental check-up": "Tempah pemeriksaan pergigian tahunan CHAS",
        "CHAS Dental Clinic": "Klinik Pergigian CHAS",
        "CPF LIFE Monthly Payout": "Bayaran Bulanan CPF LIFE",
        "Lifelong monthly retirement income": "Pendapatan persaraan bulanan seumur hidup",
        "$500 / month": "$500 / bulan",
        "$500 / month (CPF LIFE)": "$500 / bulan (CPF LIFE)",
        "Available from age 65": "Tersedia mulai umur 65 tahun",
        "Paid into your bank account automatically": "Dibayar terus ke akaun bank anda secara automatik",
        "CPF LIFE pays directly into your PayNow-NRIC or linked bank account each month.": "CPF LIFE dibayar terus ke PayNow-NRIC atau akaun bank berdaftar anda setiap bulan.",
        "To update your bank account or check payout dates, call CPF Board at 1800 227 1188.": "Untuk kemas kini akaun bank atau semak tarikh bayaran, hubungi Lembaga CPF di 1800 227 1188.",
        "CDC Vouchers": "Baucar CDC",
        "For heartland hawkers, shops & supermarkets": "Untuk penjaja, kedai kejiranan & pasar raya",
        "Go to go.gov.sg/cdcv and log in using Singpass (one member per household).": "Layari go.gov.sg/cdcv dan log masuk menggunakan Singpass (seorang wakil setiap isi rumah).",
        "Show the voucher QR code at participating hawker stalls, heartland shops, or supermarkets.": "Tunjukkan kod QR baucar di gerai penjaja, kedai kejiranan atau pasar raya yang mengambil bahagian.",
        "Prefer paper vouchers? Bring your NRIC to your nearest Community Club for help.": "Mahu baucar kertas? Bawa NRIC ke Kelab Masyarakat (CC) terdekat untuk bantuan.",
        "Claim $300 CDC Vouchers via Singpass or CC": "Tuntut Baucar CDC $300 melalui Singpass atau CC",
        "go.gov.sg/cdcv or Community Club": "go.gov.sg/cdcv atau Kelab Masyarakat",
        "GST Voucher – Cash": "Baucar GST – Tunai",
        "Annual cost-of-living cash payout": "Bayaran tunai kos sara hidup tahunan",
        "Link your NRIC to PayNow with your bank so payouts arrive automatically.": "Pautkan NRIC anda dengan PayNow di bank supaya bayaran masuk secara automatik.",
        "Call GovBenefits at 1800 2222 888 if you need to check your payout status.": "Hubungi GovBenefits di 1800 2222 888 jika ingin menyemak status bayaran anda.",
        "Assurance Package Seniors' Bonus": "Bonus Warga Emas Pakej Jaminan",
        "Extra cash support for lower-income seniors": "Bantuan tunai tambahan untuk warga emas",
        "From age 55": "Mulai umur 55",
        "Credited automatically via PayNow-NRIC": "Dikreditkan secara automatik melalui PayNow-NRIC",
        "No application needed if you have signed up for GST Voucher before.": "Tiada permohonan diperlukan jika anda pernah mendaftar untuk Baucar GST sebelum ini.",
        "Check status at govbenefits.gov.sg with Singpass or call 1800 2222 888.": "Semak status di govbenefits.gov.sg dengan Singpass atau hubungi 1800 2222 888.",
        "Pioneer Generation Package": "Pakej Generasi Perintis",
        "Merdeka Generation Package": "Pakej Generasi Merdeka",
        "Majulah Package (Earn & Save / MediSave)": "Pakej Majulah (Bonus Simpanan / MediSave)",
        "MediSave top-ups & MediShield Life subsidies": "Tokokan MediSave & subsidi MediShield Hayat",
        "$400–$900/yr MediSave top-up + 40–60% MediShield Life subsidy": "Tokokan MediSave $400–$900/thn + subsidi MediShield Hayat 40–60%",
        "$200/yr MediSave top-up + outpatient subsidies": "Tokokan MediSave $200/thn + subsidi pesakit luar",
        "MediSave Bonus up to $1,500": "Bonus MediSave sehingga $1,500",
        "Top-up credited straight into your CPF MediSave": "Tokokan dimasukkan terus ke akaun MediSave CPF anda",
        "Top-ups are deposited automatically into your MediSave account each year.": "Tokokan dimasukkan secara automatik ke akaun MediSave anda setiap tahun.",
        "Show your Pioneer / Merdeka card at polyclinics and specialist outpatient clinics for extra 50% / 25% off subsidised bills.": "Tunjukkan kad Perintis / Merdeka anda di poliklinik dan klinik pakar untuk potongan tambahan 50% / 25%.",
        "Healthier SG (Chronic & Screenings)": "SG Lebih Sihat (Kronik & Saringan)",
        "Free health plan & subsidised 3-highs medication": "Pelan kesihatan percuma & ubat 3 serangkai bersubsidi",
        "Free recommended screenings + Healthpoints ($20 value) + Polyclinic-rate chronic meds": "Saringan percuma + mata Healthpoints (nilai $20) + ubat kronik pada kadar poliklinik",
        "Enrol with your regular polyclinic or Healthier SG GP clinic via HealthHub or Community Club.": "Daftar dengan poliklinik atau klinik GP SG Lebih Sihat pilihan anda melalui HealthHub atau CC.",
        "Bring your NRIC and CHAS card for subsidised 3-highs (cholesterol, blood pressure, diabetes) medicines.": "Bawa NRIC dan kad CHAS untuk mendapatkan ubat 3 serangkai (kolesterol, darah tinggi, kencing manis) bersubsidi.",
        "Healthier SG 6-month chronic check-up": "Pemeriksaan kronik 6 bulan SG Lebih Sihat",
        "Toa Payoh Polyclinic": "Poliklinik Toa Payoh",
        "MediShield Life + CareShield Support": "Sokongan MediShield Hayat + CareShield",
        "Protection for hospitalisation & long-term care": "Perlindungan kos hospital & penjagaan jangka panjang",
        "Up to 60% premium subsidy + Additional Premium Support if needed": "Subsidi premium sehingga 60% + Sokongan Premium Tambahan jika perlu",
        "Premiums payable via MediSave automatically": "Premium dibayar melalui MediSave secara automatik",
        "Hospital stays in Class B2/C wards are automatically claimed through MediShield Life.": "Rawatan di wad Kelas B2/C hospital dituntut secara automatik melalui MediShield Hayat.",
        "Need help paying premiums or applying for CareShield? Call AIC at 1800 650 6060.": "Perlukan bantuan membayar premium atau memohon CareShield? Hubungi AIC di 1800 650 6060.",
        # Hotlines
        "Ambulance / Fire": "Ambulans / Bomba",
        "Police": "Polis",
        "Non-emergency ambulance": "Ambulans bukan kecemasan",
        "Not urgent, but need a ride to hospital": "Tidak kecemasan, tetapi perlu ke hospital",
        "AIC & Silver Generation Office": "AIC & Pejabat Generasi Perak",
        "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.": "Bantuan penjagaan di rumah, kejururawatan, pusat warga emas & skim bantuan. Bahasa Inggeris, Cina, Melayu, Tamil.",
        "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm": "Isn–Jum 8.30 pagi–8.30 malam · Sab 8.30 pagi–4 petang",
        "CPF Board": "Lembaga CPF",
        "CPF LIFE payouts": "Bayaran CPF LIFE",
        "CHAS": "CHAS",
        "CHAS card, clinic subsidies": "Kad CHAS & subsidi klinik",
        "GovBenefits": "GovBenefits",
        "GST Voucher, Pioneer Generation": "Baucar GST & Generasi Perintis",
        "Claiming and using vouchers": "Cara menuntut & guna baucar",
        "ComCare": "ComCare",
        "Short of money for daily needs": "Kekurangan wang untuk keperluan harian",
        "ScamShield Helpline": "Talian ScamShield",
        "Not sure if a call or message is a scam": "Tidak pasti sama ada panggilan atau mesej itu penipuan",
        "Samaritans of Singapore": "Samaritans of Singapore (SOS)",
        "Feeling down and need to talk · 24 hours": "Berasa murung dan perlukan teman berbual · 24 jam",
    },
    "ta": {
        "Eligible Now": "இப்போது தகுதி உள்ளது",
        "Check Tier": "நிலையைப் பார்",
        "Auto-Paid": "தானாக செலுத்தப்படும்",
        "Auto-Covered": "தானியங்கி பாதுகாப்பு",
        "Active": "செயலில்",
        "Lifelong": "வாழ்நாள் முழுவதும்",
        "Soon": "விரைவில்",
        "Recently": "சமீபத்தில்",
        "One-time": "ஒரு முறை",
        "Every 6 months": "6 மாதங்களுக்கு ஒருமுறை",
        "Every Jul": "ஒவ்வொரு ஜூலை",
        "Feb 2027": "பிப் 2027",
        "When 55": "55 வயதில்",
        "This month": "இந்த மாதம்",
        "Next clinic visit": "அடுத்த கிளினிக் வருகை",
        "Starts at 65": "65 வயதில் தொடங்கும்",
        "Age 55+": "வயது 55+",
        "Age 50+": "வயது 50+",
        "Age 40+": "வயது 40+",
        "Valid until": "செல்லுபடியாகும் தேதி",
        "Status": "நிலை",
        "Next payout": "அடுத்த தொகை",
        "Claim from": "பெறும் தேதி",
        "Paid on": "வழங்கப்படும் தேதி",
        "Paid in": "வழங்கப்படும் மாதம்",
        "MediSave top-up": "MediSave நிரப்புதல்",
        "Recommended": "பரிந்துரைக்கப்பட்டது",
        "Coverage": "பாதுகாப்பு",
        "CHAS Pioneer Generation": "CHAS முன்னோடி தலைமுறை",
        "CHAS Merdeka Generation": "CHAS மெர்டேக்கா தலைமுறை",
        "CHAS Blue": "CHAS நீலம்",
        "CHAS Green / Orange": "CHAS பச்சை / ஆரஞ்சு",
        "GP & dental clinic subsidies": "பொது மருத்துவ & பல் மருத்துவ மானியம்",
        "Up to $28.50–$50 off GP visits, up to $540/yr chronic care, plus dental subsidies": "GP வருகைக்கு $28.50–$50 வரை தள்ளுபடி, நாட்பட்ட நோய்க்கு ஆண்டுக்கு $540 வரை மற்றும் பல் மானியம்",
        "Up to $23.50–$50 off GP visits, up to $520/yr chronic care, plus dental subsidies": "GP வருகைக்கு $23.50–$50 வரை தள்ளுபடி, நாட்பட்ட நோய்க்கு ஆண்டுக்கு $520 வரை மற்றும் பல் மானியம்",
        "Up to $18.50–$50 off GP visits, up to $500/yr chronic care, plus dental subsidies": "GP வருகைக்கு $18.50–$50 வரை தள்ளுபடி, நாட்பட்ட நோய்க்கு ஆண்டுக்கு $500 வரை மற்றும் பல் மானியம்",
        "Chronic care subsidies up to $300–$400/yr at CHAS GP clinics": "CHAS GP கிளினிக்குகளில் ஆண்டுக்கு $300–$400 வரை நாட்பட்ட நோய் மானியம்",
        "Show your NRIC or CHAS card on your phone at any CHAS clinic or dental clinic.": "எந்தவொரு CHAS மருத்துவமனை அல்லது பல் மருத்துவமனையிலும் உங்கள் NRIC அல்லது CHAS அட்டையைக் காட்டுங்கள்.",
        "The clinic automatically deducts your CHAS subsidy from your bill.": "மருத்துவமனை உங்கள் கட்டணத்திலிருந்து CHAS மானியத்தைத் தானாகக் கழிக்கும்.",
        "If you need a replacement card, call CHAS at 1800 275 2427.": "மாற்று அட்டை தேவைப்பட்டால் 1800 275 2427 என்ற CHAS எண்ணை அழைக்கவும்.",
        "Check CHAS clinic subsidy at next GP visit": "அடுத்த கிளினிக் வருகையில் CHAS மானியத்தை சரிபார்",
        "Nearest CHAS GP clinic": "அருகிலுள்ள CHAS GP கிளினிக்",
        "CHAS Dental & Screening Subsidy": "CHAS பல் & பரிசோதனை மானியம்",
        "Polishing, scaling, dentures & crowns": "பல் சுத்தம், செயற்கைப் பல் மற்றும் கிரீடம்",
        "Up to $256.50 per dental procedure": "ஒவ்வொரு பல் சிகிச்சைக்கும் $256.50 வரை",
        "Visit a dental clinic displaying the CHAS sticker.": "CHAS ஸ்டிக்கர் ஒட்டப்பட்டுள்ள பல் மருத்துவமனைக்குச் செல்லவும்.",
        "Present your NRIC and CHAS / Pioneer / Merdeka card before payment.": "கட்டணம் செலுத்தும் முன் NRIC மற்றும் CHAS / முன்னோடி / மெர்டேக்கா அட்டையைக் காட்டவும்.",
        "Book yearly CHAS dental check-up": "வருடாந்திர CHAS பல் பரிசோதனை பதிவு செய்",
        "CHAS Dental Clinic": "CHAS பல் மருத்துவமனை",
        "CPF LIFE Monthly Payout": "CPF LIFE மாதாந்திர தொகை",
        "Lifelong monthly retirement income": "வாழ்நாள் முழுவதும் மாதாந்திர ஓய்வூதியம்",
        "$500 / month": "மாதம் $500",
        "$500 / month (CPF LIFE)": "மாதம் $500 (CPF LIFE)",
        "Available from age 65": "65 வயது முதல் கிடைக்கும்",
        "Paid into your bank account automatically": "உங்கள் வங்கிக் கணக்கில் தானாகச் செலுத்தப்படும்",
        "CPF LIFE pays directly into your PayNow-NRIC or linked bank account each month.": "ஒவ்வொரு மாதமும் CPF LIFE உங்கள் PayNow-NRIC அல்லது வங்கிக் கணக்கில் நேரடியாகச் செலுத்தப்படும்.",
        "To update your bank account or check payout dates, call CPF Board at 1800 227 1188.": "வங்கிக் கணக்கை மாற்ற அல்லது தேதிகளைச் சரிபார்க்க CPF வாரியத்தை 1800 227 1188-ல் அழைக்கவும்.",
        "CDC Vouchers": "CDC வவுச்சர்கள்",
        "For heartland hawkers, shops & supermarkets": "உணவங்காடிகள், அக்கம்பக்க கடைகள் மற்றும் சூப்பர்மார்க்கெட்டுகளுக்கு",
        "Go to go.gov.sg/cdcv and log in using Singpass (one member per household).": "go.gov.sg/cdcv தளத்திற்குச் சென்று Singpass மூலம் உள்நுழையவும் (குடும்பத்திற்கு ஒருவர்).",
        "Show the voucher QR code at participating hawker stalls, heartland shops, or supermarkets.": "பங்கேற்கும் உணவங்காடிகள், கடைகள் அல்லது சூப்பர்மார்க்கெட்டுகளில் QR குறியீட்டைக் காட்டவும்.",
        "Prefer paper vouchers? Bring your NRIC to your nearest Community Club for help.": "காகித வவுச்சர் வேண்டுமா? உங்கள் NRIC-உடன் அருகிலுள்ள சமூக மன்றத்திற்குச் செல்லவும்.",
        "Claim $300 CDC Vouchers via Singpass or CC": "Singpass அல்லது சமூக மன்றம் மூலம் $300 CDC வவுச்சர்கள் பெறு",
        "go.gov.sg/cdcv or Community Club": "go.gov.sg/cdcv அல்லது சமூக மன்றம்",
        "GST Voucher – Cash": "GST வவுச்சர் – ரொக்கம்",
        "Annual cost-of-living cash payout": "வருடாந்திர வாழ்க்கைச் செலவு ரொக்க உதவி",
        "Link your NRIC to PayNow with your bank so payouts arrive automatically.": "தொகை தானாக வர உங்கள் NRIC-ஐ வங்கியின் PayNow-உடன் இணைக்கவும்.",
        "Call GovBenefits at 1800 2222 888 if you need to check your payout status.": "தொகை நிலையை அறிய GovBenefits-ஐ 1800 2222 888-ல் அழைக்கவும்.",
        "Assurance Package Seniors' Bonus": "உறுதித் தொகுப்பு மூத்தோர் போனஸ்",
        "Extra cash support for lower-income seniors": "மூத்த குடிமக்களுக்கான கூடுதல் ரொக்க உதவி",
        "From age 55": "55 வயது முதல்",
        "Credited automatically via PayNow-NRIC": "PayNow-NRIC மூலம் தானாக வரவு வைக்கப்படும்",
        "No application needed if you have signed up for GST Voucher before.": "முன்பு GST வவுச்சருக்குப் பதிவு செய்திருந்தால் தனியாக விண்ணப்பிக்கத் தேவையில்லை.",
        "Check status at govbenefits.gov.sg with Singpass or call 1800 2222 888.": "Singpass மூலம் govbenefits.gov.sg-ல் பார்க்கவும் அல்லது 1800 2222 888-ஐ அழைக்கவும்.",
        "Pioneer Generation Package": "முன்னோடி தலைமுறைத் தொகுப்பு",
        "Merdeka Generation Package": "மெர்டேக்கா தலைமுறைத் தொகுப்பு",
        "Majulah Package (Earn & Save / MediSave)": "மஜுலா தொகுப்பு (MediSave போனஸ்)",
        "MediSave top-ups & MediShield Life subsidies": "MediSave நிரப்புதல் & MediShield Life மானியம்",
        "$400–$900/yr MediSave top-up + 40–60% MediShield Life subsidy": "ஆண்டுக்கு $400–$900 MediSave நிரப்புதல் + 40–60% MediShield Life மானியம்",
        "$200/yr MediSave top-up + outpatient subsidies": "ஆண்டுக்கு $200 MediSave நிரப்புதல் + வெளிநோயாளி மானியம்",
        "MediSave Bonus up to $1,500": "$1,500 வரை MediSave போனஸ்",
        "Top-up credited straight into your CPF MediSave": "தொகை நேரடியாக உங்கள் CPF MediSave கணக்கில் சேர்க்கப்படும்",
        "Top-ups are deposited automatically into your MediSave account each year.": "ஒவ்வொரு ஆண்டும் உங்கள் MediSave கணக்கில் தானாகத் தொகை சேர்க்கப்படும்.",
        "Show your Pioneer / Merdeka card at polyclinics and specialist outpatient clinics for extra 50% / 25% off subsidised bills.": "பாலிகிளினிக்குகள் மற்றும் சிறப்பு கிளினிக்குகளில் முன்னோடி / மெர்டேக்கா அட்டையைக் காட்டி கூடுதல் 50% / 25% தள்ளுபடி பெறுங்கள்.",
        "Healthier SG (Chronic & Screenings)": "ஆரோக்கிய சிங்கப்பூர் (நாட்பட்ட நோய் & பரிசோதனை)",
        "Free health plan & subsidised 3-highs medication": "இலவச ஆரோக்கியத் திட்டம் & 3 உயர் நிலை மருந்து மானியம்",
        "Free recommended screenings + Healthpoints ($20 value) + Polyclinic-rate chronic meds": "இலவச பரிசோதனைகள் + ஹெல்த்பாயிண்ட்ஸ் ($20 மதிப்பு) + பாலிகிளினிக் கட்டணத்தில் மருந்துகள்",
        "Enrol with your regular polyclinic or Healthier SG GP clinic via HealthHub or Community Club.": "HealthHub அல்லது சமூக மன்றம் மூலம் உங்கள் பாலிகிளினிக் அல்லது Healthier SG கிளினிக்கில் பதிவு செய்யவும்.",
        "Bring your NRIC and CHAS card for subsidised 3-highs (cholesterol, blood pressure, diabetes) medicines.": "மானிய மருந்துகளுக்கு (கொலஸ்ட்ரால், இரத்த அழுத்தம், சர்க்கரை நோய்) NRIC மற்றும் CHAS அட்டையைக் கொண்டு வாருங்கள்.",
        "Healthier SG 6-month chronic check-up": "Healthier SG 6 மாத நாட்பட்ட நோய் பரிசோதனை",
        "Toa Payoh Polyclinic": "தோ பாயோ பாலிகிளினிக்",
        "MediShield Life + CareShield Support": "MediShield Life + CareShield உதவி",
        "Protection for hospitalisation & long-term care": "மருத்துவமனை & நீண்டகால பராமரிப்பு பாதுகாப்பு",
        "Up to 60% premium subsidy + Additional Premium Support if needed": "பிரீமியத்தில் 60% வரை மானியம் + தேவைப்பட்டால் கூடுதல் பிரீமியம் உதவி",
        "Premiums payable via MediSave automatically": "பிரீமியம் MediSave மூலம் தானாகச் செலுத்தப்படும்",
        "Hospital stays in Class B2/C wards are automatically claimed through MediShield Life.": "B2/C வகுப்பு வார்டு மருத்துவமனை கட்டணங்கள் MediShield Life மூலம் தானாகக் கோரப்படும்.",
        "Need help paying premiums or applying for CareShield? Call AIC at 1800 650 6060.": "பிரீமியம் செலுத்த அல்லது CareShield விண்ணப்பிக்க உதவி தேவையா? AIC-ஐ 1800 650 6060-ல் அழைக்கவும்.",
        # Hotlines
        "Ambulance / Fire": "ஆம்புலன்ஸ் / தீயணைப்பு",
        "Police": "காவல்துறை",
        "Non-emergency ambulance": "அவசரமில்லாத ஆம்புலன்ஸ்",
        "Not urgent, but need a ride to hospital": "அவசரமில்லை, ஆனால் மருத்துவமனைக்குச் செல்ல வேண்டும்",
        "AIC & Silver Generation Office": "AIC & மூத்தோர் தலைமுறை அலுவலகம்",
        "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.": "வீட்டுப் பராமரிப்பு, செவிலியர் உதவி, மூத்தோர் மையங்கள் மற்றும் திட்டங்களுக்கான உதவி. ஆங்கிலம், சீனம், மலாய், தமிழ்.",
        "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm": "திங்கள்–வெள்ளி காலை 8.30–இரவு 8.30 · சனி காலை 8.30–மாலை 4",
        "CPF Board": "CPF வாரியம்",
        "CPF LIFE payouts": "CPF LIFE தொகை விவரம்",
        "CHAS": "CHAS",
        "CHAS card, clinic subsidies": "CHAS அட்டை, கிளினிக் மானியம்",
        "GovBenefits": "GovBenefits",
        "GST Voucher, Pioneer Generation": "GST வவுச்சர், முன்னோடி தலைமுறை",
        "Claiming and using vouchers": "வவுச்சர் பெறுதல் & பயன்படுத்துதல்",
        "ComCare": "ComCare",
        "Short of money for daily needs": "தினசரி செலவுகளுக்குப் பண உதவி",
        "ScamShield Helpline": "ScamShield உதவி எண்",
        "Not sure if a call or message is a scam": "அழைப்பு அல்லது செய்தி மோசடியா எனச் சரிபார்க்க",
        "Samaritans of Singapore": "சிங்கப்பூர் சமாரிட்டன்ஸ் (SOS)",
        "Feeling down and need to talk · 24 hours": "மனவருத்தமாக இருந்தால் பேசலாம் · 24 மணி நேரம்",
    },
}

# Milestone 5: Silver Support Scheme and official-website wording.
_SILVER_SUPPORT_PHRASES: dict[str, dict[str, str]] = {
    "zh": {
        "Silver Support Scheme": "乐龄补助计划",
        "Extra cash every 3 months for seniors with less savings": "为储蓄较少的乐龄人士每3个月发放额外现金",
        "May qualify": "可能符合资格",
        "Age 65+": "65岁及以上",
        "HDB flats only": "仅限组屋居民",
        "For seniors 65+ living in HDB flats": "适用于住在组屋的65岁及以上乐龄人士",
        "$215–$1,080 every 3 months, depending on flat type": "每3个月$215–$1,080，视组屋类型而定",
        "Paid": "发放",
        "Every 3 months": "每3个月一次",
        "every 3 months": "每3个月一次",
        "No need to apply. CPF checks you every year and sends a letter in December.": "无需申请。公积金局每年自动评估，并在12月寄信通知。",
        "No need to apply. CPF checks all Singaporeans aged 65 and above every year.": "无需申请。公积金局每年自动评估所有65岁及以上的新加坡公民。",
        "You may qualify if your total CPF contributions by age 55 were $140,000 or less, and your household income is $2,300 or less per person each month.": "如果您55岁前的公积金总缴交额不超过$140,000，而且家庭人均月收入不超过$2,300，就可能符合资格。",
        "If you qualify, money is paid into your bank account every 3 months.": "符合资格的话，款项会每3个月存入您的银行户口。",
        "Check your letter in December, or call CPF at 1800 227 1188.": "请留意12月的信件，或拨打公积金局热线 1800 227 1188。",
    },
    "ms": {
        "Silver Support Scheme": "Skim Sokongan Perak",
        "Extra cash every 3 months for seniors with less savings": "Wang tunai tambahan setiap 3 bulan untuk warga emas yang kurang simpanan",
        "May qualify": "Mungkin layak",
        "Age 65+": "Umur 65+",
        "HDB flats only": "Flat HDB sahaja",
        "For seniors 65+ living in HDB flats": "Untuk warga emas 65+ yang tinggal di flat HDB",
        "$215–$1,080 every 3 months, depending on flat type": "$215–$1,080 setiap 3 bulan, bergantung pada jenis flat",
        "Paid": "Dibayar",
        "Every 3 months": "Setiap 3 bulan",
        "every 3 months": "Setiap 3 bulan",
        "No need to apply. CPF checks you every year and sends a letter in December.": "Tidak perlu memohon. CPF menyemak anda setiap tahun dan menghantar surat pada bulan Disember.",
        "No need to apply. CPF checks all Singaporeans aged 65 and above every year.": "Tidak perlu memohon. CPF menyemak semua rakyat Singapura berumur 65 tahun ke atas setiap tahun.",
        "You may qualify if your total CPF contributions by age 55 were $140,000 or less, and your household income is $2,300 or less per person each month.": "Anda mungkin layak jika jumlah caruman CPF anda sehingga umur 55 tahun ialah $140,000 atau kurang, dan pendapatan isi rumah anda $2,300 atau kurang seorang sebulan.",
        "If you qualify, money is paid into your bank account every 3 months.": "Jika layak, wang dibayar ke dalam akaun bank anda setiap 3 bulan.",
        "Check your letter in December, or call CPF at 1800 227 1188.": "Semak surat anda pada bulan Disember, atau hubungi CPF di 1800 227 1188.",
    },
    "ta": {
        "Silver Support Scheme": "சில்வர் சப்போர்ட் திட்டம்",
        "Extra cash every 3 months for seniors with less savings": "குறைந்த சேமிப்புள்ள மூத்தோருக்கு 3 மாதங்களுக்கு ஒருமுறை கூடுதல் பணம்",
        "May qualify": "தகுதி பெறலாம்",
        "Age 65+": "வயது 65+",
        "HDB flats only": "HDB வீடுகளுக்கு மட்டும்",
        "For seniors 65+ living in HDB flats": "HDB வீடுகளில் வசிக்கும் 65+ வயது மூத்தோருக்கு",
        "$215–$1,080 every 3 months, depending on flat type": "வீட்டு வகையைப் பொறுத்து 3 மாதங்களுக்கு ஒருமுறை $215–$1,080",
        "Paid": "வழங்கப்படும்",
        "Every 3 months": "3 மாதங்களுக்கு ஒருமுறை",
        "every 3 months": "3 மாதங்களுக்கு ஒருமுறை",
        "No need to apply. CPF checks you every year and sends a letter in December.": "விண்ணப்பிக்க தேவையில்லை. CPF ஒவ்வொரு ஆண்டும் தானாகச் சரிபார்த்து டிசம்பரில் கடிதம் அனுப்பும்.",
        "No need to apply. CPF checks all Singaporeans aged 65 and above every year.": "விண்ணப்பிக்க தேவையில்லை. 65 வயதுக்கு மேற்பட்ட அனைத்து சிங்கப்பூரர்களையும் CPF ஒவ்வொரு ஆண்டும் சரிபார்க்கிறது.",
        "You may qualify if your total CPF contributions by age 55 were $140,000 or less, and your household income is $2,300 or less per person each month.": "55 வயதுக்குள் உங்கள் மொத்த CPF பங்களிப்பு $140,000 அல்லது குறைவாகவும், குடும்ப வருமானம் ஒருவருக்கு மாதம் $2,300 அல்லது குறைவாகவும் இருந்தால் தகுதி பெறலாம்.",
        "If you qualify, money is paid into your bank account every 3 months.": "தகுதி இருந்தால், 3 மாதங்களுக்கு ஒருமுறை பணம் உங்கள் வங்கிக் கணக்கில் செலுத்தப்படும்.",
        "Check your letter in December, or call CPF at 1800 227 1188.": "டிசம்பரில் வரும் கடிதத்தைப் பாருங்கள், அல்லது CPF-ஐ 1800 227 1188 என்ற எண்ணில் அழையுங்கள்.",
    },
}
for _lang, _table in _SILVER_SUPPORT_PHRASES.items():
    PHRASE_MAP.setdefault(_lang, {}).update(_table)



def tr_phrase(text: str, language: str) -> str:
    lang = normalize_lang(language)
    if lang == "en" or not text:
        return text
    table = PHRASE_MAP.get(lang, {})
    if text in table:
        return table[text]
    # Handle dynamic Silver Support amount "$430–$860 every 3 months"
    m_q = re.match(r"^(\$[\d,]+–\$[\d,]+) every 3 months$", text)
    if m_q:
        amt = m_q.group(1)
        return {"zh": f"每3个月{amt}", "ms": f"{amt} setiap 3 bulan", "ta": f"3 மாதங்களுக்கு ஒருமுறை {amt}"}.get(lang, text)
    # Handle dynamic "Feb YYYY" date value
    m_feb = re.match(r"^Feb (\d{4})$", text)
    if m_feb:
        yr = m_feb.group(1)
        if lang == "zh":
            return f"{yr}年2月"
        return text
    # Handle dynamic "Age 65 (N yrs)" string
    m = re.match(r"^Age 65 \((\d+) yrs\)$", text)
    if m:
        yrs = m.group(1)
        if lang == "zh":
            return f"65岁（还有 {yrs} 年）"
        if lang == "ms":
            return f"Umur 65 ({yrs} thn lagi)"
        if lang == "ta":
            return f"வயது 65 ({yrs} ஆண்டு)"
    return text


def localize_benefits(evaluated: dict[str, Any], language: str) -> dict[str, Any]:
    lang = normalize_lang(language)
    if lang == "en":
        return evaluated

    out = copy.deepcopy(evaluated)
    summary = out.get("summary", {})
    if summary.get("chas_tier"):
        summary["chas_tier"] = tr_phrase(summary["chas_tier"], lang)
    if summary.get("monthly_payout"):
        summary["monthly_payout"] = tr_phrase(summary["monthly_payout"], lang)
    if summary.get("annual_payouts"):
        ap = summary["annual_payouts"]
        if lang == "zh":
            ap = ap.replace("CDC", "CDC购物券").replace("GSTV", "消费税券").replace("Seniors' Bonus", "乐龄花红")
        elif lang == "ms":
            ap = ap.replace("Seniors' Bonus", "Bonus Warga Emas")
        elif lang == "ta":
            ap = ap.replace("Seniors' Bonus", "மூத்தோர் போனஸ்")
        summary["annual_payouts"] = ap

    def _localize_item(item: dict[str, Any]) -> dict[str, Any]:
        for key in ("title", "subtitle", "status_badge", "amount", "date_label", "date_value", "auto_note"):
            if item.get(key):
                item[key] = tr_phrase(item[key], lang)
        if isinstance(item.get("how_to_claim"), list):
            item["how_to_claim"] = [tr_phrase(step, lang) for step in item["how_to_claim"]]
        if isinstance(item.get("suggested_todo"), dict):
            st = item["suggested_todo"]
            for key in ("title", "due_date", "where"):
                if st.get(key):
                    st[key] = tr_phrase(st[key], lang)
        return item

    for cat_key, items in out.get("categories", {}).items():
        out["categories"][cat_key] = [_localize_item(item) for item in items]
    out["ranked"] = [_localize_item(item) for item in out.get("ranked", [])]
    return out


def localize_hotlines(hotlines: dict[str, Any], language: str) -> dict[str, Any]:
    lang = normalize_lang(language)
    if lang == "en":
        return hotlines

    out = copy.deepcopy(hotlines)
    for item in out.get("emergency", []):
        if item.get("name"):
            item["name"] = tr_phrase(item["name"], lang)
    for key in ("non_emergency", "care_for_seniors"):
        block = out.get(key)
        if isinstance(block, dict):
            for f in ("name", "description", "hours"):
                if block.get(f):
                    block[f] = tr_phrase(block[f], lang)
    for group in ("my_benefits", "other_support"):
        for item in out.get(group, []):
            for f in ("name", "description"):
                if item.get(f):
                    item[f] = tr_phrase(item[f], lang)
    return out


SAMPLE_LETTER_TRANSLATIONS: dict[str, dict[str, dict[str, Any]]] = {
    "polyclinic": {
        "zh": {
            "label": "综合诊疗所复诊通知",
            "sender": "大巴窑综合诊疗所（NHG）",
            "dated": "2026年12月18日",
            "letter_type": "复诊预约通知",
            "in_short": "您的高胆固醇、高血压和糖尿病半年复诊预约在 2027年1月15日 上午9:30，地点是大巴窑综合诊疗所。",
            "steps": [
                "抽血前一天晚上 10:00 后开始禁食（不可吃东西或喝甜饮料，只能喝白开水）。",
                "2027年1月15日请携带身份证（NRIC）、建国一代卡/CHAS卡以及目前服用的药瓶。",
                "如需更改日期或时间，请致电 6355 3000。",
            ],
            "important": "请提前15分钟到2楼化验室柜台报到。禁食从 2027年1月14日晚上10:00 开始。",
            "scam_check": {
                "status": "safe",
                "label": "已核实官方信件",
                "note": "来自国立健保集团（NHG）综合诊疗所的正规复诊通知，没有可疑链接或索取银行密码。",
            },
            "key_info": [
                {"label": "时间", "value": "2027年1月15日 上午9:30"},
                {"label": "地点", "value": "大巴窑综合诊疗所 2楼化验室"},
                {"label": "联系电话", "value": "6355 3000"},
            ],
            "suggested_todo": {
                "title": "空腹抽血与“三高”复诊",
                "due_date": "2027年1月15日 上午9:30",
                "where": "大巴窑综合诊疗所",
                "frequency": "每6个月一次",
                "tags": ["高胆固醇", "高血压", "糖尿病"],
            },
        },
        "ms": {
            "label": "Surat Janji Temu Poliklinik",
            "sender": "Poliklinik Toa Payoh (NHG)",
            "dated": "18 Dis 2026",
            "letter_type": "Notis janji temu",
            "in_short": "Pemeriksaan 6 bulan anda untuk kolesterol tinggi, darah tinggi dan kencing manis dijadualkan pada 15 Jan 2027 jam 9:30 pagi di Poliklinik Toa Payoh.",
            "steps": [
                "Berpuasa (tiada makanan atau minuman manis, air kosong sahaja) mulai 10:00 malam sebelum hari ujian darah.",
                "Bawa NRIC, kad Generasi Perintis / CHAS, dan botol ubat semasa anda pada 15 Jan 2027.",
                "Hubungi 6355 3000 jika anda perlu menukar tarikh atau masa.",
            ],
            "important": "Tiba 15 minit lebih awal di Kaunter Makmal Tingkat 2. Puasa bermula jam 10:00 malam pada 14 Jan 2027.",
            "scam_check": {
                "status": "safe",
                "label": "Surat Rasmi Disahkan",
                "note": "Notis janji temu rasmi Poliklinik NHG. Tiada pautan mencurigakan atau permintaan kata laluan bank.",
            },
            "key_info": [
                {"label": "Bila", "value": "15 Jan 2027, 9:30 pagi"},
                {"label": "Di mana", "value": "Poliklinik Toa Payoh, Makmal Tingkat 2"},
                {"label": "Telefon", "value": "6355 3000"},
            ],
            "suggested_todo": {
                "title": "Ujian darah puasa & pemeriksaan 3 serangkai",
                "due_date": "15 Jan 2027, 9:30 pagi",
                "where": "Poliklinik Toa Payoh",
                "frequency": "Setiap 6 bulan",
                "tags": ["Kolesterol tinggi", "Darah tinggi", "Kencing manis"],
            },
        },
        "ta": {
            "label": "பாலிகிளினிக் பரிசோதனை கடிதம்",
            "sender": "தோ பாயோ பாலிகிளினிக் (NHG)",
            "dated": "18 டிசம் 2026",
            "letter_type": "மருத்துவ சந்திப்பு அறிவிப்பு",
            "in_short": "உங்கள் கொலஸ்ட்ரால், இரத்த அழுத்தம் மற்றும் சர்க்கரை நோய்க்கான 6 மாத பரிசோதனை 15 ஜன 2027 காலை 9:30 மணிக்கு தோ பாயோ பாலிகிளினிக்கில் உள்ளது.",
            "steps": [
                "இரத்தப் பரிசோதனைக்காக முந்தைய இரவு 10:00 மணி முதல் உண்ணாமல் இருக்கவும் (சாதாரண தண்ணீர் மட்டும் குடிக்கலாம்).",
                "15 ஜன 2027 அன்று உங்கள் NRIC, முன்னோடி தலைமுறை / CHAS அட்டை மற்றும் மருந்து பாட்டில்களைக் கொண்டு வாருங்கள்.",
                "தேதி அல்லது நேரத்தை மாற்ற வேண்டுமானால் 6355 3000 என்ற எண்ணை அழைக்கவும்.",
            ],
            "important": "2வது தள ஆய்வக கவுண்டருக்கு 15 நிமிடம் முன்னதாக வாருங்கள். 14 ஜன 2027 இரவு 10:00 மணிக்கு விரதம் தொடங்குகிறது.",
            "scam_check": {
                "status": "safe",
                "label": "உறுதிப்படுத்தப்பட்ட அதிகாரப்பூர்வ கடிதம்",
                "note": "அதிகாரப்பூர்வ NHG பாலிகிளினிக் அறிவிப்பு. சந்தேகத்திற்கிடமான இணைப்புகளோ வங்கி கடவுச்சொல் கோரிக்கையோ இல்லை.",
            },
            "key_info": [
                {"label": "எப்போது", "value": "15 ஜன 2027, காலை 9:30"},
                {"label": "எங்கே", "value": "தோ பாயோ பாலிகிளினிக், 2வது தளம்"},
                {"label": "தொடர்பு", "value": "6355 3000"},
            ],
            "suggested_todo": {
                "title": "வெறும் வயிற்று இரத்தப் பரிசோதனை & 3 உயர்நிலை சோதனை",
                "due_date": "15 Jan 2027, காலை 9:30",
                "where": "தோ பாயோ பாலிகிளினிக்",
                "frequency": "6 மாதங்களுக்கு ஒருமுறை",
                "tags": ["கொலஸ்ட்ரால்", "இரத்த அழுத்தம்", "சர்க்கரை நோய்"],
            },
        },
    },
    "bill": {
        "zh": {
            "label": "医院门诊账单",
            "sender": "陈笃生医院（TTSH）",
            "dated": "2026年12月20日",
            "letter_type": "医疗账单",
            "in_short": "扣除建国一代津贴后，您有一笔 $18.50 的门诊账单需要缴付。",
            "steps": [
                "确认建国一代津贴已扣除（原价 $74.00，您只需付 $18.50）。",
                "您可以通过 AXS 机器、账单上的 PayNow 二维码或到医院柜台付款。",
                "如果付款有困难，请致电陈笃生医院医务社工 6357 8222。",
            ],
            "important": "应付金额：$18.50。请在 2027年1月10日 前缴付。",
            "scam_check": {
                "status": "safe",
                "label": "已核实医院账单",
                "note": "账单列明您的身份证后四位及建国一代政府津贴扣减明细。",
            },
            "key_info": [
                {"label": "应付金额", "value": "$18.50"},
                {"label": "截止日期", "value": "2027年1月10日"},
                {"label": "联系电话", "value": "6357 8222"},
            ],
            "suggested_todo": {
                "title": "缴付陈笃生医院账单（$18.50）",
                "due_date": "2027年1月10日",
                "where": "AXS / PayNow / 陈笃生医院柜台",
                "frequency": "一次性",
                "tags": ["账单"],
            },
        },
        "ms": {
            "label": "Bil Klinik Hospital",
            "sender": "Hospital Tan Tock Seng",
            "dated": "20 Dis 2026",
            "letter_type": "Bil perubatan",
            "in_short": "Anda mempunyai bil klinik pesakit luar sebanyak $18.50 selepas subsidi Generasi Perintis anda.",
            "steps": [
                "Semak bahawa subsidi Generasi Perintis telah ditolak (bil asal $74.00, anda bayar $18.50).",
                "Anda boleh bayar di mesin AXS, melalui QR PayNow pada bil, atau di kaunter klinik.",
                "Jika menghadapi kesukaran membayar, hubungi Pekerja Sosial Perubatan TTSH di 6357 8222.",
            ],
            "important": "Jumlah perlu dibayar: $18.50. Sila bayar sebelum 10 Jan 2027.",
            "scam_check": {
                "status": "safe",
                "label": "Bil Hospital Disahkan",
                "note": "Memaparkan 4 aksara terakhir NRIC anda dan potongan subsidi Generasi Perintis.",
            },
            "key_info": [
                {"label": "Jumlah Perlu Dibayar", "value": "$18.50"},
                {"label": "Tarikh Akhir", "value": "10 Jan 2027"},
                {"label": "Telefon", "value": "6357 8222"},
            ],
            "suggested_todo": {
                "title": "Bayar bil Hospital Tan Tock Seng ($18.50)",
                "due_date": "10 Jan 2027",
                "where": "AXS / PayNow / Kaunter TTSH",
                "frequency": "Sekali sahaja",
                "tags": ["Bil"],
            },
        },
        "ta": {
            "label": "மருத்துவமனை கிளினிக் பில்",
            "sender": "டான் டோக் செங் மருத்துவமனை",
            "dated": "20 டிசம் 2026",
            "letter_type": "மருத்துவக் கட்டண பில்",
            "in_short": "உங்கள் முன்னோடி தலைமுறை மானியம் கழிக்கப்பட்ட பிறகு, $18.50 வெளிநோயாளி கட்டணம் செலுத்த வேண்டியுள்ளது.",
            "steps": [
                "முன்னோடி தலைமுறை மானியம் கழிக்கப்பட்டுள்ளதா எனச் சரிபார்க்கவும் (மொத்த பில் $74.00, நீங்கள் செலுத்த வேண்டியது $18.50).",
                "AXS இயந்திரம், பில்லில் உள்ள PayNow QR அல்லது கிளினிக் கவுண்டரில் செலுத்தலாம்.",
                "கட்டணம் செலுத்த சிரமம் இருந்தால் TTSH மருத்துவ சமூகப் பணியாளர்களை 6357 8222-ல் அழைக்கவும்.",
            ],
            "important": "செலுத்த வேண்டிய தொகை: $18.50. 10 ஜன 2027-க்குள் செலுத்தவும்.",
            "scam_check": {
                "status": "safe",
                "label": "உறுதிப்படுத்தப்பட்ட மருத்துவமனை பில்",
                "note": "உங்கள் NRIC கடைசி 4 எழுத்துகள் மற்றும் முன்னோடி தலைமுறை மானியக் கழிவு காட்டப்பட்டுள்ளது.",
            },
            "key_info": [
                {"label": "செலுத்த வேண்டிய தொகை", "value": "$18.50"},
                {"label": "கடைசி தேதி", "value": "10 ஜன 2027"},
                {"label": "தொடர்பு", "value": "6357 8222"},
            ],
            "suggested_todo": {
                "title": "டான் டோக் செங் மருத்துவமனை பில் ($18.50) செலுத்து",
                "due_date": "10 Jan 2027",
                "where": "AXS / PayNow / TTSH கவுண்டர்",
                "frequency": "ஒரு முறை",
                "tags": ["பில்"],
            },
        },
    },
    "benefit": {
        "zh": {
            "label": "CDC 邻里购物券通知",
            "sender": "人民协会 / GovBenefits",
            "dated": "2027年1月2日",
            "letter_type": "福利发放通知",
            "in_short": "您的家庭从 2027年1月3日 起可领取 $300 社理会邻里购物券，可在邻里商店、小贩和超市使用。",
            "steps": [
                "使用 Singpass 登录 go.gov.sg/cdcv 网上领取，或请家人帮忙。",
                "想要纸本购物券？请携带身份证到大巴窑中民众俱乐部请工作人员协助。",
                "切勿点击短信里的链接或提供银行密码/OTP——真正的CDC通知绝不会向您索取银行密码。",
            ],
            "important": "2027年1月3日起可领取。切勿向来电者透露 Singpass 或银行验证码（OTP）。",
            "scam_check": {
                "status": "safe",
                "label": "已核实政府福利通知",
                "note": "使用官方 go.gov.sg/cdcv 网址和 Singpass 登录，绝不会索取银行密码。",
            },
            "key_info": [
                {"label": "金额", "value": "$300 CDC 购物券"},
                {"label": "开始领取", "value": "2027年1月3日"},
                {"label": "领取方式", "value": "go.gov.sg/cdcv 或民众俱乐部"},
            ],
            "suggested_todo": {
                "title": "在网上或民众俱乐部领取 $300 CDC 购物券",
                "due_date": "2027年1月3日起",
                "where": "大巴窑中民众俱乐部 / go.gov.sg/cdcv",
                "frequency": "一次性",
                "tags": ["福利"],
            },
        },
        "ms": {
            "label": "Notis Baucar CDC",
            "sender": "Persatuan Rakyat / GovBenefits",
            "dated": "2 Jan 2027",
            "letter_type": "Notis manfaat",
            "in_short": "Isi rumah anda boleh menuntut Baucar CDC $300 mulai 3 Jan 2027 untuk kedai kejiranan, penjaja dan pasar raya.",
            "steps": [
                "Tuntut secara digital di go.gov.sg/cdcv dengan Singpass, atau minta bantuan ahli keluarga.",
                "Lebih suka baucar kertas? Bawa NRIC anda ke Kelab Masyarakat Toa Payoh Central untuk bantuan.",
                "Jangan sekali-kali klik pautan SMS yang meminta PIN bank atau OTP — mesej CDC sebenar tidak meminta kata laluan bank.",
            ],
            "important": "Tuntut mulai 3 Jan 2027. Jangan kongsi Singpass atau OTP bank dengan pemanggil.",
            "scam_check": {
                "status": "safe",
                "label": "Notis GovBenefits Disahkan",
                "note": "Menggunakan domain rasmi go.gov.sg/cdcv dan log masuk Singpass. Tidak pernah meminta PIN bank.",
            },
            "key_info": [
                {"label": "Jumlah", "value": "Baucar CDC $300"},
                {"label": "Tuntut Mulai", "value": "3 Jan 2027"},
                {"label": "Di mana", "value": "go.gov.sg/cdcv atau CC"},
            ],
            "suggested_todo": {
                "title": "Tuntut Baucar CDC $300 di CC atau dalam talian",
                "due_date": "Mulai 3 Jan 2027",
                "where": "CC Toa Payoh Central / go.gov.sg/cdcv",
                "frequency": "Sekali sahaja",
                "tags": ["Manfaat"],
            },
        },
        "ta": {
            "label": "CDC வவுச்சர் அறிவிப்பு",
            "sender": "மக்கள் கழகம் / GovBenefits",
            "dated": "2 ஜன 2027",
            "letter_type": "சலுகை அறிவிப்பு",
            "in_short": "உங்கள் குடும்பம் 3 ஜன 2027 முதல் கடைகள், உணவங்காடிகள் மற்றும் சூப்பர்மார்க்கெட்டுகளில் பயன்படுத்த $300 CDC வவுச்சர்களைப் பெறலாம்.",
            "steps": [
                "go.gov.sg/cdcv இணையதளத்தில் Singpass மூலம் பெறவும், அல்லது குடும்ப உறுப்பினரின் உதவியை நாடவும்.",
                "காகித வவுச்சர் வேண்டுமா? உதவிக்கு உங்கள் NRIC-ஐ தோ பாயோ சென்ட்ரல் சமூக மன்றத்திற்கு எடுத்துச் செல்லவும்.",
                "வங்கி PIN அல்லது OTP கேட்கும் SMS இணைப்புகளை ஒருபோதும் தட்ட வேண்டாம் — உண்மையான CDC செய்திகள் வங்கி கடவுச்சொல்லைக் கேட்காது.",
            ],
            "important": "3 ஜன 2027 முதல் பெறலாம். அழைப்பாளர்களிடம் Singpass அல்லது வங்கி OTP-ஐப் பகிர வேண்டாம்.",
            "scam_check": {
                "status": "safe",
                "label": "உறுதிப்படுத்தப்பட்ட GovBenefits அறிவிப்பு",
                "note": "அதிகாரப்பூர்வ go.gov.sg/cdcv இணையதளம் மற்றும் Singpass உள்நுழைவைப் பயன்படுத்துகிறது. வங்கி PIN கேட்பதில்லை.",
            },
            "key_info": [
                {"label": "தொகை", "value": "$300 CDC வவுச்சர்கள்"},
                {"label": "பெறும் தேதி", "value": "3 ஜன 2027"},
                {"label": "எங்கே", "value": "go.gov.sg/cdcv அல்லது சமூக மன்றம்"},
            ],
            "suggested_todo": {
                "title": "சமூக மன்றம் அல்லது ஆன்லைனில் $300 CDC வவுச்சர் பெறு",
                "due_date": "3 Jan 2027 முதல்",
                "where": "தோ பாயோ சென்ட்ரல் CC / go.gov.sg/cdcv",
                "frequency": "ஒரு முறை",
                "tags": ["சலுகைகள்"],
            },
        },
    },
    "scam": {
        "zh": {
            "label": "可疑短信截图",
            "sender": "未知号码（+65 8XXX 9120）",
            "dated": "今天",
            "letter_type": "高风险诈骗警报",
            "in_short": "请立即停止！这条短信疑似冒充人力部（MOM）/ 公积金局（CPF）的诈骗信息，诱骗您点击假链接并输入银行验证码（OTP）。",
            "steps": [
                "切勿点击短信中的链接或下载任何应用程序。",
                "立即删除该短信并封锁发件号码。",
                "如果您已经点击了链接，请马上拨打反诈骗热线 1799。",
            ],
            "important": "警告：正规的新加坡政府机构绝不会使用非 .gov.sg 的网址，也不会向您索取银行密码或 OTP。",
            "scam_check": {
                "status": "warning",
                "label": "高诈骗风险 — 切勿点击",
                "note": "使用虚假的紧急截止时间 + 非 .gov.sg 网址（sg-claim-payout-now.com）+ 要求验证银行账户。",
            },
            "key_info": [
                {"label": "风险等级", "value": "高风险 — 疑似诈骗"},
                {"label": "危险信号", "value": "非 .gov.sg 假链接"},
                {"label": "求助热线", "value": "ScamShield 1799"},
            ],
            "suggested_todo": {
                "title": "如对可疑短信有疑问，请致电反诈骗热线 1799",
                "due_date": "今天",
                "where": "致电 1799",
                "frequency": "一次性",
                "tags": ["防诈骗"],
            },
        },
        "ms": {
            "label": "Tangkap Layar SMS Mencurigakan",
            "sender": "Tidak dikenali (+65 8XXX 9120)",
            "dated": "Hari ini",
            "letter_type": "Amaran Potensi Penipuan",
            "in_short": "BERHENTI — mesej ini kelihatan seperti penipuan yang menyamar sebagai MOM / CPF untuk menyuruh anda klik pautan palsu dan memasukkan OTP bank anda.",
            "steps": [
                "JANGAN tekan pautan atau muat turun sebarang aplikasi daripada mesej ini.",
                "Padamkan mesej ini dan sekat penghantarnya.",
                "Hubungi Talian ScamShield 1799 jika anda sudah tertekan pautan tersebut.",
            ],
            "important": "AMARAN: Agensi kerajaan Singapura yang sebenar TIDAK PERNAH menggunakan pautan bukan .gov.sg atau meminta PIN/OTP bank.",
            "scam_check": {
                "status": "warning",
                "label": "Risiko Penipuan Tinggi — Jangan Klik",
                "note": "Menggunakan tarikh tamat segera palsu + URL bukan .gov.sg (sg-claim-payout-now.com) + meminta pengesahan bank.",
            },
            "key_info": [
                {"label": "Tahap Risiko", "value": "TINGGI — Kemungkinan Penipuan"},
                {"label": "Tanda Amaran", "value": "Pautan palsu bukan .gov.sg"},
                {"label": "Hubungi Sebaliknya", "value": "ScamShield 1799"},
            ],
            "suggested_todo": {
                "title": "Hubungi ScamShield 1799 jika ragu tentang SMS mencurigakan",
                "due_date": "Hari ini",
                "where": "Hubungi 1799",
                "frequency": "Sekali sahaja",
                "tags": ["Scam Shield"],
            },
        },
        "ta": {
            "label": "சந்தேகத்திற்கிடமான SMS படம்",
            "sender": "அறியாத எண் (+65 8XXX 9120)",
            "dated": "இன்று",
            "letter_type": "சாத்தியமான மோசடி எச்சரிக்கை",
            "in_short": "நிறுத்துங்கள் — இது MOM / CPF போல நடித்து, போலி இணைப்பைத் தட்டவும் உங்கள் வங்கி OTP-ஐ உள்ளிடவும் கேட்கும் மோசடிச் செய்தி போல உள்ளது.",
            "steps": [
                "இந்தச் செய்தியில் உள்ள இணைப்பைத் தட்டாதீர்கள், எந்த செயலியையும் பதிவிறக்காதீர்கள்.",
                "செய்தியை நீக்கி, அனுப்புநரைத் தடுக்கவும் (Block).",
                "ஏற்கனவே இணைப்பைத் தட்டியிருந்தால் உடனே ScamShield 1799-ஐ அழைக்கவும்.",
            ],
            "important": "எச்சரிக்கை: உண்மையான சிங்கப்பூர் அரசு நிறுவனங்கள் .gov.sg அல்லாத இணைப்புகளை அனுப்பாது, வங்கி PIN/OTP கேட்காது.",
            "scam_check": {
                "status": "warning",
                "label": "அதிக மோசடி ஆபத்து — தட்ட வேண்டாம்",
                "note": "போலி அவசர காலக்கெடு + .gov.sg அல்லாத இணைய முகவரி + வங்கி சரிபார்ப்பு கோருகிறது.",
            },
            "key_info": [
                {"label": "ஆபத்து நிலை", "value": "அதிகம் — மோசடியாக இருக்கலாம்"},
                {"label": "அபாய அறிகுறி", "value": "போலி .gov.sg அல்லாத இணைப்பு"},
                {"label": "உதவி எண்", "value": "ScamShield 1799"},
            ],
            "suggested_todo": {
                "title": "சந்தேகமான SMS குறித்து ScamShield 1799-ஐ அழைக்கவும்",
                "due_date": "இன்று",
                "where": "1799 அழைக்கவும்",
                "frequency": "ஒரு முறை",
                "tags": ["மோசடி தடுப்பு"],
            },
        },
    },
}


def localize_sample_letter(letter: dict[str, Any], language: str) -> dict[str, Any]:
    lang = normalize_lang(language)
    out = copy.deepcopy(letter)
    if lang == "en":
        return out
    sid = out.get("id")
    override = SAMPLE_LETTER_TRANSLATIONS.get(str(sid), {}).get(lang)
    if override:
        for key, val in override.items():
            out[key] = copy.deepcopy(val)
    return out


def localize_sample_list(samples: dict[str, dict[str, Any]], language: str) -> list[dict[str, str]]:
    lang = normalize_lang(language)
    result = []
    for s in samples.values():
        loc = localize_sample_letter(s, lang)
        result.append(
            {
                "id": loc["id"],
                "label": loc["label"],
                "letter_type": loc["letter_type"],
                "sender": loc["sender"],
            }
        )
    return result


# Bidirectional term translations for user/voice-created and seeded To-Do items.
TODO_TERM_GROUPS: list[dict[str, str]] = [
    {"en": "One-time", "zh": "一次性", "ms": "Sekali sahaja", "ta": "ஒரு முறை"},
    {"en": "Daily", "zh": "每天", "ms": "Setiap hari", "ta": "தினமும்"},
    {"en": "Weekly", "zh": "每周", "ms": "Setiap minggu", "ta": "வாரந்தோறும்"},
    {"en": "Every 2 weeks", "zh": "每两周", "ms": "Setiap 2 minggu", "ta": "2 வாரத்திற்கு ஒருமுறை"},
    {"en": "Monthly", "zh": "每月", "ms": "Setiap bulan", "ta": "மாதந்தோறும்"},
    {"en": "Every 3 months", "zh": "每3个月", "ms": "Setiap 3 bulan", "ta": "3 மாதங்களுக்கு ஒருமுறை"},
    {"en": "Every 6 months", "zh": "每6个月", "ms": "Setiap 6 bulan", "ta": "6 மாதங்களுக்கு ஒருமுறை"},
    {"en": "Every year", "zh": "每年", "ms": "Setiap tahun", "ta": "ஆண்டுதோறும்"},
    {"en": "Dental", "zh": "牙科", "ms": "Pergigian", "ta": "பல் மருத்துவம்"},
    {"en": "Health", "zh": "健康", "ms": "Kesihatan", "ta": "உடல்நலம்"},
    {"en": "Check-up", "zh": "体检", "ms": "Pemeriksaan", "ta": "பரிசோதனை"},
    {"en": "Bill", "zh": "账单", "ms": "Bil", "ta": "கட்டணம்"},
    {"en": "Letter", "zh": "信件", "ms": "Surat", "ta": "கடிதம்"},
    {"en": "Soon", "zh": "近期", "ms": "Tidak lama lagi", "ta": "விரைவில்"},
    {"en": "Recently", "zh": "最近", "ms": "Baru-baru ini", "ta": "சமீபத்தில்"},
    {"en": "Today", "zh": "今天", "ms": "Hari ini", "ta": "இன்று"},
    {"en": "Tomorrow", "zh": "明天", "ms": "Esok", "ta": "நாளை"},
    {"en": "This week", "zh": "本周", "ms": "Minggu ini", "ta": "இந்த வாரம்"},
    {"en": "Scheduled", "zh": "已安排", "ms": "Dijadualkan", "ta": "திட்டமிடப்பட்டது"},
    {"en": "To confirm", "zh": "待确认", "ms": "Untuk disahkan", "ta": "உறுதிப்படுத்த வேண்டும்"},
    {"en": "Dental clinic", "zh": "牙科诊所", "ms": "Klinik pergigian", "ta": "பல் மருத்துவமனை"},
    {"en": "Polyclinic", "zh": "综合诊疗所", "ms": "Poliklinik", "ta": "பாலிகிளினிக்"},
    {"en": "Clinic", "zh": "诊所", "ms": "Klinik", "ta": "கிளினிக்"},
    {"en": "Hospital", "zh": "医院", "ms": "Hospital", "ta": "மருத்துவமனை"},
    {"en": "Electricity Bill", "zh": "电费账单", "ms": "Bil Elektrik", "ta": "மின்சார கட்டண பில்"},
    {"en": "Water Bill", "zh": "水费账单", "ms": "Bil Air", "ta": "தண்ணீர் கட்டண பில்"},
    {"en": "Utilities Bill", "zh": "水电费账单", "ms": "Bil Utiliti", "ta": "பயன்பாட்டு கட்டண பில்"},
    {"en": "Nanyang Polyclinic", "zh": "南洋综合诊疗所", "ms": "Poliklinik Nanyang", "ta": "நன்யாங் பாலிகிளினிக்"},
    {"en": "Toa Payoh Polyclinic", "zh": "大巴窑综合诊疗所", "ms": "Poliklinik Toa Payoh", "ta": "தோ பாயோ பாலிகிளினிக்"},
    {"en": "Dental check-up", "zh": "牙科检查", "ms": "Pemeriksaan pergigian", "ta": "பல் பரிசோதனை"},
    {"en": "Dental appointment", "zh": "看牙医", "ms": "Temujanji doktor gigi", "ta": "பல் மருத்துவ சந்திப்பு"},
    {"en": "Medical appointment", "zh": "看医生", "ms": "Temujanji doktor", "ta": "மருத்துவ சந்திப்பு"},
    {"en": "Doctor appointment", "zh": "看医生", "ms": "Temujanji doktor", "ta": "மருத்துவர் சந்திப்பு"},
    {"en": "Surgery consultation", "zh": "手术咨询", "ms": "Konsultasi pembedahan", "ta": "அறுவை சிகிச்சை ஆலோசனை"},
    {"en": "Knee surgery", "zh": "膝盖手术", "ms": "Pembedahan lutut", "ta": "முழங்கால் அறுவை சிகிச்சை"},
    {"en": "Surgery follow-up", "zh": "术后复诊", "ms": "Susulan pembedahan", "ta": "அறுவை சிகிச்சை பின்தொடர்"},
    {"en": "Follow-up visit", "zh": "复诊", "ms": "Temujanji susulan", "ta": "பின்தொடர் சந்திப்பு"},
    {"en": "Health check-up", "zh": "健康检查", "ms": "Pemeriksaan kesihatan", "ta": "உடல்நலப் பரிசோதனை"},
    {"en": "Health check-up for 3 highs", "zh": "“三高”健康检查", "ms": "Pemeriksaan kesihatan 3 serangkai", "ta": "3 உயர் நிலை பரிசோதனை"},
    {"en": "Daily check-up", "zh": "每日体检", "ms": "Pemeriksaan harian", "ta": "தினசரி பரிசோதனை"},
    {"en": "Eye check-up", "zh": "眼科检查", "ms": "Pemeriksaan mata", "ta": "கண் பரிசோதனை"},
    {"en": "Eye doctor appointment", "zh": "看眼科医生", "ms": "Temujanji doktor mata", "ta": "கண் மருத்துவர் சந்திப்பு"},
    {"en": "Eye scan", "zh": "眼部扫描", "ms": "Imbasan mata", "ta": "கண் பரிசோதனை"},
    {"en": "Blood test", "zh": "抽血检验", "ms": "Ujian darah", "ta": "இரத்த பரிசோதனை"},
    {"en": "Get a blood test", "zh": "抽血", "ms": "Ambil ujian darah", "ta": "இரத்த பரிசோதனை செய்"},
    {"en": "X-ray check", "zh": "X光检查", "ms": "Pemeriksaan X-ray", "ta": "எக்ஸ்-ரே பரிசோதனை"},
    {"en": "Blood pressure check", "zh": "量血压", "ms": "Periksa tekanan darah", "ta": "இரத்த அழுத்தப் பரிசோதனை"},
    {"en": "Flu vaccination", "zh": "打流感疫苗", "ms": "Suntikan vaksin selesema", "ta": "காய்ச்சல் தடுப்பூசி"},
    {"en": "Vaccination", "zh": "打疫苗", "ms": "Vaksinasi", "ta": "தடுப்பூசி"},
    {"en": "Dental scaling", "zh": "洗牙", "ms": "Penskaleran gigi", "ta": "பல் சுத்தம் செய்தல்"},
    {"en": "TCM consultation", "zh": "看中医", "ms": "Rawatan TCM", "ta": "சீன மருத்துவ ஆலோசனை"},
    {"en": "Physiotherapy", "zh": "物理治疗", "ms": "Fisioterapi", "ta": "பிசியோதெரபி"},
    {"en": "Kidney dialysis", "zh": "洗肾", "ms": "Dialisis buah pinggang", "ta": "சிறுநீரக டயாலிசிஸ்"},
    {"en": "Collect medicine", "zh": "拿药", "ms": "Ambil ubat", "ta": "மருந்து வாங்கு"},
    {"en": "Take medicine", "zh": "吃药", "ms": "Makan ubat", "ta": "மருந்து சாப்பிடு"},
    {"en": "Take blood pressure medicine", "zh": "吃血压药", "ms": "Makan ubat darah tinggi", "ta": "இரத்த அழுத்த மருந்து சாப்பிடு"},
    {"en": "Pay utility bill", "zh": "缴交水电费账单", "ms": "Bayar bil utiliti", "ta": "பயன்பாட்டுக் கட்டணம் செலுத்து"},
    {"en": "Pay water bill", "zh": "交水费", "ms": "Bayar bil air", "ta": "தண்ணீர் கட்டணம் செலுத்து"},
    {"en": "Pay electricity bill", "zh": "交电费", "ms": "Bayar bil elektrik", "ta": "மின்சார கட்டணம் செலுத்து"},
    {"en": "Pay phone bill", "zh": "交电话费", "ms": "Bayar bil telefon", "ta": "தொலைபேசி கட்டணம் செலுத்து"},
    {"en": "Buy groceries", "zh": "买菜", "ms": "Beli barang dapur", "ta": "மளிகை வாங்கு"},
    {"en": "Go to wet market", "zh": "去巴刹", "ms": "Pergi ke pasar", "ta": "சந்தைக்குப் போ"},
    {"en": "Walk in the park", "zh": "去公园散步", "ms": "Berjalan di taman", "ta": "பூங்காவில் நடைபயிற்சி"},
    {"en": "Morning exercise", "zh": "早操锻炼", "ms": "Senaman pagi", "ta": "காலை உடற்பயிற்சி"},
    {"en": "Haircut", "zh": "理发", "ms": "Gunting rambut", "ta": "முடி வெட்டு"},
    {"en": "Visit bank", "zh": "去银行", "ms": "Pergi ke bank", "ta": "வங்கிக்குச் செல்"},
    {"en": "Renew NRIC", "zh": "更新身份证", "ms": "Perbaharui NRIC", "ta": "NRIC புதுப்பிக்கவும்"},
    {"en": "Fasting blood test & 3 highs check-up", "zh": "空腹抽血与“三高”体检", "ms": "Ujian darah puasa & pemeriksaan 3 serangkai", "ta": "உண்ணாவிரத இரத்த பரிசோதனை & 3 உயர் நிலை பரிசோதனை"},
    {"en": "Knitting activity", "zh": "编织活动", "ms": "Aktiviti mengait", "ta": "பின்னல் செயல்பாடு"},
    {"en": "Line dancing", "zh": "排舞", "ms": "Tarian barisan", "ta": "வரி நடனம்"},
    {"en": "Dancing class", "zh": "跳舞班", "ms": "Kelas menari", "ta": "நடன வகுப்பு"},
    {"en": "Singing class", "zh": "唱歌班", "ms": "Kelas menyanyi", "ta": "பாட்டு வகுப்பு"},
    {"en": "Karaoke session", "zh": "卡拉OK", "ms": "Sesi karaoke", "ta": "கரோக்கி"},
    {"en": "Tai Chi exercise", "zh": "太极拳", "ms": "Senaman Tai Chi", "ta": "தை சி உடற்பயிற்சி"},
    {"en": "Qigong exercise", "zh": "气功", "ms": "Senaman Qigong", "ta": "சிகோங் உடற்பயிற்சி"},
    {"en": "Calligraphy class", "zh": "书法班", "ms": "Kelas kaligrafi", "ta": "கையெழுத்து கலை வகுப்பு"},
    {"en": "Painting class", "zh": "画画班", "ms": "Kelas melukis", "ta": "ஓவிய வகுப்பு"},
    {"en": "Cooking class", "zh": "烹饪班", "ms": "Kelas memasak", "ta": "சமையல் வகுப்பு"},
    {"en": "Baking class", "zh": "烘焙班", "ms": "Kelas membuat roti", "ta": "பேக்கிங் வகுப்பு"},
    {"en": "Gardening", "zh": "园艺", "ms": "Berkebun", "ta": "தோட்டக்கலை"},
    {"en": "Swimming", "zh": "游泳", "ms": "Berenang", "ta": "நீச்சல்"},
    {"en": "Yoga class", "zh": "瑜伽班", "ms": "Kelas yoga", "ta": "யோகா வகுப்பு"},
    {"en": "Board games", "zh": "下棋", "ms": "Permainan papan", "ta": "பலகை விளையாட்டு"},
    {"en": "Mahjong", "zh": "打麻将", "ms": "Mahjong", "ta": "மாஜோங்"},
    {"en": "Community gathering", "zh": "社区聚会", "ms": "Perjumpaan komuniti", "ta": "சமூக கூட்டம்"},
    {"en": "Senior outing", "zh": "乐龄郊游", "ms": "Lawatan warga emas", "ta": "மூத்தோர் உலா"},
    {"en": "Health talk", "zh": "健康讲座", "ms": "Ceramah kesihatan", "ta": "உடல்நல சொற்பொழிவு"},
    {"en": "Volunteering", "zh": "做义工", "ms": "Kerja sukarela", "ta": "தன்னார்வ பணி"},
    {"en": "Spectacles fitting", "zh": "配眼镜", "ms": "Tempah cermin mata", "ta": "கண்ணாடி அளவெடுத்தல்"},
    {"en": "Physiotherapy session", "zh": "物理治疗复健", "ms": "Sesi fisioterapi", "ta": "பிசியோதெரபி அமர்வு"},
    {"en": "Dermatology check-up", "zh": "皮肤科检查", "ms": "Pemeriksaan kulit", "ta": "தோல் பரிசோதனை"},
    {"en": "Orthopaedic check-up", "zh": "骨科检查", "ms": "Pemeriksaan ortopedik", "ta": "எலும்பு பரிசோதனை"},
    {"en": "Heart check-up", "zh": "心脏科检查", "ms": "Pemeriksaan jantung", "ta": "இதய பரிசோதனை"},
    {"en": "Acupuncture", "zh": "针灸", "ms": "Akupunktur", "ta": "குத்தூசி மருத்துவம்"},
    {"en": "Morning walk", "zh": "早起散步", "ms": "Berjalan pagi", "ta": "காலை நடைபயிற்சி"},
    {"en": "Buy fruit", "zh": "买水果", "ms": "Beli buah", "ta": "பழம் வாங்கு"},
    {"en": "Renew passport", "zh": "更新护照", "ms": "Perbaharui pasport", "ta": "பாஸ்போர்ட் புதுப்பிக்கவும்"},
]

_TODO_REVERSE_LOOKUP: dict[str, dict[str, str]] = {}
for _grp in TODO_TERM_GROUPS:
    for _val in _grp.values():
        _TODO_REVERSE_LOOKUP[_val.strip().lower()] = _grp
_TODO_REVERSE_LOOKUP["每6个月一次"] = _TODO_REVERSE_LOOKUP["every 6 months"]
_TODO_REVERSE_LOOKUP["缴交水电费"] = _TODO_REVERSE_LOOKUP["pay utility bill"]
_TODO_REVERSE_LOOKUP["交水电费"] = _TODO_REVERSE_LOOKUP["pay utility bill"]
_TODO_REVERSE_LOOKUP["体检"] = {"en": "Health check-up", "zh": "体检", "ms": "Pemeriksaan kesihatan", "ta": "உடல்நலப் பரிசோதனை"}
_TODO_REVERSE_LOOKUP["验血"] = {"en": "Blood test", "zh": "验血", "ms": "Ujian darah", "ta": "இரத்த பரிசோதனை"}
_TODO_REVERSE_LOOKUP["抽血"] = {"en": "Blood test", "zh": "抽血", "ms": "Ujian darah", "ta": "இரத்த பரிசோதனை"}
_TODO_REVERSE_LOOKUP["打针"] = {"en": "Injection / Jab", "zh": "打针", "ms": "Suntikan", "ta": "ஊசி"}
_TODO_REVERSE_LOOKUP["剪头发"] = _TODO_REVERSE_LOOKUP["haircut"]
_TODO_REVERSE_LOOKUP["公园散步"] = _TODO_REVERSE_LOOKUP["walk in the park"]
_TODO_REVERSE_LOOKUP["取药"] = _TODO_REVERSE_LOOKUP["collect medicine"]
_TODO_REVERSE_LOOKUP["复诊"] = _TODO_REVERSE_LOOKUP["follow-up visit"]
_TODO_REVERSE_LOOKUP["看病"] = {"en": "See doctor", "zh": "看病", "ms": "Jumpa doktor", "ta": "மருத்துவரைப் பார்"}
_TODO_REVERSE_LOOKUP["喝茶"] = {"en": "Tea / Breakfast", "zh": "喝茶", "ms": "Minum teh", "ta": "தேநீர் அருந்து"}
_TODO_REVERSE_LOOKUP["pay my water bill"] = _TODO_REVERSE_LOOKUP["pay water bill"]
_TODO_REVERSE_LOOKUP["bayar bil air"] = _TODO_REVERSE_LOOKUP["pay water bill"]
_TODO_REVERSE_LOOKUP["jumpa doktor"] = _TODO_REVERSE_LOOKUP["doctor appointment"]
_TODO_REVERSE_LOOKUP["jumpa doktor gigi"] = _TODO_REVERSE_LOOKUP["dental appointment"]
_TODO_REVERSE_LOOKUP["மருத்துவரைச் சந்திக்க"] = _TODO_REVERSE_LOOKUP["doctor appointment"]
_TODO_REVERSE_LOOKUP["மருத்துவரைப் பார்க்க"] = _TODO_REVERSE_LOOKUP["doctor appointment"]
_TODO_REVERSE_LOOKUP["மருத்துவர் சந்திப்பு"] = _TODO_REVERSE_LOOKUP["doctor appointment"]
_TODO_REVERSE_LOOKUP["அறுவை சிகிச்சை"] = _TODO_REVERSE_LOOKUP["surgery consultation"]


_TASK_ACTION_TOKENS: list[dict[str, str]] = [
    {"en": "check-up", "zh": "检查", "ms": "pemeriksaan", "ta": "பரிசோதனை"},
    {"en": "appointment", "zh": "预约", "ms": "temujanji", "ta": "சந்திப்பு"},
    {"en": "see doctor", "zh": "看医生", "ms": "jumpa doktor", "ta": "மருத்துவரைப் பார்"},
    {"en": "see dentist", "zh": "看牙医", "ms": "jumpa doktor gigi", "ta": "பல் மருத்துவரைப் பார்"},
    {"en": "doctor", "zh": "医生", "ms": "doktor", "ta": "மருத்துவர்"},
    {"en": "surgery", "zh": "手术", "ms": "pembedahan", "ta": "அறுவை சிகிச்சை"},
    {"en": "consultation", "zh": "咨询", "ms": "konsultasi", "ta": "ஆலோசனை"},
    {"en": "follow-up", "zh": "复诊", "ms": "susulan", "ta": "பின்தொடர்"},
    {"en": "collect", "zh": "拿", "ms": "ambil", "ta": "வாங்கு"},
    {"en": "pick up", "zh": "取", "ms": "ambil", "ta": "எடு"},
    {"en": "take", "zh": "吃", "ms": "makan", "ta": "சாப்பிடு"},
    {"en": "pay", "zh": "交", "ms": "bayar", "ta": "செலுத்து"},
    {"en": "buy", "zh": "买", "ms": "beli", "ta": "வாங்கு"},
    {"en": "visit", "zh": "去", "ms": "lawat", "ta": "செல்"},
    {"en": "walk", "zh": "散步", "ms": "berjalan", "ta": "நடைபயிற்சி"},
    {"en": "exercise", "zh": "锻炼", "ms": "bersenam", "ta": "உடற்பயிற்சி"},
    {"en": "vaccination", "zh": "打疫苗", "ms": "vaksinasi", "ta": "தடுப்பூசி"},
    {"en": "medicine", "zh": "药", "ms": "ubat", "ta": "மருந்து"},
    {"en": "pills", "zh": "药丸", "ms": "pil ubat", "ta": "மாத்திரை"},
    {"en": "blood pressure", "zh": "血压", "ms": "tekanan darah", "ta": "இரத்த அழுத்தம்"},
    {"en": "blood sugar", "zh": "血糖", "ms": "gula darah", "ta": "இரத்த சர்க்கரை"},
    {"en": "cholesterol", "zh": "胆固醇", "ms": "kolesterol", "ta": "கொலஸ்ட்ரால்"},
    {"en": "blood test", "zh": "抽血", "ms": "ujian darah", "ta": "இரத்த பரிசோதனை"},
    {"en": "eye", "zh": "眼科", "ms": "mata", "ta": "கண்"},
    {"en": "dental", "zh": "牙科", "ms": "pergigian", "ta": "பல்"},
    {"en": "heart", "zh": "心脏", "ms": "jantung", "ta": "இதயம்"},
    {"en": "water bill", "zh": "水费", "ms": "bil air", "ta": "தண்ணீர் கட்டணம்"},
    {"en": "electricity bill", "zh": "电费", "ms": "bil elektrik", "ta": "மின்சார கட்டணம்"},
    {"en": "utility bill", "zh": "水电费", "ms": "bil utiliti", "ta": "பயன்பாட்டுக் கட்டணம்"},
    {"en": "groceries", "zh": "菜", "ms": "barang dapur", "ta": "மளிகை"},
    {"en": "park", "zh": "公园", "ms": "taman", "ta": "பூங்கா"},
    {"en": "market", "zh": "巴刹", "ms": "pasar", "ta": "சந்தை"},
    {"en": "bank", "zh": "银行", "ms": "bank", "ta": "வங்கி"},
    {"en": "family dinner", "zh": "家庭聚餐", "ms": "makan malam keluarga", "ta": "குடும்ப இரவு உணவு"},
    {"en": "knitting", "zh": "编织", "ms": "mengait", "ta": "பின்னல்"},
    {"en": "cooking", "zh": "烹饪", "ms": "memasak", "ta": "சமையல்"},
    {"en": "baking", "zh": "烘焙", "ms": "membuat roti", "ta": "பேக்கிங்"},
    {"en": "singing", "zh": "唱歌", "ms": "menyanyi", "ta": "பாட்டு"},
    {"en": "dancing", "zh": "跳舞", "ms": "menari", "ta": "நடனம்"},
    {"en": "calligraphy", "zh": "书法", "ms": "kaligrafi", "ta": "கையெழுத்து"},
    {"en": "painting", "zh": "画画", "ms": "melukis", "ta": "ஓவியம்"},
    {"en": "gardening", "zh": "园艺", "ms": "berkebun", "ta": "தோட்டக்கலை"},
    {"en": "tai chi", "zh": "太极", "ms": "tai chi", "ta": "தை சி"},
    {"en": "yoga", "zh": "瑜伽", "ms": "yoga", "ta": "யோகா"},
    {"en": "swimming", "zh": "游泳", "ms": "berenang", "ta": "நீச்சல்"},
    {"en": "volunteering", "zh": "义工", "ms": "sukarela", "ta": "தன்னார்வ"},
    {"en": "community", "zh": "社区", "ms": "komuniti", "ta": "சமூக"},
    {"en": "activity", "zh": "活动", "ms": "aktiviti", "ta": "செயல்பாடு"},
    {"en": "class", "zh": "班", "ms": "kelas", "ta": "வகுப்பு"},
    {"en": "lesson", "zh": "课", "ms": "pelajaran", "ta": "பாடம்"},
    {"en": "club", "zh": "俱乐部", "ms": "kelab", "ta": "மன்றம்"},
    {"en": "group", "zh": "小组", "ms": "kumpulan", "ta": "குழு"},
    {"en": "session", "zh": "会", "ms": "sesi", "ta": "அமர்வு"},
    {"en": "gathering", "zh": "聚会", "ms": "perjumpaan", "ta": "கூட்டம்"},
    {"en": "talk", "zh": "讲座", "ms": "ceramah", "ta": "சொற்பொழிவு"},
    {"en": "outing", "zh": "郊游", "ms": "lawatan", "ta": "உலா"},
    {"en": "tea", "zh": "茶", "ms": "teh", "ta": "தேநீர்"},
    {"en": "coffee", "zh": "咖啡", "ms": "kopi", "ta": "காபி"},
    {"en": "fruit", "zh": "水果", "ms": "buah", "ta": "பழம்"},
    {"en": "dermatology", "zh": "皮肤科", "ms": "kulit", "ta": "தோல்"},
    {"en": "orthopaedic", "zh": "骨科", "ms": "ortopedik", "ta": "எலும்பு"},
    {"en": "massage", "zh": "按摩", "ms": "urut", "ta": "மசாஜ்"},
    {"en": "spectacles", "zh": "眼镜", "ms": "cermin mata", "ta": "கண்ணாடி"},
    {"en": "grandchild", "zh": "孙子", "ms": "cucu", "ta": "பேரன்"},
    {"en": "friend", "zh": "朋友", "ms": "kawan", "ta": "நண்பர்"},
    {"en": "family", "zh": "家人", "ms": "keluarga", "ta": "குடும்பம்"},
    {"en": "with", "zh": "陪", "ms": "bersama", "ta": "உடன்"},
    {"en": "drink", "zh": "喝", "ms": "minum", "ta": "குடி"},
    {"en": "watch", "zh": "看", "ms": "tonton", "ta": "பார்"},
    {"en": "attend", "zh": "参加", "ms": "sertai", "ta": "கலந்துகொள்"},
    {"en": "learn", "zh": "学", "ms": "belajar", "ta": "கற்றுக்கொள்"},
]


def tr_todo_text(text: str, language: str) -> str:
    """Translate known todo titles, locations, due placeholders, frequencies, or tags across en/zh/ms/ta."""
    clean = (text or "").strip()
    if not clean:
        return clean
    lang = normalize_lang(language)
    grp = _TODO_REVERSE_LOOKUP.get(clean.lower())
    if grp:
        return grp.get(lang, clean)
    phrase_hit = PHRASE_MAP.get(lang, {}).get(clean)
    if phrase_hit:
        return phrase_hit
    if lang == "en":
        for src_table in PHRASE_MAP.values():
            for en_key, localized_val in src_table.items():
                if localized_val.strip().lower() == clean.lower():
                    return en_key
    # Handle comma-separated due prefixes like "Tomorrow, 3:00 PM" -> "<localized>, 3:00 PM"
    if ", " in clean:
        head, tail = clean.split(", ", 1)
        tr_head = _TODO_REVERSE_LOOKUP.get(head.strip().lower())
        if tr_head:
            return f"{tr_head.get(lang, head)}, {tail}"
    return clean


def tr_task_title_offline(title: str, language: str) -> str:
    """Compositional offline fallback translator for arbitrary task titles across en/zh/ms/ta."""
    clean = (title or "").strip()
    if not clean:
        return clean
    lang = normalize_lang(language)
    grp_hit = _TODO_REVERSE_LOOKUP.get(clean.lower())
    if grp_hit:
        return grp_hit.get(lang, clean)
    exact = tr_todo_text(clean, lang)
    if exact != clean:
        return exact

    # Check if multi-token composition applies (only replace whole matched phrase segments)
    working = clean
    replacements: list[str] = []
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", working))
    sorted_toks = sorted(_TASK_ACTION_TOKENS, key=lambda g: len(g["zh"] if has_cjk else g["en"]), reverse=True)

    if has_cjk:
        if lang == "zh":
            return clean
        all_zh_tokens = sorted(
            [*_TASK_ACTION_TOKENS, *_PLACE_TOKEN_GROUPS],
            key=lambda g: len(g["zh"]),
            reverse=True,
        )
        i = 0
        while i < len(working):
            if working[i].isspace() or working[i] in ("的", "了", "和", "与", "跟"):
                if working[i] in ("和", "与"):
                    replacements.append("&")
                i += 1
                continue
            hit = False
            for grp in all_zh_tokens:
                src = grp["zh"]
                if working.startswith(src, i):
                    replacements.append(grp.get(lang, grp["en"]))
                    i += len(src)
                    hit = True
                    break
            if hit:
                continue
            ch = working[i]
            if "\u4e00" <= ch <= "\u9fff":
                latin = _ZH_CHAR_LATIN.get(ch, "")
                if latin:
                    replacements.append(_latin_word_to_ta(latin) if lang == "ta" else latin.lower())
                i += 1
            else:
                j = i
                while j < len(working) and not ("\u4e00" <= working[j] <= "\u9fff") and not working[j].isspace():
                    j += 1
                replacements.append(working[i:j])
                i = j
        # Head-initial reorder for Malay nouns like "mengait aktiviti" -> "Aktiviti mengait"
        if lang == "ms" and len(replacements) >= 2 and replacements[-1].lower() in {
            "aktiviti", "kelas", "sesi", "pemeriksaan", "temujanji", "bil", "ubat", "kelab", "kumpulan", "ceramah", "perjumpaan",
        }:
            replacements = [replacements[-1], *replacements[:-1]]
        out = " ".join(r for r in replacements if r).strip()
        if out:
            return out[0].upper() + out[1:] if out[0].isascii() else out
        return clean

    # Non-CJK title: scan multi-word tokens from other languages only (never re-parse already-target phrases)
    src_langs = [code for code in ("en", "ms", "ta") if code != lang]
    lower = working.lower()
    matched_tokens: list[str] = []
    pos = 0
    covered = 0
    while pos < len(lower):
        hit = False
        for grp in sorted_toks:
            for src_lang in src_langs:
                src = grp[src_lang].lower()
                if lower.startswith(src, pos):
                    end_pos = pos + len(src)
                    is_ascii_src = src.isascii()
                    left_ok = (pos == 0 or not lower[pos - 1].isalnum()) if is_ascii_src else True
                    right_ok = (end_pos == len(lower) or not lower[end_pos].isalnum()) if is_ascii_src else True
                    if left_ok and right_ok:
                        matched_tokens.append(grp.get(lang, grp["en"]))
                        covered += len(src.replace(" ", ""))
                        pos = end_pos
                        hit = True
                        break
            if hit:
                break
        if not hit:
            pos += 1
    non_ws_len = len(re.sub(r"[\s.,?!-]+", "", working))
    if matched_tokens and non_ws_len and covered >= non_ws_len * 0.6:
        sep = "" if lang == "zh" else " "
        out = sep.join(matched_tokens).strip()
        return out[0].upper() + out[1:] if out and out[0].isascii() else out

    # Domain keyword fallback for Tamil / Malay spoken phrases that don't hit 60% verbatim token overlap
    if any(k in lower for k in ("gigi", "pergigian", "பல்")):
        return tr_todo_text("Dental appointment", lang)
    if "mata" in lower or "கண்" in lower:
        return tr_todo_text("Eye check-up", lang)
    if "darah" in lower or "இரத்த" in lower:
        return tr_todo_text("Blood test", lang)
    if "pembedahan" in lower or "அறுவை சிகிச்சை" in lower:
        return tr_todo_text("Surgery consultation", lang)
    if "ambil ubat" in lower or ("மருந்து" in lower and any(v in lower for v in ("எடு", "வாங்கு", "பெற"))):
        return tr_todo_text("Collect medicine", lang)
    if "makan ubat" in lower or "ubat" in lower or "மருந்து" in lower or "மாத்திரை" in lower:
        return tr_todo_text("Take medicine", lang)
    if any(k in lower for k in ("doktor", "jumpa doktor", "temujanji", "மருத்துவர்", "டாக்டர்", "சந்திப்பு", "சந்திக்க")):
        return tr_todo_text("Doctor appointment", lang)
    if "pemeriksaan" in lower or "பரிசோதனை" in lower:
        return tr_todo_text("Health check-up", lang)
    if "bil" in lower or "கட்டணம்" in lower:
        return tr_todo_text("Pay utility bill", lang)
    return clean


# Offline multi-language venue/facility translation tables for en/zh/ms/ta fallback.
_ZH_VENUE_SUFFIXES: list[tuple[str, dict[str, str]]] = [
    ("综合诊疗所", {"en": "Polyclinic", "ms": "Poliklinik", "ta": "பாலிகிளினிக்", "zh": "综合诊疗所"}),
    ("牙科诊所", {"en": "Dental Clinic", "ms": "Klinik Pergigian", "ta": "பல் கிளினிக்", "zh": "牙科诊所"}),
    ("眼科诊所", {"en": "Eye Clinic", "ms": "Klinik Mata", "ta": "கண் கிளினிக்", "zh": "眼科诊所"}),
    ("中医诊所", {"en": "TCM Clinic", "ms": "Klinik TCM", "ta": "சீன மருத்துவ கிளினிக்", "zh": "中医诊所"}),
    ("家庭诊所", {"en": "Family Clinic", "ms": "Klinik Keluarga", "ta": "குடும்ப கிளினிக்", "zh": "家庭诊所"}),
    ("诊疗所", {"en": "Clinic", "ms": "Klinik", "ta": "கிளினிக்", "zh": "诊疗所"}),
    ("诊所", {"en": "Clinic", "ms": "Klinik", "ta": "கிளினிக்", "zh": "诊所"}),
    ("综合医院", {"en": "General Hospital", "ms": "Hospital Besar", "ta": "பொது மருத்துவமனை", "zh": "综合医院"}),
    ("医院", {"en": "Hospital", "ms": "Hospital", "ta": "மருத்துவமனை", "zh": "医院"}),
    ("药房", {"en": "Pharmacy", "ms": "Farmasi", "ta": "மருந்தகம்", "zh": "药房"}),
    ("民众俱乐部", {"en": "Community Club", "ms": "Kelab Masyarakat", "ta": "சமூக மன்றம்", "zh": "民众俱乐部"}),
    ("联络所", {"en": "Community Club", "ms": "Kelab Masyarakat", "ta": "சமூக மன்றம்", "zh": "联络所"}),
    ("乐龄护理中心", {"en": "Senior Care Centre", "ms": "Pusat Jagaan Warga Emas", "ta": "மூத்தோர் பராமரிப்பு மையம்", "zh": "乐龄护理中心"}),
    ("乐龄中心", {"en": "Senior Centre", "ms": "Pusat Warga Emas", "ta": "மூத்தோர் மையம்", "zh": "乐龄中心"}),
    ("中心", {"en": "Centre", "ms": "Pusat", "ta": "மையம்", "zh": "中心"}),
]

_PLACE_TOKEN_GROUPS: list[dict[str, str]] = [
    {"zh": "南洋理工", "en": "Nanyang Polytechnic", "ms": "Politeknik Nanyang", "ta": "நன்யாங் பாலிடெக்னிக்"},
    {"zh": "南阳理工", "en": "Nanyang Polytechnic", "ms": "Politeknik Nanyang", "ta": "நன்யாங் பாலிடெக்னிக்"},
    {"zh": "理工学院", "en": "Polytechnic", "ms": "Politeknik", "ta": "பாலிடெக்னிக்"},
    {"zh": "理工", "en": "Polytechnic", "ms": "Politeknik", "ta": "பாலிடெக்னிக்"},
    {"zh": "南洋", "en": "Nanyang", "ms": "Nanyang", "ta": "நன்யாங்"},
    {"zh": "南阳", "en": "Nanyang", "ms": "Nanyang", "ta": "நன்யாங்"},
    {"zh": "得名", "en": "Deming", "ms": "Deming", "ta": "தெமிங்"},
    {"zh": "德明", "en": "Dunman", "ms": "Dunman", "ta": "டன்மன்"},
    {"zh": "大巴窑", "en": "Toa Payoh", "ms": "Toa Payoh", "ta": "தோ பாயோ"},
    {"zh": "宏茂桥", "en": "Ang Mo Kio", "ms": "Ang Mo Kio", "ta": "அங் மோ கியோ"},
    {"zh": "淡滨尼", "en": "Tampines", "ms": "Tampines", "ta": "தம்பனிஸ்"},
    {"zh": "武吉巴督", "en": "Bukit Batok", "ms": "Bukit Batok", "ta": "புக்கிட் பாத்தோக்"},
    {"zh": "武吉班让", "en": "Bukit Panjang", "ms": "Bukit Panjang", "ta": "புக்கிட் பாஞ்சாங்"},
    {"zh": "武吉知马", "en": "Bukit Timah", "ms": "Bukit Timah", "ta": "புக்கிட் திமா"},
    {"zh": "马林百列", "en": "Marine Parade", "ms": "Marine Parade", "ta": "மரீன் பரேட்"},
    {"zh": "蔡厝港", "en": "Choa Chu Kang", "ms": "Choa Chu Kang", "ta": "சுவா சூ காங்"},
    {"zh": "裕廊东", "en": "Jurong East", "ms": "Jurong East", "ta": "ஜூரோங் கிழக்கு"},
    {"zh": "裕廊西", "en": "Jurong West", "ms": "Jurong West", "ta": "ஜூரோங் மேற்கு"},
    {"zh": "裕廊", "en": "Jurong", "ms": "Jurong", "ta": "ஜூரோங்"},
    {"zh": "金文泰", "en": "Clementi", "ms": "Clementi", "ta": "கிளமென்டி"},
    {"zh": "女皇镇", "en": "Queenstown", "ms": "Queenstown", "ta": "குவீன்ஸ்டவுன்"},
    {"zh": "巴西立", "en": "Pasir Ris", "ms": "Pasir Ris", "ta": "பாசிர் ரிஸ்"},
    {"zh": "牛车水", "en": "Chinatown", "ms": "Chinatown", "ta": "சைனாடவுன்"},
    {"zh": "陈笃生", "en": "Tan Tock Seng", "ms": "Tan Tock Seng", "ta": "டான் டொக் செங்"},
    {"zh": "邱德拔", "en": "Khoo Teck Puat", "ms": "Khoo Teck Puat", "ta": "கூ டெக் புவாட்"},
    {"zh": "黄廷方", "en": "Ng Teng Fong", "ms": "Ng Teng Fong", "ta": "எங் டெங் போங்"},
    {"zh": "亚历山大", "en": "Alexandra", "ms": "Alexandra", "ta": "அலெக்ஸாண்ட்ரா"},
    {"zh": "勿洛", "en": "Bedok", "ms": "Bedok", "ta": "பிடோக்"},
    {"zh": "兀兰", "en": "Woodlands", "ms": "Woodlands", "ta": "உட்லண்ட்ஸ்"},
    {"zh": "义顺", "en": "Yishun", "ms": "Yishun", "ta": "யிஷுன்"},
    {"zh": "后港", "en": "Hougang", "ms": "Hougang", "ta": "ஹவ்காங்"},
    {"zh": "榜鹅", "en": "Punggol", "ms": "Punggol", "ta": "பொங்கோல்"},
    {"zh": "盛港", "en": "Sengkang", "ms": "Sengkang", "ta": "செங்காங்"},
    {"zh": "碧山", "en": "Bishan", "ms": "Bishan", "ta": "பிஷான்"},
    {"zh": "芽笼", "en": "Geylang", "ms": "Geylang", "ta": "கேலாங்"},
    {"zh": "红山", "en": "Bukit Merah", "ms": "Bukit Merah", "ta": "புக்கிட் மேரா"},
    {"zh": "加冷", "en": "Kallang", "ms": "Kallang", "ta": "காலாங்"},
    {"zh": "欧南", "en": "Outram", "ms": "Outram", "ta": "ஊட்ரம்"},
    {"zh": "海皇", "en": "HarbourFront", "ms": "HarbourFront", "ta": "ஹார்பர்ஃபிரண்ட்"},
    {"zh": "先驱", "en": "Pioneer", "ms": "Pioneer", "ta": "பயனியர்"},
    {"zh": "竹脚", "en": "KK", "ms": "KK", "ta": "கேகே"},
    {"zh": "国大", "en": "NUH", "ms": "NUH", "ta": "என்.யு.எச்"},
    {"zh": "樟宜", "en": "Changi", "ms": "Changi", "ta": "சாங்கி"},
    {"zh": "新加坡", "en": "Singapore", "ms": "Singapura", "ta": "சிங்கப்பூர்"},
    {"zh": "中央", "en": "Central", "ms": "Pusat", "ta": "மத்திய"},
    {"zh": "社区", "en": "Community", "ms": "Komuniti", "ta": "சமூக"},
    {"zh": "家庭", "en": "Family", "ms": "Keluarga", "ta": "குடும்ப"},
    {"zh": "牙科", "en": "Dental", "ms": "Pergigian", "ta": "பல்"},
    {"zh": "康健", "en": "Health", "ms": "Kesihatan", "ta": "ஆரோக்கிய"},
    {"zh": "仁爱", "en": "Ren Ai", "ms": "Ren Ai", "ta": "ரென் ஐ"},
    {"zh": "淡马锡", "en": "Temasek", "ms": "Temasek", "ta": "டொமாசெக்"},
]

_ZH_CHAR_LATIN: dict[str, str] = {
    "新": "Xin", "华": "Hua", "永": "Yong", "康": "Kang", "健": "Jian", "安": "An", "民": "Min",
    "福": "Fu", "乐": "Le", "仁": "Ren", "爱": "Ai", "信": "Xin", "和": "He", "平": "Ping",
    "瑞": "Rui", "德": "De", "明": "Ming", "光": "Guang", "东": "Dong", "西": "Xi", "南": "Nan",
    "北": "Bei", "中": "Zhong", "天": "Tian", "大": "Da", "小": "Xiao", "宝": "Bao", "春": "Chun",
    "金": "Jin", "银": "Yin", "海": "Hai", "山": "Shan", "林": "Lin", "陈": "Tan", "李": "Lee",
    "张": "Teo", "王": "Ong", "黄": "Ng", "吴": "Goh", "蔡": "Chua", "杨": "Yeo", "刘": "Low",
    "周": "Chew", "许": "Koh", "郑": "Tay", "谢": "Chia", "郭": "Quek", "曾": "Chan", "医": "Yi",
    "生": "Sheng", "友": "You", "善": "Shan", "好": "Hao", "美": "Mei", "佳": "Jia", "顺": "Shun",
    "兴": "Heng", "隆": "Long", "发": "Huat", "富": "Fu", "贵": "Gui", "荣": "Rong", "昌": "Chang",
    "泰": "Tai", "丰": "Feng", "盛": "Sheng", "成": "Seng", "诚": "Cheng", "正": "Zheng", "清": "Qing",
    "春": "Chun", "阳": "Yang", "得": "De", "名": "Ming", "理": "Li", "工": "Gong", "学": "Xue",
    "院": "Yuan", "区": "Qu", "街": "Street", "路": "Road", "坊": "Square", "园": "Park", "港": "Port",
    "编": "Bian", "织": "Zhi", "唱": "Chang", "歌": "Ge", "跳": "Tiao", "舞": "Wu", "画": "Hua",
    "书": "Shu", "法": "Fa", "太": "Tai", "极": "Ji", "拳": "Quan", "泳": "Yong", "跑": "Pao",
    "步": "Bu", "煮": "Zhu", "菜": "Cai", "茶": "Cha", "水": "Shui", "果": "Guo", "电": "Dian",
    "脑": "Nao", "课": "Ke", "班": "Ban", "活": "Huo", "动": "Dong", "会": "Hui", "节": "Jie",
    "庆": "Qing", "演": "Yan", "讲": "Jiang", "座": "Zuo", "陪": "Pei", "孙": "Sun", "子": "Zi",
    "女": "Nv", "儿": "Er", "朋": "Peng", "家": "Jia", "花": "Hua", "洗": "Xi", "牙": "Ya",
    "眼": "Yan", "镜": "Jing", "皮": "Pi", "肤": "Fu", "骨": "Gu", "心": "Xin", "脏": "Zang",
    "肺": "Fei", "肾": "Shen", "胃": "Wei", "血": "Xue", "压": "Ya", "糖": "Tang", "药": "Yao",
    "针": "Zhen", "灸": "Jiu", "按": "An", "摩": "Mo", "买": "Mai", "交": "Jiao", "领": "Ling",
    "取": "Qu", "拿": "Na", "送": "Song", "接": "Jie", "看": "Kan", "听": "Ting", "打": "Da",
    "做": "Zuo", "学": "Xue", "练": "Lian", "习": "Xi", "散": "San", "聚": "Ju", "餐": "Can", "饭": "Fan",
}

_LATIN_TO_TA: dict[str, str] = {
    "Nanyang": "நன்யாங்",
    "Deming": "தெமிங்",
    "Polytechnic": "பாலிடெக்னிக்",
    "Politeknik": "பாலிடெக்னிக்",
    "Polyclinic": "பாலிகிளினிக்",
    "Dental": "பல்",
    "Clinic": "கிளினிக்",
    "Hospital": "மருத்துவமனை",
    "Pharmacy": "மருந்தகம்",
    "Centre": "மையம்",
    "Family": "குடும்ப",
    "Community": "சமூக",
    "Health": "ஆரோக்கிய",
    "Singapore": "சிங்கப்பூர்",
}

_CONSONANT_TA: dict[str, str] = {
    "b": "ப", "c": "ச", "d": "ட", "f": "ஃப", "g": "க", "h": "ஹ", "j": "ஜ", "k": "க",
    "l": "ல", "m": "ம", "n": "ந", "p": "ப", "q": "க", "r": "ர", "s": "ச", "t": "ட",
    "v": "வ", "w": "வ", "x": "க்ஸ்", "y": "ய", "z": "ஸ",
}


def _latin_word_to_ta(word: str) -> str:
    clean = word.strip()
    if not clean:
        return ""
    if clean in _LATIN_TO_TA:
        return _LATIN_TO_TA[clean]
    if any("\u0b80" <= ch <= "\u0bff" for ch in clean):
        return clean
    out: list[str] = []
    for ch in clean.lower():
        if ch in _CONSONANT_TA:
            out.append(_CONSONANT_TO_TAMIL_OR_VOWEL(ch))
    return "".join(out) or clean


def _CONSONANT_TO_TAMIL_OR_VOWEL(ch: str) -> str:
    return _CONSONANT_TA.get(ch, "")


def _translate_zh_stem(stem: str, lang: str) -> list[str]:
    """Translate or romanize a Chinese venue stem into spaced tokens for en/ms/ta."""
    parts: list[str] = []
    i = 0
    sorted_tokens = sorted(_PLACE_TOKEN_GROUPS, key=lambda g: len(g["zh"]), reverse=True)
    while i < len(stem):
        if stem[i].isspace():
            i += 1
            continue
        matched = False
        for grp in sorted_tokens:
            tok = grp["zh"]
            if stem.startswith(tok, i):
                parts.append(grp.get(lang, grp["en"]))
                i += len(tok)
                matched = True
                break
        if matched:
            continue
        ch = stem[i]
        if "\u4e00" <= ch <= "\u9fff":
            latin = _ZH_CHAR_LATIN.get(ch, "")
            if latin:
                parts.append(_latin_word_to_ta(latin) if lang == "ta" else latin)
            i += 1
        else:
            j = i
            while j < len(stem) and not ("\u4e00" <= stem[j] <= "\u9fff") and not stem[j].isspace():
                j += 1
            parts.append(stem[i:j])
            i = j
    return [p for p in parts if p]


def tr_venue_text(venue: str, language: str) -> str:
    """Offline fallback translation for clinic/hospital/venue names across en/zh/ms/ta."""
    clean = (venue or "").strip()
    if not clean:
        return clean
    lang = normalize_lang(language)

    exact = tr_todo_text(clean, lang)
    if exact != clean:
        return exact

    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", clean))
    has_tamil = bool(re.search(r"[\u0b80-\u0bff]", clean))

    if has_cjk:
        if lang == "zh":
            return clean
        matched_suffix: dict[str, str] | None = None
        stem = clean
        for zh_suf, suf_map in _ZH_VENUE_SUFFIXES:
            if clean.endswith(zh_suf):
                matched_suffix = suf_map
                stem = clean[: -len(zh_suf)].strip()
                break
        has_known_place = any(grp["zh"] in clean for grp in _PLACE_TOKEN_GROUPS)
        if not matched_suffix and not has_known_place:
            return clean
        stem_tokens = _translate_zh_stem(stem, lang)
        suffix_word = matched_suffix[lang] if matched_suffix else ""
        if lang == "ms" and suffix_word:
            tokens = [suffix_word, *stem_tokens]
        else:
            tokens = [*stem_tokens, *([suffix_word] if suffix_word else [])]
        result = " ".join(tok for tok in tokens if tok).strip()
        return result or clean

    # Normalize common Tamil/Malay/English venue patterns cleanly across all 4 languages
    if has_tamil or lang in ("en", "zh", "ms", "ta"):
        working = clean
        # Normalize common Tamil ASR venue spacing/spellings before suffix lookup
        working = working.replace("போலி கிளினிக்", "பாலிகிளினிக்").replace("பாலி கிளினிக்", "பாலிகிளினிக்")
        working = working.replace("மருத்துவ மனை", "மருத்துவமனை")
        working = working.replace("தெமோசி", "டொமாசெக்")
        facility_hit: dict[str, str] | None = None
        for _, suf_map in _ZH_VENUE_SUFFIXES:
            for src_lang in ("en", "ms", "ta"):
                cand = suf_map[src_lang]
                if src_lang == "ta":
                    pat_end = re.compile(rf"(?:^|(?<=\s)){re.escape(cand)}(?:விற்கு|த்தில்|த்திற்கு|கில்|க்குச்|க்கு|வில்|யில்|லில்|ில்|ல்)?$")
                    pat_start = re.compile(rf"^{re.escape(cand)}(?=\s|$)")
                else:
                    pat_end = re.compile(rf"\b{re.escape(cand)}$", flags=re.IGNORECASE)
                    pat_start = re.compile(rf"^{re.escape(cand)}\b", flags=re.IGNORECASE)
                if pat_end.search(working):
                    facility_hit = suf_map
                    working = pat_end.sub("", working).strip(" ,-")
                    break
                if pat_start.search(working):
                    facility_hit = suf_map
                    working = pat_start.sub("", working).strip(" ,-")
                    break
            if facility_hit:
                break

        stem_out = working
        for grp in _PLACE_TOKEN_GROUPS:
            for src_lang in ("en", "ms", "ta"):
                if grp[src_lang].lower() == stem_out.lower():
                    stem_out = grp[lang]
                    break
        if facility_hit:
            if lang == "zh":
                return f"{stem_out}{facility_hit['zh']}".strip()
            if lang == "ms":
                return f"{facility_hit['ms']} {stem_out}".strip()
            if lang == "ta":
                return f"{stem_out} {facility_hit['ta']}".strip()
            return f"{stem_out} {facility_hit['en']}".strip()

    return clean


def tr_inline_terms(text: str, language: str) -> str:
    """Replace known clinic/hospital/health phrases inline within a sentence into target language."""
    clean = (text or "").strip()
    if not clean:
        return clean
    lang = normalize_lang(language)

    candidates: list[tuple[str, str]] = []
    for grp in TODO_TERM_GROUPS:
        target = grp.get(lang)
        if not target:
            continue
        for src_lang, val in grp.items():
            if src_lang == lang or not val:
                continue
            # Restrict inline substitution to multi-word or distinctive terms (>= 6 chars / >= 2 CJK)
            is_cjk = bool(re.search(r"[\u4e00-\u9fff]", val))
            if (is_cjk and len(val) >= 2) or (" " in val) or ("-" in val) or len(val) >= 6:
                candidates.append((val, target))

    for place_grp in _PLACE_TOKEN_GROUPS:
        target_p = place_grp.get(lang)
        if not target_p:
            continue
        for suf_zh, suf_map in _ZH_VENUE_SUFFIXES:
            target_full = (
                f"{target_p}{suf_map['zh']}"
                if lang == "zh"
                else (f"{suf_map['ms']} {target_p}" if lang == "ms" else f"{target_p} {suf_map[lang]}")
            )
            for src_lang in ("en", "zh", "ms", "ta"):
                if src_lang == lang:
                    continue
                src_p = place_grp.get(src_lang, "")
                if not src_p:
                    continue
                src_full = (
                    f"{src_p}{suf_map['zh']}"
                    if src_lang == "zh"
                    else (f"{suf_map['ms']} {src_p}" if src_lang == "ms" else f"{src_p} {suf_map[src_lang]}")
                )
                candidates.append((src_full, target_full))

    seen: set[str] = set()
    ordered: list[tuple[str, str]] = []
    for src, tgt in sorted(candidates, key=lambda kv: len(kv[0]), reverse=True):
        key = src.lower()
        if key in seen or src == tgt:
            continue
        seen.add(key)
        ordered.append((src, tgt))

    out = clean
    for src, tgt in ordered:
        if re.search(r"^[A-Za-z0-9]", src):
            out = re.sub(rf"\b{re.escape(src)}\b", lambda _m, rep=tgt: rep, out, flags=re.IGNORECASE)
        else:
            out = out.replace(src, tgt)
    return out