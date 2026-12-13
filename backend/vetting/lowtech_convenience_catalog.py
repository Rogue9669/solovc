"""8 Low-Tech / Non-AI Buyer convenience & revenue-unlock opportunities (no fear required)."""

from __future__ import annotations

from backend.database import init_db, list_opportunities, save_opportunity
from backend.vetting.engine import _normalize_opportunity
from backend.vetting.high_edge_catalog import _card, _screened_deal

LOWTECH_CONVENIENCE_DEEP = [
    {
        "title": "WhatsApp Voice-to-Quote & Invoice Bot for Solo Tradies (Plumbers, Sparkies, Builders)",
        "tagline": "Tradies speak a 20-second WhatsApp voice note from their truck; AI sends a branded PDF quote + Stripe/PayID payment link in 15 seconds and auto-chases unpaid quotes ($69/mo).",
        "category": "Blue-Collar Admin Automation",
        "business_model": "Monthly Subscription ($49-$99/mo)",
        "scale_tier": "Venture-Scale Solo ($1M+ ARR)",
        "edge_profile": "Low-Tech / Non-AI",
        "diligence_depth": "deep_vc",
        "setup_time_label": "4-6 days",
        "time_to_first_dollar_label": "5-10 days",
        "startup_capital_usd": 200,
        "est_monthly_profit_low": 7000,
        "est_monthly_profit_high": 75000,
        "gross_margin_pct": 91,
        "payback_months": 0.3,
        "ltv_cac_ratio": 13.5,
        "human_hours_per_week": 6.0,
        "automation_ratio_pct": 94,
        "memo": {
            "executive_summary": "Solo plumbers, electricians, landscapers, painters, and handymen lose 30–50% of quoted jobs simply because they are exhausted after a 10-hour physical shift and wait 4 days to type up quotes on a laptop — by then the homeowner already hired the tradie who quoted fastest. They hate ServiceM8/Tradify/Xero mobile screens and will never learn AI prompting. Sending a 20-second WhatsApp voice note ('Quote Sarah 0412... $1,650 plus GST for switchboard upgrade, 30% deposit') that instantly fires out a clean branded PDF quote + 1-click acceptance + automatic 48-hour SMS follow-up wins them 2–5 extra jobs every month for $69/mo.",
            "problem_evidence": {
                "icp": "Solo tradespeople & 1-to-4-van trade businesses (AU, UK, US, NZ, CA) doing $150k–$1M/yr.",
                "pain_point": "Typing quotes & invoices at 9 PM on a couch is hated; slow quoting loses thousands in easy jobs every week.",
                "wtp_signal": "Winning literally ONE extra $1,200 job pays for 17 months of a $69/mo subscription.",
            },
            "market_sizing": {
                "tam": "$12B+ global field-service & trade-quoting software.",
                "sam": "10M+ solo/micro tradespeople across English-speaking markets.",
                "som": "350 tradies @ $69/mo = $24,150/mo ($290k ARR) solo.",
                "why_now": "Whisper voice transcription + structured JSON-to-PDF rendering + WhatsApp API eliminates app downloads and typing completely.",
            },
            "unit_economics": {
                "pricing_model": "Solo Tradie $59/mo | Pro (+ Auto Quote Follow-Up & Xero/QBO Sync) $99/mo",
                "cac_estimate": "$35 via 30-second Facebook/TikTok demo videos showing a tradie talking into WhatsApp from his ute",
                "ltv_estimate": "$1,500+ (20+ month daily habit retention)",
                "monthly_burn": "$120/mo (WhatsApp Cloud API, Whisper/LLM, PDF engine)",
                "breakeven_customers": "2 tradies cover fixed overhead",
            },
            "solo_ai_blueprint": {
                "human_role": "6 hrs/wk: Post real-world demo reels in trade Facebook groups, tune local tax/GST templates, maintain Xero/Stripe sync.",
                "ai_agents": [
                    {"role": "Voice-to-Structured-Quote Parser", "stack": "WhatsApp API + Whisper + LLM JSON", "task": "Turns messy accented voice notes into itemized materials, labor, GST/VAT, and deposit terms."},
                    {"role": "Instant Branded PDF & Payment Linker", "stack": "WeasyPrint + Stripe/PayID Link + SMS", "task": "Texts the homeowner a professional PDF quote with 1-tap 'Accept & Pay Deposit' button inside 15 seconds."},
                    {"role": "Polite Quote-Chaser Bot", "stack": "Scheduled SMS Follow-Up", "task": "Checks in automatically at 48 hours and Day 5 on unanswered quotes so the tradie never leaves money on the table."},
                ],
            },
            "competition": {
                "incumbents": ["ServiceM8", "Tradify", "Jobber (feature-bloated, requires typing in clunky forms)"],
                "wedge": "Zero app to install — 100% WhatsApp voice note in, branded PDF quote + auto follow-up out.",
                "moat": "Embedded daily quoting habit + client/pricing history + trade word-of-mouth.",
            },
            "gtm": {
                "channels": ["30-second TikTok/Facebook Reels demo ('Stop typing quotes at 9 PM — send a 15-sec voice note instead')", "Trade Facebook groups & local plumbing/electrical wholesalers", "Free 'Send Your First 3 Quotes Free via WhatsApp' instant trial"],
                "first_10_customers": "Film a dead-simple 25-second screen recording of a real voice note turning into a gorgeous PDF quote in 12 seconds; post in 5 AU/UK/US tradie Facebook groups with a free 3-quote WhatsApp link.",
                "validation_test_7d": "Ship the WhatsApp voice-to-PDF bot in 4 days and get 15 tradies to generate real test quotes; convert 5+ to $59/mo.",
            },
            "scorecard": _card({
                "ease_of_setup": (9.2, "WhatsApp webhook + Whisper + PDF template + Stripe ships in 4–6 days."),
                "quick_profitability": (9.4, "Seeing a voice note become a PDF quote in 12 seconds sells itself immediately."),
                "pain_intensity": (9.0, "Universal daily blue-collar annoyance tied directly to winning more jobs."),
                "willingness_to_pay": (9.1, "$59–$99/mo is pocket change vs 1 won job."),
                "solo_ai_leverage": (9.4, "94% automated voice-in -> quote-out -> follow-up."),
                "unit_economics": (9.4, "91% gross margin; ultra-sticky daily habit."),
                "distribution_clarity": (9.3, "Visual 20-second demo reels go viral effortlessly in tradie feeds."),
                "market_depth": (9.8, "Millions of non-tech solo tradespeople worldwide."),
                "timing_catalyst": (9.2, "Whisper accuracy on noisy truck-cab audio + accents finally crossed 98%."),
                "competitive_wedge": (9.3, "Zero-UI WhatsApp voice beats complex field-service apps for 1–3 person crews."),
                "retention_quality": (9.4, "Used multiple times every week = rock-solid retention."),
                "defensibility_moat": (8.0, "Pricing memory + client history + trade referral loop."),
                "platform_regulatory_resilience": (9.2, "100% clean B2B Stripe SaaS."),
                "capital_efficiency": (9.6, "~$200 startup cost."),
            }),
            "risk_critique": {
                "bear_case": "Tradies occasionally mumble custom part numbers or change prices — include a 1-tap 'Approve & Send to Client' preview message back to the tradie first so nothing goes out wrong.",
                "payment_platform_risk": "Standard Stripe subscription. Zero risk.",
                "assumption_ledger": [
                    {"assumption": "Tradies convert from free 3-quote WhatsApp trial to $59/mo at >=20%.", "risk_level": "MEDIUM", "how_to_test": "Onboard 20 tradies to the free WhatsApp bot in Week 1."},
                ],
                "kill_criteria": [
                    "Kill if < 4 of 25 trialing tradies convert to paid after using it on real jobs.",
                ],
            },
        },
        "checklist": [
            {"step": "Build WhatsApp voice note -> Whisper -> itemized PDF quote preview -> 1-tap Send to Customer flow", "done": False},
            {"step": "Add automatic 48-hour polite SMS quote follow-up", "done": False},
            {"step": "Record a 25-second live demo video and share in 5 tradie Facebook groups / TikTok", "done": False},
            {"step": "Convert first 10 solo tradies to $59–$99/mo Stripe subscriptions", "done": False},
        ],
    },
    {
        "title": "24/7 AI Missed-Call Text-Back & Booking Receptionist for Tradies, Mechanics & Salons",
        "tagline": "When a solo plumber, barber, or mechanic misses a call while working, AI texts the caller within 5 seconds, answers basic questions, and books the job automatically ($129/mo).",
        "category": "Local SMB Revenue Capture",
        "business_model": "Monthly SMB SaaS ($99-$199/mo)",
        "scale_tier": "Venture-Scale Solo ($1M+ ARR)",
        "edge_profile": "Low-Tech / Non-AI",
        "diligence_depth": "deep_vc",
        "setup_time_label": "3-5 days",
        "time_to_first_dollar_label": "5-10 days",
        "startup_capital_usd": 180,
        "est_monthly_profit_low": 7000,
        "est_monthly_profit_high": 65000,
        "gross_margin_pct": 89,
        "payback_months": 0.3,
        "ltv_cac_ratio": 12.8,
        "human_hours_per_week": 6.0,
        "automation_ratio_pct": 93,
        "memo": {
            "executive_summary": "Over 60% of inbound phone calls to solo tradies, auto mechanics, beauty salons, and dog groomers go straight to voicemail because their hands are busy — and 80% of callers hang up and dial the next Google Maps listing instead of leaving a message. Every missed call is $200–$2,000 walking out the door. A dead-simple call-forwarding webhook detects any unanswered ring after 15 seconds, instantly texts the caller ('Hey, it's Mike from Apex Plumbing — I'm on a job right now, how can I help?'), qualifies the job via conversational AI SMS, and books a slot onto the owner's calendar for $129/mo.",
            "problem_evidence": {
                "icp": "Solo tradespeople, independent mechanics, hair/nail/beauty salons, dog groomers, and local clinics without a full-time receptionist.",
                "pain_point": "Every missed call during a busy shift hands a ready-to-buy local customer straight to a competitor.",
                "wtp_signal": "Hiring a human receptionist costs $4,000/mo; paying $129/mo to catch 5+ lost jobs every week is a 20x ROI.",
            },
            "market_sizing": {
                "tam": "$20B+ global SMB telephony, answering-service, and appointment software.",
                "sam": "15M+ local service businesses worldwide without a dedicated receptionist.",
                "som": "200 local businesses @ $129/mo = $25,800/mo ($309k ARR) solo.",
                "why_now": "Conversational LLMs hold natural 2-way SMS booking threads (address, service needed, preferred time) effortlessly at <$0.03/conversation.",
            },
            "unit_economics": {
                "pricing_model": "Missed-Call AI Text-Back + Booking $129/mo | Add AI Voice Receptionist $249/mo",
                "cac_estimate": "$45 via calling local businesses yourself (any business that goes to voicemail is a live verified prospect!)",
                "ltv_estimate": "$2,100 (16+ month sticky phone-number integration)",
                "monthly_burn": "$130/mo (Twilio/Telnyx numbers & SMS, LLM API)",
                "breakeven_customers": "2 local shops cover all fixed infrastructure",
            },
            "solo_ai_blueprint": {
                "human_role": "6 hrs/wk: Close 5-minute demos with local owners, set up 2-minute conditional call-forwarding (`*61*...`), send monthly 'Jobs Rescued' ROI texts.",
                "ai_agents": [
                    {"role": "Missed-Call Mystery-Dialer Prospector", "stack": "Local Business List + Automated Outreach", "task": "Identifies local trades/salons that don't answer their Google Maps phone line and texts them proof of the missed lead."},
                    {"role": "5-Second SMS Receptionist", "stack": "Twilio/Telnyx Conditional Call Forward + LLM + Calendar API", "task": "Instantly engages every missed caller by text, gathers job details/photos, and books directly into the owner's schedule."},
                    {"role": "Weekly Revenue-Saved Digest", "stack": "Automated SMS Summary", "task": "Texts the owner every Sunday: 'Saved 9 missed calls this week — 4 booked jobs (~$2,400 est. value).'"},
                ],
            },
            "competition": {
                "incumbents": ["Live answering services ($400–$1,200/mo)", "Complex CRM suites (GoHighLevel — owners won't configure it)"],
                "wedge": "5-minute zero-dashboard setup via standard carrier conditional call forwarding — owner keeps their existing phone number!",
                "moat": "Embedded into the owner's incoming phone line + weekly proof of saved jobs.",
            },
            "gtm": {
                "channels": ["Call 50 local tradies/salons during peak work hours — when they miss your call, immediately text them: 'I just tried calling your shop and hit voicemail; imagine if I was a $500 customer...'", "Local Facebook ads targeting small business owners", "White-label partnerships with local SEO/Google Ads freelancers"],
                "first_10_customers": "Test-call 40 local plumbers, mechanics, and salons between 10 AM and 2 PM; text the ones that go to voicemail with a free 7-day missed-call rescue trial.",
                "validation_test_7d": "Build the Twilio conditional-forward -> AI SMS booking flow in 3 days and run the mystery-call outreach on 40 local businesses.",
            },
            "scorecard": _card({
                "ease_of_setup": (9.4, "Twilio missed-call webhook + conversational SMS LLM ships in 3–5 days."),
                "quick_profitability": (9.6, "Mystery-calling businesses that miss their own phone closes deals on Day 1."),
                "pain_intensity": (9.1, "Owners know firsthand they lose jobs every day while working."),
                "willingness_to_pay": (9.2, "$129/mo vs 1 saved job is an effortless yes."),
                "solo_ai_leverage": (9.3, "93% automated call-detection, SMS booking, and weekly ROI reporting."),
                "unit_economics": (9.2, "89% gross margin; long retention."),
                "distribution_clarity": (9.5, "Calling Google Maps listings literally proves who has the problem live."),
                "market_depth": (9.8, "Every non-tech local service business worldwide."),
                "timing_catalyst": (9.0, "Natural multi-turn SMS LLMs actually close bookings instead of frustrating callers."),
                "competitive_wedge": (9.0, "Zero new phone number or CRM to learn — 2-minute conditional forward setup."),
                "retention_quality": (9.2, "Once wired to missed calls, owners never disconnect a profit machine."),
                "defensibility_moat": (7.8, "Sticky telephony integration + trade-specific qualification scripts."),
                "platform_regulatory_resilience": (8.8, "Clean Stripe billing; responding to an inbound caller is transactional/consent-compliant."),
                "capital_efficiency": (9.7, "~$180 startup cost."),
            }),
            "risk_critique": {
                "bear_case": "Some callers prefer talking over texting — easily solved by adding a $249/mo AI Voice Receptionist upsell tier (Retell/Vapi) for callers who want a live voice answer.",
                "payment_platform_risk": "Standard Stripe billing. Inbound-triggered replies have far cleaner SMS compliance than cold outbound.",
                "assumption_ledger": [
                    {"assumption": "At least 10% of missed-call local SMBs accept a 7-day free trial and convert to $129/mo.", "risk_level": "MEDIUM", "how_to_test": "Mystery-call 40 local businesses during busy hours in Week 1."},
                ],
                "kill_criteria": [
                    "Kill if < 3 local owners activate the 7-day trial after 50 missed-call outreach texts.",
                ],
            },
        },
        "checklist": [
            {"step": "Build Twilio/Telnyx missed-call webhook -> 5-second AI SMS qualifier -> owner summary/calendar booking", "done": False},
            {"step": "Write 2-minute setup card for carrier conditional call forwarding (Telstra/Optus/AT&T/Verizon/EE)", "done": False},
            {"step": "Mystery-call 40 local tradies/mechanics/salons during peak work hours & text missed-call proof", "done": False},
            {"step": "Convert first 5 trials to $129/mo Stripe recurring billing", "done": False},
        ],
    },
    {
        "title": "Photo-to-eBay / Marketplace / Poshmark Instant Listing Bot for Resellers & Thrift Shops",
        "tagline": "Resellers, pawn shops, and estate liquidators snap 3 phone photos of any item; AI identifies exact model, pulls sold comps, and drafts ready-to-publish listings in 20 seconds ($49/mo).",
        "category": "Reseller & Retail Automation",
        "business_model": "Monthly Subscription ($39-$149/mo)",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Low-Tech / Non-AI",
        "diligence_depth": "deep_vc",
        "setup_time_label": "5-7 days",
        "time_to_first_dollar_label": "7-14 days",
        "startup_capital_usd": 250,
        "est_monthly_profit_low": 5000,
        "est_monthly_profit_high": 35000,
        "gross_margin_pct": 89,
        "payback_months": 0.4,
        "ltv_cac_ratio": 9.8,
        "human_hours_per_week": 6.0,
        "automation_ratio_pct": 93,
        "memo": {
            "executive_summary": "Millions of eBay resellers, consignment/vintage stores, pawn shops, and estate-sale liquidators sit on mountains of unlisted inventory ('death piles') because photographing, looking up model numbers, checking recent eBay sold prices, and writing item specifics takes 8–12 minutes per item. Most are non-technical older resellers or brick-and-mortar shop owners who don't know how to build vision-AI pipelines. A mobile web/WhatsApp tool lets them snap 3 photos, identifies exact brand/SKU/condition via Vision LLM, fetches live eBay sold-comp pricing, fills every required eBay/Poshmark item-specific field, and pushes a ready draft straight into their eBay Seller Hub for $49–$149/mo.",
            "problem_evidence": {
                "icp": "Part-time & full-time eBay/Poshmark/Mercari/Depop resellers, pawn shops, thrift stores, and estate-sale liquidators.",
                "pain_point": "Unlisted inventory earns $0; manually filling 20 eBay item-specific fields per item is soul-crushing.",
                "wtp_signal": "Resellers already spend $30–$100/mo on Vendoo, List Perfectly, and WorthPoint — and still type most fields manually.",
            },
            "market_sizing": {
                "tam": "$250B+ global secondhand & online resale market.",
                "sam": "5M+ active multi-item resellers, vintage shops, and pawn/estate businesses.",
                "som": "300 resellers/shops @ $59/mo avg = $17,700/mo ($212k ARR) solo.",
                "why_now": "2026 Vision LLMs read tiny shoe-size tags, vintage clothing labels, electronics model stickers, and book ISBNs accurately from phone photos.",
            },
            "unit_economics": {
                "pricing_model": "Starter (100 listings/mo) $39/mo | Pro (500 listings + eBay API Direct Draft Push) $79/mo | Shop/Estate Unlimited $149/mo",
                "cac_estimate": "$22 via Reseller YouTube/TikTok demos & Facebook flipping groups",
                "ltv_estimate": "$680 (11+ month retention tied to monthly inventory flow)",
                "monthly_burn": "$150/mo (Vision LLM API, eBay Browse/Inventory API, hosting)",
                "breakeven_customers": "4 subscribers cover fixed burn",
            },
            "solo_ai_blueprint": {
                "human_role": "6 hrs/wk: Post satisfying 'Watch me list 20 thrift items in 3 minutes' videos on TikTok/YouTube/Facebook flipping groups, maintain eBay API integration.",
                "ai_agents": [
                    {"role": "Vision SKU & Condition Identifier", "stack": "Vision LLM (Gemini 2.5 Flash / GPT-4o)", "task": "Reads tags, labels, model stickers, flaws, and measurements directly from 2–4 phone photos."},
                    {"role": "Sold-Comp Pricing Engine", "stack": "eBay Sold-Listing Lookup + Price Recommender", "task": "Returns realistic fast-sell vs max-profit price ranges based on recent completed sales."},
                    {"role": "1-Tap eBay Draft Pusher", "stack": "eBay Sell Inventory API + Cross-List Copy Exporter", "task": "Creates a complete eBay draft listing with SEO title, item specifics, and shipping weight ready for 1-click publish."},
                ],
            },
            "competition": {
                "incumbents": ["Vendoo / List Perfectly (cross-listing focus, weak vision-AI auto-identification)", "eBay's basic built-in AI description button (generic fluff, doesn't price or fill specifics cleanly)"],
                "wedge": "True '3 photos -> complete priced eBay draft in 15 seconds' workflow tailored for clearing death piles fast.",
                "moat": "Direct eBay Seller Hub OAuth workflow + niche category accuracy (vintage apparel, electronics, collectibles, auto parts).",
            },
            "gtm": {
                "channels": ["Viral TikTok/YouTube Shorts demos clearing a thrift haul in 2 minutes", "eBay/Poshmark/Flipping Facebook groups & r/Flipping", "Direct outreach to local pawn shops, op-shops, and estate liquidators"],
                "first_10_customers": "Offer a free 'List 10 Items Free' mobile web link in 5 flipping Facebook groups and convert active users to $39–$79/mo.",
                "validation_test_7d": "Build the 3-photo -> eBay draft JSON/CSV & live sold-price prototype in 4 days and test with 20 active resellers.",
            },
            "scorecard": _card({
                "ease_of_setup": (8.9, "Mobile upload + Vision LLM + eBay Inventory API draft push ships in 5–7 days."),
                "quick_profitability": (9.0, "Instant visual 'magic moment' converts resellers immediately."),
                "pain_intensity": (8.6, "Every reseller hates their unlisted 'death pile'."),
                "willingness_to_pay": (8.8, "Clear time-to-money ROI — listing 5x faster directly boosts monthly sales."),
                "solo_ai_leverage": (9.3, "93% automated vision recognition, pricing lookup, and draft pushing."),
                "unit_economics": (9.0, "89% gross margin using fast vision models (<$0.005/listing)."),
                "distribution_clarity": (9.2, "Huge, vocal reseller community on YouTube, TikTok, and Facebook."),
                "market_depth": (9.2, "Millions of global secondhand resellers & thrift/pawn shops."),
                "timing_catalyst": (9.1, "Fast cheap multimodal vision models finally read wrinkled clothing & serial tags reliably."),
                "competitive_wedge": (8.6, "Speed & item-specific accuracy beats clunky manual cross-listers."),
                "retention_quality": (8.5, "Ongoing weekly inventory flow keeps subscriptions active."),
                "defensibility_moat": (7.4, "Direct marketplace API workflow + category-tuned pricing heuristics."),
                "platform_regulatory_resilience": (8.9, "100% clean official eBay Developer API + Stripe SaaS."),
                "capital_efficiency": (9.4, "~$250 startup cost."),
            }),
            "risk_critique": {
                "bear_case": "eBay is improving its native AI listing tool — stay ahead by specializing in bulk batch-uploads (upload 30 items at once from a thrift haul), multi-platform copy (eBay + Depop + FB Marketplace), and accurate sold-comp pricing.",
                "payment_platform_risk": "Clean Stripe / Paddle billing.",
                "assumption_ledger": [
                    {"assumption": "Resellers prefer a dedicated batch photo-to-draft tool over eBay's native single-item mobile form.", "risk_level": "MEDIUM", "how_to_test": "Time 10 resellers listing 10 items via your batch tool vs native eBay app."},
                ],
                "kill_criteria": [
                    "Kill if < 5 paid $39/mo signups convert from the first 50 free-trial resellers.",
                ],
            },
        },
        "checklist": [
            {"step": "Register eBay Developer API keys & build 3-photo Vision-LLM SKU/spec extractor", "done": False},
            {"step": "Add batch-upload mode (clear 20 items in 5 minutes) + sold-comp price guidance", "done": False},
            {"step": "Film a live thrift-haul listing sprint video and post in flipping groups / TikTok", "done": False},
            {"step": "Convert first 15 resellers & 2 local pawn/estate shops to $39–$149/mo", "done": False},
        ],
    },
    {
        "title": "Real-Estate Agent Photo-to-Listing, Virtual Staging & Buyer-Follow-Up Pack",
        "tagline": "Technophobic real-estate agents drop raw property photos into WhatsApp/web and get virtually staged images, listing copy, short-form reel, and open-home SMS follow-up in 10 minutes ($99/listing).",
        "category": "Real-Estate Marketing Ops",
        "business_model": "Per-Listing Pack ($79-$149) or Monthly Agent Pass ($249/mo)",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Low-Tech / Non-AI",
        "diligence_depth": "deep_vc",
        "setup_time_label": "4-6 days",
        "time_to_first_dollar_label": "5-10 days",
        "startup_capital_usd": 250,
        "est_monthly_profit_low": 6000,
        "est_monthly_profit_high": 40000,
        "gross_margin_pct": 88,
        "payback_months": 0.3,
        "ltv_cac_ratio": 10.2,
        "human_hours_per_week": 6.5,
        "automation_ratio_pct": 90,
        "memo": {
            "executive_summary": "Average residential real-estate agents are 50+ years old, wildly non-technical, paid $10,000–$30,000 per commission, and constantly paying fragmented vendors for virtual staging ($40/photo), copywriting ($200/listing), social reels ($250), and open-home attendee follow-ups. A 1-stop 'Drop Your Property Photos Here' portal bundles AI virtual staging/decluttering, portal-ready REA/Domain/Zillow copy, a narrated 30-second vertical property reel, and an automated Saturday open-home SMS check-in sequence for $99 per listing (or $249/mo unlimited) — delivered in 10 minutes with zero prompting required.",
            "problem_evidence": {
                "icp": "Independent residential real-estate agents & boutique agencies (US, AU, UK, NZ, CA) listing 2–8 homes/month.",
                "pain_point": "Juggling 3 separate freelancers and waiting 3 days to get a new listing live on Zillow/realestate.com.au.",
                "wtp_signal": "Agents routinely expense $500–$2,000 in vendor-paid marketing per listing — $99–$249 is invisible in their marketing budget.",
            },
            "market_sizing": {
                "tam": "$15B+ global residential real-estate marketing & staging spend.",
                "sam": "2M+ active residential agents across English-speaking markets.",
                "som": "80 agents @ $249/mo = $19,920/mo ($239k ARR) solo.",
                "why_now": "Image-to-image staging/decluttering + image-to-video motion models now produce MLS-ready visual packs for <$1.50 in compute.",
            },
            "unit_economics": {
                "pricing_model": "Single Listing Complete Pack $99 | Unlimited Boutique Agent Pass $249/mo | Office (10 Agents) $799/mo",
                "cac_estimate": "$40 via sending a real before/after virtually staged photo of their current empty listing!",
                "ltv_estimate": "$2,400 per monthly agent (10+ month retention)",
                "monthly_burn": "$160/mo (image/video generation APIs, hosting, SMS)",
                "breakeven_customers": "2 single-listing orders cover fixed burn",
            },
            "solo_ai_blueprint": {
                "human_role": "6.5 hrs/wk: Send personalized before/after staging samples to active local agents with empty listings, close boutique office deals.",
                "ai_agents": [
                    {"role": "Empty-Listing Sniper", "stack": "Zillow / RealEstate.com.au Public Listing Watcher", "task": "Finds newly listed unfurnished homes with bland descriptions and extracts the listing agent's public contact."},
                    {"role": "10-Minute Visual & Copy Studio", "stack": "Flux/SDXL Inpainting Staging + LLM Copywriter + Video Motion API", "task": "Produces 5 virtually staged rooms, portal description, social captions, and a 30-sec vertical walkthrough reel."},
                    {"role": "Open-Home SMS Follow-Up Bot", "stack": "QR Sign-In Sheet + Twilio SMS", "task": "Automatically texts Saturday open-home attendees asking for feedback and flagging hot buyers to the agent."},
                ],
            },
            "competition": {
                "incumbents": ["Single-purpose virtual staging apps ($30/photo)", "Traditional real-estate marketing agencies ($800+/listing)"],
                "wedge": "Complete 'Listing-in-a-Box' (staging + copy + vertical reel + open-home SMS) for $99 delivered in 10 minutes.",
                "moat": "Boutique office-wide subscriptions + direct agent habit.",
            },
            "gtm": {
                "channels": ["Find 50 active empty listings on Zillow/REA, virtually stage their living room photo for free, and email/MMS the agent the jaw-dropping before/after!", "Real-estate agent Facebook groups", "Partnerships with local real-estate photographers (25% referral cut)"],
                "first_10_customers": "Send 40 local agents a free before/after staged photo of one of their live empty listings + 'Get all 5 rooms + listing copy + reel in 10 mins for $99.'",
                "validation_test_7d": "Deliver 30 unsolicited before/after sample photos to local agents with live empty listings and close 4+ paid $99 packs in Week 1.",
            },
            "scorecard": _card({
                "ease_of_setup": (9.0, "Image staging API + copy/reel pipeline + Stripe checkout ships in 4–6 days."),
                "quick_profitability": (9.3, "Sending a real before/after of their own empty listing closes agents on the spot."),
                "pain_intensity": (8.5, "Agents love anything that wins more vendor listings and makes them look premium."),
                "willingness_to_pay": (9.4, "Vendor-paid marketing budgets make $99–$249/mo effortless."),
                "solo_ai_leverage": (9.0, "90% automated image, copy, reel, and SMS pack generation."),
                "unit_economics": (9.0, "88% gross margin."),
                "distribution_clarity": (9.5, "Every real-estate agent's mobile number, email, and live empty listings are literally public!"),
                "market_depth": (9.4, "Millions of agents globally."),
                "timing_catalyst": (9.1, "Photorealistic room-preserving AI staging & short-clip video finally look indistinguishable from physical staging."),
                "competitive_wedge": (8.8, "All-in-one $99 pack replaces 3 slow vendors."),
                "retention_quality": (8.4, "Active agents list properties every single month."),
                "defensibility_moat": (7.5, "Agency office rollouts + photographer referral channel."),
                "platform_regulatory_resilience": (9.0, "Clean Stripe SaaS (include subtle 'Virtually Staged' disclosure watermark option per MLS/REA rules)."),
                "capital_efficiency": (9.4, "~$250 startup cost."),
            }),
            "risk_critique": {
                "bear_case": "MLS / realestate.com.au rules prohibit altering permanent structural defects and require 'Virtually Staged' labels — keep room walls/windows 100% unchanged and include a clean toggleable disclosure badge.",
                "payment_platform_risk": "Standard Stripe billing.",
                "assumption_ledger": [
                    {"assumption": "Sending a real staged photo of an agent's live empty listing yields >=10% paid conversion.", "risk_level": "MEDIUM", "how_to_test": "Send 30 live before/after samples in Week 1."},
                ],
                "kill_criteria": [
                    "Kill if < 3 paid $99 packs convert from 50 personalized before/after agent samples.",
                ],
            },
        },
        "checklist": [
            {"step": "Wire room-preserving AI virtual staging + listing copy + vertical reel generator", "done": False},
            {"step": "Pick 40 live empty listings on realestate.com.au / Zillow and stage 1 hero photo each", "done": False},
            {"step": "Send personalized before/after samples with $99 single-pack / $249/mo checkout link", "done": False},
            {"step": "Partner with 5 local real-estate photographers on 25% recurring referral commission", "done": False},
        ],
    },
]

LOWTECH_CONVENIENCE_STAGE1 = [
    _screened_deal(
        title="Local Takeaway & Restaurant AI Menu-Photo Upgrade + 0%-Commission Direct Ordering",
        tagline="Mom-and-pop takeaways send ugly phone photos of their food; AI upgrades them to studio quality, optimizes UberEats copy, and launches a 0%-commission SMS/QR direct-ordering loop ($299 + $99/mo).",
        category="Hospitality Margin Rescue",
        business_model="Setup ($299) + Monthly Ordering & SMS Promo ($99/mo)",
        scale_tier="Mid-Market Solo ($15k-$100k/mo)",
        edge_profile="Low-Tech / Non-AI",
        setup_time="4-6 days",
        first_dollar="5-10 days",
        capital=200,
        low_mrr=5000,
        high_mrr=30000,
        margin=88,
        hrs=6.5,
        auto_pct=88,
        ease=9.1,
        quick=9.2,
        pain=8.9,
        wtp=9.0,
        thesis="Independent takeaway shops hate paying 30% UberEats/DoorDash commissions and have terrible dim iPhone menu photos that hurt click-through rates. Show an owner 3 of their own real dishes upgraded to mouth-watering studio photography in 2 minutes + a bag-stuffer QR code that moves repeat regulars to 0%-commission direct ordering.",
        icp="Independent family-run restaurants, pizza/kebab/Thai/Indian takeaways, and cafes.",
        wedge="Walking in or emailing 3 stunning upgraded photos of their own real menu items closes owners on the spot.",
        payment_risk="Clean Stripe/Square billing.",
        bear_case="Local restaurant owners are busy and hard to reach by email — WhatsApp/walk-in/SMS with live upgraded food photos converts 5x higher.",
        test_7d="Upgrade 3 food photos from 20 local UberEats takeaways with weak photography and send them the side-by-side comparison for $299 full menu makeover.",
    ),
    _screened_deal(
        title="WhatsApp Shoebox-Receipt-to-Tax-Ready Bookkeeping Bot for Tradies & Gig Drivers",
        tagline="Uber drivers, sole traders, and contractors snap receipt photos into WhatsApp all year; AI extracts GST/deductions, tracks logbook kms, and exports an accountant-ready file ($29/mo).",
        category="Micro-Sole-Trader Admin",
        business_model="Monthly Subscription ($25-$59/mo)",
        scale_tier="Mid-Market Solo ($15k-$100k/mo)",
        edge_profile="Low-Tech / Non-AI",
        setup_time="4-6 days",
        first_dollar="7-14 days",
        capital=180,
        low_mrr=4000,
        high_mrr=28000,
        margin=92,
        hrs=5.0,
        auto_pct=95,
        ease=9.2,
        quick=8.6,
        pain=8.6,
        wtp=8.5,
        thesis="Sole traders, tradies, and rideshare drivers hate Xero/QuickBooks and shove thermal fuel/Bunnings/Home-Depot receipts into their glovebox until they fade — losing $2,000–$5,000/yr in legitimate tax deductions. Zero app to learn: just snap a photo to WhatsApp right at the petrol pump and get a clean tax-season ZIP + CSV.",
        icp="Solo tradies, Uber/DoorDash drivers, hairdressers, cleaners, and sole-trader contractors.",
        wedge="Zero accounting jargon, zero app login — 100% WhatsApp photo-in -> quarterly tax-deduction total & accountant CSV out.",
        payment_risk="100% clean Stripe SaaS (explicitly receipt organization, not licensed tax advice).",
        bear_case="Low ARPU ($29/mo) means paid acquisition must stay cheap — partner with small local tax accountants who hand it to their messiest shoebox clients for free!",
        test_7d="Build WhatsApp receipt photo -> Vision OCR -> GST/deduction CSV bot in 3 days and pitch 15 local small-business tax accountants.",
    ),
    _screened_deal(
        title="AI Family-Memoir, Eulogy, Wedding-Speech & Biography Studio (Older / Non-Tech Consumers)",
        tagline="Families call a phone number to chat about Grandpa's life stories (or fill a 5-min form for a wedding speech/eulogy); AI turns voice recordings into a polished hardcover book or speech ($49–$299).",
        category="Consumer Emotional Keepsakes",
        business_model="Digital Speech ($49) | Printed Hardcover Memoir Book ($199-$349)",
        scale_tier="Mid-Market Solo ($15k-$100k/mo)",
        edge_profile="Low-Tech / Non-AI",
        setup_time="4-7 days",
        first_dollar="5-14 days",
        capital=250,
        low_mrr=5000,
        high_mrr=35000,
        margin=84,
        hrs=5.5,
        auto_pct=90,
        ease=8.9,
        quick=9.0,
        pain=8.5,
        wtp=9.2,
        thesis="Storyworth makes $30M+/yr emailing weekly questions to grandparents — yet most grandparents hate typing! Letting Grandma simply answer a friendly 10-minute weekly phone call (AI voice interviewer via Twilio/Vapi) and automatically printing a gorgeous hardcover biography via Lulu/Gelato Print-on-Demand at $249 is pure magic for adult children buying gifts.",
        icp="Adult children buying Mother's Day/Father's Day/Christmas gifts for aging parents (65–90), plus panicked best men & grieving families.",
        wedge="Voice-phone-call interviewer requires ZERO typing or tech skills from grandparents.",
        payment_risk="Clean Stripe checkout + automated Print-on-Demand (Lulu/Blurb API).",
        bear_case="Gift seasonality peaks around holidays — pair with year-round wedding-speech & eulogy $49 instant packs.",
        test_7d="Ship a live 'Call Grandma & Turn Her Stories Into a Hardcover Book' landing page + sample audio demo and run $100 Facebook ad test to 35–60yo gift buyers.",
    ),
    _screened_deal(
        title="Local Gym, Martial-Arts & Fitness Studio Automated Churn-Saver & Class-Filler Bot",
        tagline="Connects to Mindbody/Glofox/spreadsheets, detects members who stop showing up for 10 days, and sends warm personal check-in SMS messages from the owner to slash cancellations ($149/mo).",
        category="Local Studio Retention",
        business_model="Monthly Studio SaaS ($129-$199/mo)",
        scale_tier="Micro Cash-Flow ($2k-$15k/mo)",
        edge_profile="Low-Tech / Non-AI",
        setup_time="4-6 days",
        first_dollar="7-14 days",
        capital=200,
        low_mrr=4000,
        high_mrr=22000,
        margin=90,
        hrs=5.5,
        auto_pct=92,
        ease=9.0,
        quick=8.9,
        pain=8.7,
        wtp=9.0,
        thesis="Independent BJJ/boxing gyms, Pilates studios, and CrossFit boxes lose 7–10% of members every month simply because nobody notices when a member stops attending until they email to cancel. Saving literally ONE $180/mo member pays for the entire tool — and non-tech gym owners never build automated attendance-drop SMS flows themselves.",
        icp="Independent Pilates, CrossFit, martial arts, yoga, and boutique personal-training studio owners.",
        wedge="Instant measurable ROI ('Saved 4 ghosting members this month = $720 retained MRR') with zero studio staff effort.",
        payment_risk="Clean Stripe B2B SaaS + existing-member transactional SMS.",
        bear_case="Studio booking software APIs (Mindbody) can be pricey — start with simple CSV/Zapier attendance webhooks that work with every studio.",
        test_7d="Pitch 30 local Pilates/BJJ/CrossFit owners a free 14-day 'Ghost-Member Reactivation Sprint' using their last-30-days attendance CSV.",
    ),
]


def load_lowtech_convenience_catalog() -> dict:
    init_db()
    existing = {o["title"] for o in list_opportunities()}
    added_deep = 0
    added_s1 = 0

    for deal in LOWTECH_CONVENIENCE_DEEP:
        if deal["title"] in existing:
            continue
        norm = _normalize_opportunity(
            deal,
            source_signals=[
                {
                    "id": "lowtech_conv_vc",
                    "source": "vc_desk_lowtech",
                    "title": f"Low-Tech Buyer VC Thesis: {deal['category']}",
                    "url": "https://www.reddit.com/r/smallbusiness/",
                    "pain_score": 92.0,
                }
            ],
            engine_name="antigravity-vc-deep",
        )
        save_opportunity(norm)
        added_deep += 1

    for deal in LOWTECH_CONVENIENCE_STAGE1:
        if deal["title"] in existing:
            continue
        norm = _normalize_opportunity(
            deal,
            source_signals=[
                {
                    "id": "lowtech_conv_s1",
                    "source": "wide_net_lowtech_radar",
                    "title": f"Low-Tech Buyer Stage-1 Radar: {deal['category']}",
                    "url": "https://www.reddit.com/r/sweatystartup/",
                    "pain_score": 89.0,
                }
            ],
            engine_name="stage1-rapid-screen",
        )
        save_opportunity(norm)
        added_s1 += 1

    return {
        "added_lowtech_deep": added_deep,
        "added_lowtech_stage1": added_s1,
        "total_opportunities": len(list_opportunities()),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(load_lowtech_convenience_catalog(), indent=2))
