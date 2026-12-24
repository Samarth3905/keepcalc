"""Generate crawlable static SEO HTML pages, sitemap.xml, and robots.txt for KeepCalc.

Run: python build_seo.py
"""

from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape as xml_esc

BASE_URL = "https://keepcalc.me"
ASSET_VERSION = "20261224b"
ROOT = Path(__file__).parent


def rel_prefix(slug: str) -> str:
    """Compute relative path prefix back to site root so links work on any host or subpath."""
    if not slug:
        return "./"
    depth = len([p for p in slug.strip("/").split("/") if p])
    return "../" * depth


COMMON_FOOTER_LINKS = {
    "Freelance Tax & GST": [
        ("Freelance Tax Hub", "freelance-tax/"),
        ("India 44ADA & GST Exporter", "freelance-tax/india-44ada/"),
        ("India Domestic + 18% GST", "freelance-tax/india-domestic-gst/"),
        ("India Regular Books (>₹75L)", "freelance-tax/india-regular-books/"),
        ("US 1099 Self-Employment (2026)", "freelance-tax/us-1099/"),
        ("US 1099 · California (9.3%)", "freelance-tax/us-1099-california/"),
        ("US 1099 · Texas (0% State)", "freelance-tax/us-1099-texas/"),
        ("US 1099 · New York (6.85%)", "freelance-tax/us-1099-new-york/"),
        ("US 1099 · Florida (0% State)", "freelance-tax/us-1099-florida/"),
        ("UK Sole Trader & Class 4 NI", "freelance-tax/uk-sole-trader/"),
        ("UK £115k Tax Trap (60% Band)", "freelance-tax/uk-higher-rate/"),
    ],
    "SaaS Pricing & Margin": [
        ("SaaS Margin Hub", "saas-margin/"),
        ("AI SaaS / API Wrapper Margin", "saas-margin/ai-api-wrapper/"),
        ("B2B Micro-SaaS Unit Economics", "saas-margin/b2b-micro-saas/"),
        ("High-Volume AI (Thin Margin)", "saas-margin/usage-heavy/"),
        ("B2B Team SaaS ($299/mo)", "saas-margin/b2b-enterprise/"),
        ("Shopify / App Store Plugin (15%)", "saas-margin/marketplace-app/"),
    ],
    "Cross-Border VAT & Duties": [
        ("Landed Cost & Duties Hub", "import-duties/"),
        ("India → US Etsy & Shopify", "import-duties/india-to-us/"),
        ("India → UK (£135 Rule)", "import-duties/india-to-uk/"),
        ("India → EU IOSS (€150 + €3)", "import-duties/india-to-eu/"),
        ("China → UK Shopify (£135 Rule)", "import-duties/china-to-uk/"),
        ("China → EU IOSS (€150 + €3 Fee)", "import-duties/china-to-eu/"),
        ("China → US (High Tariff)", "import-duties/china-to-us/"),
        ("US → UK Shopify D2C", "import-duties/us-to-uk/"),
    ],
}

CALC_CONFIG = {
    "freelance": {
        "base_slug": "freelance-tax/",
        "nav_label": "Freelance Tax",
        "presets": [
            ("india-44ada", "🇮🇳 India 44ADA", "freelance-tax/india-44ada/"),
            ("india-domestic-gst", "🇮🇳 Domestic GST", "freelance-tax/india-domestic-gst/"),
            ("us-1099-california", "🇺🇸 US · CA", "freelance-tax/us-1099-california/"),
            ("us-1099-texas", "🇺🇸 US · TX (0%)", "freelance-tax/us-1099-texas/"),
            ("uk-sole-trader", "🇬🇧 UK Sole", "freelance-tax/uk-sole-trader/"),
            ("uk-higher-rate", "🇬🇧 UK £115k", "freelance-tax/uk-higher-rate/"),
        ],
        "bridge": (
            "Turning freelance services into a product?",
            "Model SaaS gross margin, AI/API COGS, and LTV:CAC using your current monthly income goal.",
            "Open SaaS Margin Calculator →",
            "saas-margin/",
        ),
        "partners": [
            ("Accounting Software", "Cloud bookkeeping & invoicing", "Compare tools that auto-track deductible expenses, GST/VAT invoices, and quarterly tax reserves.", "Compare tools →", "#partner-accounting"),
            ("Lead Gen · Tax Pros", "Match with a CA / CPA", "Get a flat-fee review on Section 44ADA, LUT filing, S-Corp elections, or UK pension tapering.", "Request review →", "#partner-cpa"),
            ("FX & Multi-Currency", "Cut 2–4% bank wire spreads", "Save thousands a year receiving USD/GBP/EUR freelance payouts at near-mid-market FX rates.", "Compare payout rates →", "#partner-fx"),
        ],
        "formulas": [
            "<strong>India FY 2026–27 (New Regime):</strong> 0% to ₹4L · 5% (₹4–8L) · 10% (₹8–12L) · 15% (₹12–16L) · 20% (₹16–20L) · 25% (₹20–24L) · 30% above ₹24L. Section 87A rebate up to ₹60,000 for taxable income ≤ ₹12L, plus 4% Health &amp; Education Cess.",
            "<strong>Section 44ADA:</strong> Taxable income = <code>50% × gross receipts</code> (cap ₹50L, or ₹75L if ≥95% digital). GST registration threshold for services is ₹20L; exports qualify for 0% GST under LUT (Form RFD-11).",
            "<strong>US 2026 Single Filer:</strong> SE tax = <code>15.3% × (92.35% × net profit)</code> with Social Security capped at $184,500; deduct half SE tax + $16,100 standard deduction + simplified QBI estimate.",
            "<strong>UK 2026/27:</strong> Personal Allowance £12,570 (tapered £1 per £2 over £100k), Income Tax 20% / 40% / 45%, Class 4 NI 6% (£12,570–£50,270) and 2% above £50,270. VAT registration threshold £90,000.",
        ],
        "sources": [
            "India Income Tax Department (FY 2026–27 slabs &amp; 44ADA) &amp; CBIC GST LUT rules",
            "IRS 2026 federal tax brackets, standard deduction &amp; Social Security wage base",
            "HMRC GOV.UK 2026/27 Income Tax bands &amp; Class 4 National Insurance rates",
        ],
        "faqs": [
            ("Do Indian freelancers exporting services under ₹20 lakh need GST registration?", "No. Under Notification No. 10/2017-Integrated Tax, service exporters below ₹20 lakh aggregate annual turnover are exempt from mandatory GST registration. Once you cross ₹20 lakh, register for GST and file Form RFD-11 (LUT) to export at 0% GST."),
            ("What is the Section 44ADA turnover limit for 2026?", "Eligible professionals can declare 50% of gross receipts as taxable income up to ₹50 lakh, or up to ₹75 lakh when at least 95% of receipts are received via digital banking channels."),
            ("How does reverse rate calculation work?", "Switch to 'Target Net → Rate to Charge'. KeepCalc solves backwards through progressive tax brackets, self-employment tax, and fees to show the exact annual billing and hourly/day rate required to hit your take-home goal."),
            ("Can I embed this calculator on my blog or client portal?", "Yes. Click 'Embed Widget' below the results to copy a responsive iframe snippet with your pre-selected jurisdiction and inputs."),
        ],
    },
    "saas": {
        "base_slug": "saas-margin/",
        "nav_label": "SaaS Margin",
        "presets": [
            ("ai-api-wrapper", "🤖 AI SaaS", "saas-margin/ai-api-wrapper/"),
            ("b2b-micro-saas", "🏢 Micro-SaaS", "saas-margin/b2b-micro-saas/"),
            ("usage-heavy", "⚡ Thin-Margin AI", "saas-margin/usage-heavy/"),
            ("b2b-enterprise", "💼 Team $299", "saas-margin/b2b-enterprise/"),
            ("marketplace-app", "🛒 App Store 15%", "saas-margin/marketplace-app/"),
        ],
        "bridge": (
            "Paying yourself from this SaaS profit?",
            "Send your projected annual operating profit straight into the Freelance Tax & GST calculator to see net take-home pay.",
            "Estimate Tax on This Profit →",
            "freelance-tax/us-1099/",
        ),
        "partners": [
            ("Billing & Merchant of Record", "Compare Stripe vs. MoR fees", "Understand when a Merchant of Record beats DIY global VAT/sales-tax compliance on international SaaS plans.", "Compare fees →", "#partner-billing"),
            ("LLM Cost Optimization", "Lower AI token COGS", "Route lightweight prompts to smaller models and cache repeat queries to lift gross margin by 15–25 points.", "Explore tips →", "#partner-llm"),
            ("Embedded ROI Calculators", "Turn pricing into leads", "Want a custom white-label pricing or ROI calculator embedded directly on your SaaS marketing site?", "Request custom build →", "#partner-widget"),
        ],
        "formulas": [
            "<strong>Gross Margin %:</strong> <code>(Price − Variable COGS) / Price</code>, where Variable COGS = AI/API + Hosting + Support + Payment fees.",
            "<strong>Gross LTV:</strong> <code>Gross Profit per Customer × (1 / Monthly Churn Rate)</code>.",
            "<strong>CAC Payback (Months):</strong> <code>CAC / Monthly Gross Profit per Customer</code> (healthy B2B benchmark: ≤12 months).",
            "<strong>Break-Even Customers:</strong> <code>ceil(Fixed Monthly Overhead / Gross Profit per Customer)</code>.",
        ],
        "sources": [
            "SaaS gross margin benchmarks (75–85% traditional SaaS; 55–72% AI-intensive apps)",
            "Stripe standard processing baseline (2.9% + $0.30 domestic card)",
        ],
        "faqs": [
            ("What is a healthy gross margin for an AI SaaS wrapper?", "Traditional software targets 75–85% gross margins. AI-powered apps with ongoing LLM, image, or voice API spend typically run between 55% and 72%—if yours dips below 55%, add usage caps, cheaper model routing, or a higher base tier."),
            ("Why use Gross Profit instead of Revenue in LTV:CAC?", "Using raw MRR overstates LTV, especially when AI token or support costs are significant. Gross-margin-adjusted LTV shows the true cash each customer contributes toward acquisition and overhead."),
            ("Should I offer a 20% annual billing discount?", "Check the 'Annual disc. margin' readout inside the 3-tier comparison box. Because discounts cut revenue while your variable COGS stay fixed, a 20% discount compresses gross margin more than 20% on AI-heavy plans."),
        ],
    },
    "duties": {
        "base_slug": "import-duties/",
        "nav_label": "Import Duties",
        "presets": [
            ("india-to-us", "🇮🇳→🇺🇸 India→US", "import-duties/india-to-us/"),
            ("india-to-uk", "🇮🇳→🇬🇧 India→UK", "import-duties/india-to-uk/"),
            ("india-to-eu", "🇮🇳→🇪🇺 India→EU", "import-duties/india-to-eu/"),
            ("china-to-uk", "🇨🇳→🇬🇧 China→UK", "import-duties/china-to-uk/"),
            ("china-to-eu", "🇨🇳→🇪🇺 China→EU", "import-duties/china-to-eu/"),
            ("china-to-us", "🇨🇳→🇺🇸 China→US", "import-duties/china-to-us/"),
        ],
        "bridge": (
            "Wondering what you keep after personal income tax?",
            "Carry your projected annual seller profit into the Freelance Tax & GST calculator to plan your tax reserve.",
            "Calculate Tax Reserve →",
            "freelance-tax/india-44ada/",
        ),
        "partners": [
            ("Freight & 3PL Fulfillment", "Lower per-parcel landed cost", "Compare DDP couriers and regional 3PL warehousing to beat rising single-parcel customs fees.", "Compare quotes →", "#partner-3pl"),
            ("Cross-Border FX Accounts", "Stop losing 2.5–3.5% on payouts", "Receive Etsy, Amazon, or Shopify payouts in USD/GBP/EUR and convert at tighter FX spreads.", "Compare FX →", "#partner-fx"),
            ("VAT / IOSS & Customs Brokers", "Automate UK/EU compliance", "Get matched with an IOSS intermediary or UK VAT registration partner for hassle-free border clearance.", "Get matched →", "#partner-vat"),
        ],
        "formulas": [
            "<strong>CIF Value:</strong> <code>Product Cost (FOB) + International Shipping &amp; Insurance</code>.",
            "<strong>Import Duty &amp; Entry:</strong> <code>(CIF × Duty Rate %) + Flat Customs / Brokerage Fee</code>.",
            "<strong>Break-Even Price:</strong> <code>(Landed Cost + Seller-Absorbed VAT) / (1 − Marketplace % − FX Spread %)</code>.",
            "<strong>Net Profit per Order:</strong> <code>Retail Price − Landed Cost − Absorbed VAT − Marketplace Fees − FX Spread</code>.",
        ],
        "sources": [
            "US CBP commercial de minimis ($800) suspension status &amp; HTS entry guidance (2026)",
            "EU IOSS €150 VAT framework &amp; interim €3 flat customs parcel measure (2026)",
            "HMRC UK £135 consignment VAT point-of-sale threshold rules",
        ],
        "faqs": [
            ("Is the US $800 de minimis exemption still available for small sellers in 2026?", "No. The commercial Section 321 $800 de minimis exemption is suspended globally, so direct-to-consumer commercial parcels require customs entry and applicable HTS duties. Build duty and entry fees into your retail price."),
            ("How does the UK £135 VAT threshold affect my Shopify or Etsy store?", "For B2C orders valued at £135 or less, UK VAT (20%) is collected at checkout (by the marketplace or via your own UK VAT registration) rather than at the border. Orders over £135 face standard border VAT and customs duties."),
            ("What is the EU IOSS €150 rule and the €3 flat duty?", "The EU's Import One-Stop Shop (IOSS) lets sellers collect destination VAT at checkout on consignments up to €150 for smooth clearance. Budget separately for EU flat customs duty measures on low-value parcels."),
        ],
    },
}

PAGES = [
    # Hub
    {
        "slug": "",
        "type": "hub",
        "title": "KeepCalc — Business, Freelance & Seller Profit Calculators (2026)",
        "description": "Free interactive 2026 calculators for freelancers, SaaS founders, and cross-border sellers. Calculate tax & GST take-home, SaaS/AI margins, and VAT & import duties — with shareable links and free embed widgets.",
    },
    # Freelance Tax
    {
        "slug": "freelance-tax/",
        "type": "calc",
        "calc": "freelance",
        "preset": "india-44ada",
        "title": "Freelance Tax & GST Calculator (2026) — India, US & UK | KeepCalc",
        "description": "Interactive 2026 freelance tax & GST calculator with India Section 44ADA, US 1099 self-employment tax, UK sole trader Class 4 NI, and reverse hourly rate mode.",
        "h1": "Freelance Tax & GST Calculator",
        "subtitle": "See what you actually take home after income tax, self-employment tax, GST/VAT thresholds, and payment fees — or reverse-solve the hourly rate you need to charge.",
    },
    {
        "slug": "freelance-tax/india-44ada/",
        "type": "calc",
        "calc": "freelance",
        "preset": "india-44ada",
        "title": "India Freelance Tax Calculator FY 2026–27 (Section 44ADA & GST LUT) | KeepCalc",
        "description": "Calculate FY 2026–27 New Regime tax under Section 44ADA (50% presumptive), Section 87A ₹12L rebate, ₹20L GST threshold, and 0% LUT export status.",
        "h1": "India Freelance Tax & 44ADA Calculator (FY 2026–27)",
        "subtitle": "Updated New Regime slabs, ₹12L Section 87A rebate, ₹50L/₹75L Section 44ADA caps, and GST ₹20L / LUT export compliance.",
    },
    {
        "slug": "freelance-tax/india-domestic-gst/",
        "type": "calc",
        "calc": "freelance",
        "preset": "india-domestic-gst",
        "title": "India Domestic Freelancer Tax & 18% GST Calculator (FY 2026–27) | KeepCalc",
        "description": "Estimate net take-home pay for Indian domestic consultants billing local clients with 18% GST plus Section 44ADA vs. regular books tax comparison.",
        "h1": "India Domestic Freelancer Tax & 18% GST Calculator",
        "subtitle": "See pass-through 18% GST invoicing alongside FY 2026–27 Section 44ADA vs. regular books tax savings.",
    },
    {
        "slug": "freelance-tax/india-regular-books/",
        "type": "calc",
        "calc": "freelance",
        "preset": "india-regular-books",
        "title": "India High-Income Freelancer Tax Calculator (>₹75L Regular Books) | KeepCalc",
        "description": "Model FY 2026–27 tax when turnover crosses the ₹75L Section 44ADA limit — regular expense deductions, surcharge, 4% cess, and GST compliance.",
        "h1": "India Freelance Tax Calculator — Regular Books (>₹75L)",
        "subtitle": "Built for solo agencies and senior consultants above Section 44ADA limits deducting actual business expenses.",
    },
    {
        "slug": "freelance-tax/us-1099/",
        "type": "calc",
        "calc": "freelance",
        "preset": "us-1099",
        "title": "US 1099 Freelance Tax Calculator (2026) — SE Tax & Quarterly Estimates | KeepCalc",
        "description": "Estimate 2026 federal income tax, 15.3% self-employment tax ($184,500 Social Security cap), Solo 401(k) deductions, state tax, and IRS quarterly 1040-ES payments.",
        "h1": "US 1099 & Self-Employment Tax Calculator (2026)",
        "subtitle": "Includes 2026 single filer brackets, $16,100 standard deduction, $184,500 Social Security wage base, and S-Corp quick check.",
    },
    {
        "slug": "freelance-tax/us-1099-california/",
        "type": "calc",
        "calc": "freelance",
        "preset": "us-1099-california",
        "title": "California 1099 Freelance Tax Calculator (2026) — 9.3% State Tax | KeepCalc",
        "description": "Calculate 2026 California independent contractor taxes: federal, 15.3% SE tax, estimated 9.3% CA state tax, Solo 401(k) deductions, and S-Corp check.",
        "h1": "California 1099 Self-Employment Tax Calculator (2026)",
        "subtitle": "Pre-filled with California's ~9.3% marginal bracket so you set aside enough every quarter.",
    },
    {
        "slug": "freelance-tax/us-1099-texas/",
        "type": "calc",
        "calc": "freelance",
        "preset": "us-1099-texas",
        "title": "Texas 1099 Freelance Tax Calculator (2026) — 0% State Income Tax | KeepCalc",
        "description": "Calculate 2026 Texas contractor take-home pay with 0% state income tax, federal brackets, 15.3% SE tax, and quarterly 1040-ES set-asides.",
        "h1": "Texas 1099 Self-Employment Tax Calculator (2026)",
        "subtitle": "No state income tax — see exact federal + SE tax reserves and reverse hourly rate.",
    },
    {
        "slug": "freelance-tax/us-1099-new-york/",
        "type": "calc",
        "calc": "freelance",
        "preset": "us-1099-new-york",
        "title": "New York 1099 Freelance Tax Calculator (2026) | KeepCalc",
        "description": "Estimate 2026 New York freelancer taxes including federal income tax, self-employment tax, estimated 6.85% NY state tax, and Solo 401(k) deductions.",
        "h1": "New York 1099 Self-Employment Tax Calculator (2026)",
        "subtitle": "Pre-filled with NY state tax estimate (add ~3.8% in the slider if you live inside NYC).",
    },
    {
        "slug": "freelance-tax/us-1099-florida/",
        "type": "calc",
        "calc": "freelance",
        "preset": "us-1099-florida",
        "title": "Florida 1099 Freelance Tax Calculator (2026) — 0% State Tax | KeepCalc",
        "description": "Free 2026 Florida 1099 contractor tax calculator with 0% state income tax, Social Security wage cap, and quarterly IRS payments.",
        "h1": "Florida 1099 Self-Employment Tax Calculator (2026)",
        "subtitle": "Florida has 0% state income tax — plan exact federal and self-employment quarterly reserves.",
    },
    {
        "slug": "freelance-tax/uk-sole-trader/",
        "type": "calc",
        "calc": "freelance",
        "preset": "uk-sole-trader",
        "title": "UK Sole Trader Tax Calculator 2026/27 (Class 4 NI & £90k VAT) | KeepCalc",
        "description": "Free 2026/27 UK self-employed tax calculator with Personal Allowance tapering above £100k, Class 4 National Insurance (6%/2%), SIPP pension relief, and £90k VAT meter.",
        "h1": "UK Sole Trader & Class 4 NI Calculator (2026/27)",
        "subtitle": "Spot the £100k–£125,140 tax trap, model SIPP pension relief, and track the £90,000 VAT registration threshold.",
    },
    {
        "slug": "freelance-tax/uk-higher-rate/",
        "type": "calc",
        "calc": "freelance",
        "preset": "uk-higher-rate",
        "title": "UK £100k–£125k Tax Trap Calculator (2026/27 Sole Trader & SIPP) | KeepCalc",
        "description": "See how UK Personal Allowance tapering creates a 60%+ marginal tax trap between £100k and £125,140 — and model SIPP pension contributions to restore it.",
        "h1": "UK £100k–£125,140 Tax Trap Calculator (2026/27)",
        "subtitle": "Drag the SIPP pension slider to see how quickly you restore your £12,570 tax-free Personal Allowance.",
    },
    # SaaS Margin
    {
        "slug": "saas-margin/",
        "type": "calc",
        "calc": "saas",
        "preset": "ai-api-wrapper",
        "title": "SaaS Pricing & Gross Margin Calculator (2026) — AI COGS & LTV:CAC | KeepCalc",
        "description": "Model SaaS unit economics with AI/LLM token COGS, Stripe fees, infra, churn, LTV:CAC, CAC payback, break-even customers, and 3-tier margin checks.",
        "h1": "SaaS Pricing & Unit Economics Calculator",
        "subtitle": "Find your true gross margin after AI/API usage, hosting, support, and Stripe fees — plus LTV:CAC, payback months, and 3-tier pricing checks.",
    },
    {
        "slug": "saas-margin/ai-api-wrapper/",
        "type": "calc",
        "calc": "saas",
        "preset": "ai-api-wrapper",
        "title": "AI SaaS Margin Calculator — Model LLM Token & API COGS | KeepCalc",
        "description": "Calculate real gross margins for AI SaaS apps and API wrappers. Factor token spend per user, churn, annual discounts, and payment fees before locking in pricing.",
        "h1": "AI SaaS & API Wrapper Margin Calculator",
        "subtitle": "Token and GPU costs crush traditional 80% SaaS assumptions. Stress-test per-user AI spend, tier pricing, and annual discounts.",
    },
    {
        "slug": "saas-margin/b2b-micro-saas/",
        "type": "calc",
        "calc": "saas",
        "preset": "b2b-micro-saas",
        "title": "B2B Micro-SaaS Pricing & Payback Calculator | KeepCalc",
        "description": "Estimate MRR, ARR, break-even customer count, CAC payback months, and operating profit for bootstrapped B2B micro-SaaS businesses.",
        "h1": "B2B Micro-SaaS Pricing & Margin Calculator",
        "subtitle": "Check how pricing, low churn, and acquisition cost interact so you can reach profitability with fewer customers.",
    },
    {
        "slug": "saas-margin/usage-heavy/",
        "type": "calc",
        "calc": "saas",
        "preset": "usage-heavy",
        "title": "High-Volume AI App Margin Calculator — Fix Razor-Thin Margins | KeepCalc",
        "description": "Stress-test low-ARPU AI apps ($19/mo) with heavy token spend and high churn to find the price point or model-routing savings needed to hit 65%+ margins.",
        "h1": "High-Volume AI App Margin Calculator",
        "subtitle": "See how fast $7.50/user API bills and 7% churn erode a $19/mo subscription — and test higher tiers immediately.",
    },
    {
        "slug": "saas-margin/b2b-enterprise/",
        "type": "calc",
        "calc": "saas",
        "preset": "b2b-enterprise",
        "title": "B2B Team SaaS ($299/mo) Unit Economics Calculator | KeepCalc",
        "description": "Model higher-ACV B2B team SaaS pricing, CAC payback months, LTV:CAC, and support COGS before hiring sales or scaling paid ads.",
        "h1": "B2B Team SaaS Unit Economics Calculator",
        "subtitle": "Higher ticket prices ($299/mo) and low churn give you room for paid acquisition — verify your payback window.",
    },
    {
        "slug": "saas-margin/marketplace-app/",
        "type": "calc",
        "calc": "saas",
        "preset": "marketplace-app",
        "title": "Shopify & App Store Plugin Margin Calculator (15% Revenue Share) | KeepCalc",
        "description": "Calculate true net margins for Shopify, Atlassian, Slack, and Apple App Store apps factoring 15% platform revenue share, support, and churn.",
        "h1": "App Store & Marketplace Plugin Margin Calculator",
        "subtitle": "Pre-filled with a 15% marketplace revenue share so you see true unit economics after platform fees.",
    },
    # Import Duties
    {
        "slug": "import-duties/",
        "type": "calc",
        "calc": "duties",
        "preset": "india-to-us",
        "title": "Cross-Border VAT & Import Duties Calculator (2026) | KeepCalc",
        "description": "Calculate landed cost, import duties, VAT/GST, marketplace fees, FX spread, and net profit per order across US, UK, and EU corridors with 2026 parcel rules.",
        "h1": "Cross-Border VAT & Import Duties Calculator",
        "subtitle": "Know your true landed cost and net profit per parcel across US, UK, and EU corridors — updated for 2026 de minimis, IOSS, and £135 VAT rules.",
    },
    {
        "slug": "import-duties/india-to-us/",
        "type": "calc",
        "calc": "duties",
        "preset": "india-to-us",
        "title": "India to US Import Duty & Landed Cost Calculator (2026) | KeepCalc",
        "description": "Estimate Etsy, Amazon & Shopify seller profit shipping from India to the USA in 2026. Factors HTS duties (post-$800 de minimis), shipping, fees, and FX spread.",
        "h1": "India → US Import Duty & Seller Profit Calculator (2026)",
        "subtitle": "Plan pricing for Etsy, Shopify, and Amazon US after the commercial $800 de minimis suspension, shipping, marketplace fees, and FX spreads.",
    },
    {
        "slug": "import-duties/china-to-uk/",
        "type": "calc",
        "calc": "duties",
        "preset": "china-to-uk",
        "title": "China to UK VAT & Import Duty Calculator (£135 Rule) | KeepCalc",
        "description": "Calculate UK landed cost and Shopify/marketplace margins shipping from China. Built-in £135 VAT point-of-sale threshold detection.",
        "h1": "China → UK VAT & Duties Calculator (£135 Rule)",
        "subtitle": "Automatically checks whether your order falls under the UK £135 point-of-sale VAT rule or triggers border duties.",
    },
    {
        "slug": "import-duties/china-to-eu/",
        "type": "calc",
        "calc": "duties",
        "preset": "china-to-eu",
        "title": "China to EU IOSS VAT & Duties Calculator (€150 + €3 Fee) | KeepCalc",
        "description": "Estimate EU landed cost and net order margin with €150 IOSS VAT handling, 2026 €3 flat customs parcel fee, marketplace fees, and FX spread.",
        "h1": "China → EU IOSS VAT & Duties Calculator (2026)",
        "subtitle": "Check €150 IOSS eligibility, include the €3 flat customs fee, and calculate break-even pricing before running ads.",
    },
    {
        "slug": "import-duties/india-to-uk/",
        "type": "calc",
        "calc": "duties",
        "preset": "india-to-uk",
        "title": "India to UK Import Duty & VAT Calculator (£135 Rule) | KeepCalc",
        "description": "Calculate Etsy, Amazon UK & Shopify profit shipping from India to the UK. Includes 20% VAT-inclusive math under £135, fees, and FX spread.",
        "h1": "India → UK VAT & Duties Calculator (£135 Rule)",
        "subtitle": "Built for Indian jewelry, apparel, and craft exporters selling B2C into the UK under the £135 threshold.",
    },
    {
        "slug": "import-duties/india-to-eu/",
        "type": "calc",
        "calc": "duties",
        "preset": "india-to-eu",
        "title": "India to EU IOSS VAT & Duties Calculator (€150 + €3 Fee) | KeepCalc",
        "description": "Estimate landed cost and seller margin shipping from India to Europe with €150 IOSS checkout VAT, €3 flat parcel customs fee, and FX spread.",
        "h1": "India → EU IOSS VAT & Duties Calculator (2026)",
        "subtitle": "Avoid surprise VAT deductions on Etsy EU and Shopify orders with point-of-sale VAT math.",
    },
    {
        "slug": "import-duties/china-to-us/",
        "type": "calc",
        "calc": "duties",
        "preset": "china-to-us",
        "title": "China to US Tariff & Landed Cost Calculator (2026 Post-De Minimis) | KeepCalc",
        "description": "Calculate US landed cost shipping from China in 2026 with commercial $800 de minimis suspended — model 25%+ tariffs, entry fees, and marketplace margins.",
        "h1": "China → US Tariff & Seller Margin Calculator (2026)",
        "subtitle": "Stress-test elevated tariffs and customs entry fees per parcel now that the $800 exemption is suspended.",
    },
    {
        "slug": "import-duties/us-to-uk/",
        "type": "calc",
        "calc": "duties",
        "preset": "us-to-uk",
        "title": "US to UK Shopify VAT & Duty Calculator (£135 Threshold) | KeepCalc",
        "description": "Calculate net order margin for US D2C brands shipping to UK customers — 20% VAT-inclusive extraction under £135, FX spread, and shipping.",
        "h1": "US → UK D2C VAT & Duties Calculator (£135 Rule)",
        "subtitle": "Compare absorbed vs. buyer-paid UK VAT on Shopify orders under and over £135.",
    },
]


def header_html(prefix: str, active: str) -> str:
    def cls(name: str) -> str:
        return "nav-link active" if name == active else "nav-link"

    return f"""
  <header class="site-header">
    <div class="container header-inner">
      <a href="{prefix}" class="brand">
        <span class="brand-mark">K</span>
        <span>KeepCalc</span>
        <span class="brand-tag">2026 Rules</span>
      </a>
      <nav class="nav-links" aria-label="Primary calculators">
        <a href="{prefix}" class="{cls('hub')}">Hub</a>
        <a href="{prefix}freelance-tax/" class="{cls('freelance')}">Freelance Tax</a>
        <a href="{prefix}saas-margin/" class="{cls('saas')}">SaaS Margin</a>
        <a href="{prefix}import-duties/" class="{cls('duties')}">Import Duties</a>
      </nav>
      <div class="header-actions">
        <button type="button" class="btn btn-icon" data-theme-toggle aria-label="Toggle theme">🌙</button>
      </div>
    </div>
  </header>
"""


def directory_html(prefix: str) -> str:
    cols = []
    for heading, links in COMMON_FOOTER_LINKS.items():
        li = "".join(f'<li><a href="{prefix}{href}">{label}</a></li>' for label, href in links)
        cols.append(f'<div class="dir-col"><h4>{heading}</h4><ul>{li}</ul></div>')
    return f"""
  <section class="seo-directory" aria-label="Calculator directory">
    <div class="container" style="padding:0;">
      <h2 class="section-heading">Explore pre-filled calculator scenarios</h2>
      <div class="dir-grid">{''.join(cols)}</div>
    </div>
  </section>
"""


def footer_html(prefix: str) -> str:
    return f"""
  <footer class="site-footer">
    <div class="container footer-inner">
      <div><strong>KeepCalc</strong> · Free interactive calculators for freelancers, founders &amp; small sellers.</div>
      <div>Educational estimates only — not tax, legal, or customs brokerage advice. Rules verified Dec 2026.</div>
    </div>
  </footer>
"""


def head_html(page: dict, prefix: str, json_ld: list[dict]) -> str:
    canonical = f"{BASE_URL}/{page['slug']}"
    ld_scripts = "\n".join(
        f'  <script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'
        for obj in json_ld
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{page['title']}</title>
  <meta name="description" content="{page['description']}" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:title" content="{page['title']}" />
  <meta property="og:description" content="{page['description']}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{canonical}" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{prefix}assets/styles.css?v={ASSET_VERSION}" />
{ld_scripts}
</head>"""


def render_hub(page: dict) -> str:
    prefix = rel_prefix(page["slug"])
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "KeepCalc",
            "url": f"{BASE_URL}/",
            "description": page["description"],
        }
    ]
    return f"""{head_html(page, prefix, ld)}
<body data-root="{prefix}">
{header_html(prefix, 'hub')}
  <main class="container">
    <section class="hub-hero">
      <span class="pill pill-fresh"><span class="dot"></span> Updated for 2026 tax, SaaS &amp; customs rules</span>
      <h1>Know what you <span style="color:var(--brand)">actually keep</span> — in seconds.</h1>
      <p>Clean, interactive profit calculators built for freelancers, SaaS founders, and small cross-border sellers. No clunky spreadsheets, no outdated blog tables, no email gates.</p>
      <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
        <a href="{prefix}freelance-tax/" class="btn btn-primary">Open Freelance Tax Calculator →</a>
        <a href="{prefix}saas-margin/" class="btn">Try SaaS Margin</a>
        <a href="{prefix}import-duties/" class="btn">Try Import Duties</a>
      </div>
    </section>

    <section class="hub-grid" aria-label="Core calculators">
      <article class="hub-card">
        <div class="hub-card-icon" style="background:var(--emerald-soft);color:var(--emerald);">🧾</div>
        <h2>Freelance Tax &amp; GST</h2>
        <p>Instant take-home estimates for India (44ADA &amp; LUT), US (1099 SE tax), and UK (sole trader &amp; Class 4 NI) — plus reverse hourly rate solving.</p>
        <div class="hub-card-links">
          <a href="{prefix}freelance-tax/india-44ada/">India 44ADA</a>
          <a href="{prefix}freelance-tax/us-1099/">US 1099</a>
          <a href="{prefix}freelance-tax/uk-sole-trader/">UK Sole Trader</a>
        </div>
        <a href="{prefix}freelance-tax/" class="btn btn-primary btn-sm">Launch calculator →</a>
      </article>

      <article class="hub-card">
        <div class="hub-card-icon" style="background:var(--brand-soft);color:var(--brand);">📈</div>
        <h2>SaaS Pricing &amp; Margin</h2>
        <p>Model gross margin after AI/LLM token costs, infra, support, and payment fees. Check LTV:CAC, payback months, and 3-tier pricing margins.</p>
        <div class="hub-card-links">
          <a href="{prefix}saas-margin/ai-api-wrapper/">AI SaaS Wrapper</a>
          <a href="{prefix}saas-margin/b2b-micro-saas/">B2B Micro-SaaS</a>
        </div>
        <a href="{prefix}saas-margin/" class="btn btn-primary btn-sm">Launch calculator →</a>
      </article>

      <article class="hub-card">
        <div class="hub-card-icon" style="background:var(--amber-soft);color:var(--amber);">🌍</div>
        <h2>Cross-Border VAT &amp; Duties</h2>
        <p>Calculate true landed cost and net order margin across US, UK, and EU corridors with 2026 de minimis, IOSS €150, and UK £135 threshold alerts.</p>
        <div class="hub-card-links">
          <a href="{prefix}import-duties/india-to-us/">India → US</a>
          <a href="{prefix}import-duties/china-to-uk/">China → UK</a>
          <a href="{prefix}import-duties/china-to-eu/">China → EU</a>
        </div>
        <a href="{prefix}import-duties/" class="btn btn-primary btn-sm">Launch calculator →</a>
      </article>
    </section>

    <section class="pillars-grid" aria-label="Why KeepCalc">
      <div class="pillar-card">
        <div style="font-size:20px;">⚡</div>
        <h3>Live sliders, zero gates</h3>
        <p>Full calculations and charts render immediately with no signup or email popup blocking your numbers.</p>
      </div>
      <div class="pillar-card">
        <div style="font-size:20px;">🔗</div>
        <h3>Shareable URL state</h3>
        <p>Every slider and toggle encodes straight into the link so you can drop exact scenarios into Slack, WhatsApp, or Reddit.</p>
      </div>
      <div class="pillar-card">
        <div style="font-size:20px;">&lt;/&gt;</div>
        <h3>Embeddable widgets</h3>
        <p>One-click responsive <code>&lt;iframe&gt;</code> embed snippet lets blogs, newsletters, and agencies drop tools directly onto their site.</p>
      </div>
      <div class="pillar-card">
        <div style="font-size:20px;">🧮</div>
        <h3>Transparent 2026 math</h3>
        <p>Every page shows exact tax slabs, formula breakdowns, official rule thresholds, and exportable CSV / PDF reports.</p>
      </div>
    </section>

    {directory_html(prefix)}
  </main>
{footer_html(prefix)}
  <script type="module" src="{prefix}assets/app.js?v={ASSET_VERSION}"></script>
</body>
</html>
"""


def render_calc(page: dict) -> str:
    prefix = rel_prefix(page["slug"])
    calc_key = page["calc"]
    cfg = CALC_CONFIG[calc_key]

    presets_html = "".join(
        f'<a href="{prefix}{href}" class="preset-chip {"active" if page["slug"] == href else ""}">{label}</a>'
        for _, label, href in cfg["presets"]
    )

    bridge_title, bridge_desc, bridge_btn, bridge_href = cfg["bridge"]
    partners_html = "".join(
        f"""
        <div class="partner-card">
          <span class="partner-tag">{tag}</span>
          <h4>{title}</h4>
          <p>{desc}</p>
          <a href="{href}" class="btn btn-sm" style="align-self:flex-start;">{cta}</a>
        </div>"""
        for tag, title, desc, cta, href in cfg["partners"]
    )
    formulas_html = "".join(f"<li>{item}</li>" for item in cfg["formulas"])
    sources_html = "".join(f"<li>{item}</li>" for item in cfg["sources"])
    faqs_html = "".join(
        f'<details class="faq-item"><summary>{q}</summary><p>{a}</p></details>'
        for q, a in cfg["faqs"]
    )

    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": page["h1"],
            "url": f"{BASE_URL}/{page['slug']}",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "description": page["description"],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in cfg["faqs"]
            ],
        },
    ]

    return f"""{head_html(page, prefix, ld)}
<body data-root="{prefix}">
{header_html(prefix, calc_key)}
  <main class="container">
    <section class="page-hero">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="{prefix}">KeepCalc</a>
        <span>/</span>
        <a href="{prefix}{cfg['base_slug']}">{cfg['nav_label']}</a>
        {f'<span>/</span><span>{page["h1"]}</span>' if page["slug"] != cfg["base_slug"] else ''}
      </nav>
      <div class="hero-top-row">
        <div>
          <h1>{page['h1']}</h1>
          <p class="subtitle">{page['subtitle']}</p>
        </div>
        <div class="hero-badges-row" style="display:flex;gap:8px;flex-wrap:wrap;">
          <span class="pill pill-fresh"><span class="dot"></span> Updated Dec 2026</span>
          <span class="pill">No signup required</span>
        </div>
      </div>
      <div class="preset-strip" aria-label="Quick presets">
        <span class="preset-label">Presets</span>
        {presets_html}
      </div>
    </section>

    <section id="calc-app" data-calculator="{calc_key}" data-preset="{page['preset']}">
      <noscript>
        <div class="callout callout-amber">Enable JavaScript to use the interactive sliders and live charts.</div>
      </noscript>
    </section>

    <div class="embed-footer-bar">
      <span>Powered by <strong>KeepCalc</strong> · Free 2026 Business Calculators</span>
      <a href="{BASE_URL}/{page['slug']}" target="_blank" rel="noopener">Open full tool ↗</a>
    </div>

    <section class="bridge-card" aria-label="Next recommended calculator">
      <div>
        <h3>{bridge_title}</h3>
        <p>{bridge_desc}</p>
      </div>
      <a id="bridge-cta" href="{prefix}{bridge_href}" class="btn btn-primary">{bridge_btn}</a>
    </section>

    <section class="partner-section" aria-label="Recommended next steps">
      <div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:12px;flex-wrap:wrap;">
        <h2 class="section-heading" style="margin:0;">Recommended tools &amp; specialist help</h2>
        <button type="button" class="btn btn-sm" data-lead-trigger data-lead-topic="Free Specialist Review">Get a free review →</button>
      </div>
      <div class="partner-grid">{partners_html}</div>
    </section>

    <section class="seo-grid">
      <div class="panel">
        <h2 class="section-heading">How this is calculated (2026 assumptions)</h2>
        <ul class="formula-list">{formulas_html}</ul>
        <div class="mt-4" style="border-top:1px solid var(--border);padding-top:12px;">
          <div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--text-muted);margin-bottom:6px;">Rule references</div>
          <ul class="formula-list">{sources_html}</ul>
        </div>
      </div>
      <div>
        <h2 class="section-heading">Frequently asked questions</h2>
        <div class="faq-list">{faqs_html}</div>
      </div>
    </section>

    {directory_html(prefix)}
  </main>
{footer_html(prefix)}
  <script type="module" src="{prefix}assets/app.js?v={ASSET_VERSION}"></script>
</body>
</html>
"""


def build() -> None:
    sitemap_urls: list[str] = []
    for page in PAGES:
        out_path = ROOT / page["slug"] / "index.html" if page["slug"] else ROOT / "index.html"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        html = render_hub(page) if page["type"] == "hub" else render_calc(page)
        out_path.write_text(html, encoding="utf-8")
        sitemap_urls.append(f"{BASE_URL}/{page['slug']}")

    sitemap_items = "\n".join(
        f"  <url><loc>{xml_esc(u)}</loc><lastmod>2026-12-24</lastmod><changefreq>monthly</changefreq></url>"
        for u in sitemap_urls
    )
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{sitemap_items}
</urlset>
"""
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    robots = f"""User-agent: *
Allow: /
Sitemap: {BASE_URL}/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")
    print(f"Generated {len(PAGES)} HTML pages, sitemap.xml, and robots.txt in {ROOT}")


if __name__ == "__main__":
    build()
