"""Zero-jargon Plain-English Playbook generator for every SoloVC opportunity.

Ensures every single opportunity—both hand-crafted Dec 2026 zero-sales-pipeline ops
and all existing/future scouted opportunities—starts with a clear, concrete explanation of:
  1. What the business actually is (no VC acronyms)
  2. How money actually lands in your bank account
  3. Step-by-step how to build & launch it from scratch to your first dollar
  4. What your actual weekly routine looks like (You vs AI) + the main catch
"""

from __future__ import annotations

import re
from typing import Any


# Hand-crafted, super-concrete plain-English playbooks for the 16 Dec 2026 zero-sales-pipeline ops
CUSTOM_PLAIN_ENGLISH: dict[str, dict[str, Any]] = {
    "Instant OAIC Dec-2026 APP 1.7 AI/ADM Privacy Policy Fixer (Direct Checkout)": {
        "one_liner_money": "Australian clinics & businesses paste their website URL into your free checker, see they are breaking the new 10 Dec 2026 AI privacy law, and pay A$199 on card for an instant compliant download.",
        "what_it_is": (
            "On 10 December 2026, a new Australian privacy law kicked in requiring clinics, recruiters, brokers, and mid-sized businesses "
            "to update their website's Privacy Policy if they use AI or software to screen people. Almost nobody has done it yet, and lawyers "
            "charge A$3,000+. You run a simple website where owners paste their URL, get a free red-flag check in 30 seconds, and pay A$199 "
            "with a credit card to download a ready-to-paste updated policy in 3 minutes—with zero phone calls."
        ),
        "who_pays": "Australian dental/physio/medical clinics, recruiters, mortgage brokers, real estate agencies, and online stores over A$3M turnover.",
        "how_they_pay": "Self-serve A$199 one-time credit card checkout via Stripe (+ optional A$79/year auto-update subscription). Zero sales calls.",
        "your_profit_math": "60 card checkouts a month = A$11,940 coming in. Minus ~A$1,500 Google Ads & A$180 hosting/AI = ~A$10,200/month net profit.",
        "step_by_step_build": [
            "Step 1 (Day 1): Pay an Australian privacy lawyer ~A$600 once to check your master APP 1.7-1.9 Privacy Policy template so it is 100% legit (with a clear 'Document template, not legal advice' note).",
            "Step 2 (Days 2-3): Build a 1-page website with a free URL box. Behind the scenes, a tiny Python script downloads their public /privacy-policy page and checks if it mentions the new Dec 2026 AI/automated decision rules.",
            "Step 3 (Day 3): When the check shows 'OUTDATED', show an 8-question tick-box form ('Do you use online booking, resume screening, or AI chat?') hooked straight to Stripe Checkout (A$199).",
            "Step 4 (Day 4): After Stripe confirms payment, AI merges their answers into your lawyer-checked template and automatically emails them the finished Word/HTML Privacy Policy + internal AI Register.",
            "Step 5 (Days 5-7): Turn on A$300 of exact-match Google Search ads ('December 2026 privacy policy update Australia') AND run your free scanner on 200 clinic websites to email owners whose policy still says 'Updated 2022'.",
        ],
        "your_weekly_job": "3.5 hrs/week: Check Google Ads spend vs Stripe sales each morning, tweak headlines that get the cheapest clicks, and reply to the occasional support email.",
        "ai_backend_job": "Scans public websites 24/7, grades them PASS/FAIL, generates each buyer's tailored policy document right after Stripe checkout, and emails the download instantly.",
        "main_catch": "The biggest rush lasts 6-12 months before big platforms bake this into default templates—treat this as a fast high-margin cash machine and use the buyer email list to sell follow-up AU compliance tools.",
    },
    "Self-Serve AUSTRAC Tranche 2 'AML-in-a-Box' Kit & PAYG KYC Portal (No Sales Calls)": {
        "one_liner_money": "Small Australian real estate agents, conveyancers, and jewellers hit by the new July 2026 AML laws buy a A$395 self-serve compliance kit + A$49/mo client-check portal on card instead of paying A$300/mo + A$1,000 setup.",
        "what_it_is": (
            "Since 1 July 2026, Australian real estate agents, conveyancers, accountants, lawyers, and jewellers legally have to run "
            "Anti-Money Laundering (AML) checks and keep a written AML program. Existing software vendors charge A$300/month plus a A$1,000+ "
            "setup fee and force you into sales demos. You offer a plain-English self-serve website where a 3-person real estate office answers "
            "a 10-minute form, pays A$395 on card for their tailored AML Program Kit, and stays on A$49/month to run & store client ID/sanctions checks."
        ),
        "who_pays": "1-to-8 person suburban Australian real estate agencies, buyer's agents, conveyancers, small accountants, and independent jewellers.",
        "how_they_pay": "A$395 instant card checkout for the tailored AML Program & Staff Training Kit, plus A$49/month Stripe subscription for ongoing sanctions/company checks & 7-year log storage.",
        "your_profit_math": "25 kits/month (A$9,875) + 200 portal subscribers at A$49/mo (A$9,800) = ~A$19,600/mo revenue, minus ~A$1,800 ads/API costs = ~A$17,800/mo profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-2): Take AUSTRAC's official 2026 Tranche 2 starter requirements for real estate, conveyancing, accounting & jewellery and turn them into a clean 10-minute online questionnaire.",
            "Step 2 (Days 3-4): Build the self-serve web app: user answers questions -> pays A$395 via Stripe -> AI fills out their customized AML/CTF Program, Risk Assessment, and Staff Training Quiz PDF/DOCX immediately.",
            "Step 3 (Days 5-6): Add the A$49/month member portal that lets them type a buyer/company name to run free DFAT Sanctions + OpenSanctions + free ABR business checks, saving a timestamped PDF proof for AUSTRAC's mandatory 7-year archive.",
            "Step 4 (Day 6): Plug in an accredited Australian wholesale ID-verification API (pass-through per passport/licence check at +A$3 markup so you never store raw ID images yourself).",
            "Step 5 (Day 7+): Run Google Search ads on 'cheap AML software Australia' / 'real estate AML program template' with a free 60-second 'Do I Need AUSTRAC?' quiz leading straight to card checkout.",
        ],
        "your_weekly_job": "5 hrs/week: Watch Google Search ad conversions, update templates whenever AUSTRAC posts a rule tweak, and monitor automated billing.",
        "ai_backend_job": "Generates each business's tailored AML Program DOCX, runs instant sanctions/ABR/company checks, sends annual staff training quizzes, and archives 7-year audit PDFs.",
        "main_catch": "AUSTRAC offers free generic PDF guides—your edge is saving busy suburban principals 15 hours of painful reading by giving them a 10-minute auto-filled kit + 1-click check logger.",
    },
    "Self-Serve TGA Cosmetic & Supplement Ad-Shield (Paste Ad/URL -> Instant Safe Rewrite)": {
        "one_liner_money": "Australian cosmetic clinics & supplement stores paste their website or Instagram post into your tool, see which words risk an A$11k-A$151k TGA fine, and pay A$79/mo on card for instant safe rewrites & weekly site checks.",
        "what_it_is": (
            "In 2026-2027, Australia's TGA is handing out weekly A$11,880 to A$151,200 fines to cosmetic nurses, clinics, and supplement brands "
            "for typing restricted words like 'Botox', 'lip filler', or therapeutic health promises on Instagram or their website. You run a "
            "dead-simple A$79/month self-serve tool: owners paste their website link or Instagram caption, it highlights every risky word in red "
            "within 10 seconds, and AI rewrites it into safe, high-converting wording."
        ),
        "who_pays": "Solo cosmetic nurses, medispas, aesthetic clinics, telehealth clinics, Australian Shopify supplement brands, and their social-media freelancers.",
        "how_they_pay": "Self-serve Stripe subscription: A$79/month per clinic (or A$199/month for social-media agencies managing multiple clinics), plus A$149 one-off full-site scan.",
        "your_profit_math": "150 clinics at A$79/mo (A$11,850) + 20 agencies at A$199/mo (A$3,980) = A$15,830/mo revenue, minus ~A$350 hosting/AI = ~A$15,400/mo profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-2): Build a master rulebook of banned/risky TGA & AHPRA words (Schedule 4 drug names, before/after claims, patient testimonials, therapeutic promises) straight from published TGA 2026 guidance.",
            "Step 2 (Days 2-3): Build a clean landing page with a free box: 'Paste your clinic website or Instagram caption for a 10-second TGA Red-Flag Check'.",
            "Step 3 (Day 4): Show the first 3 flagged violations for free, then offer an instant A$79/month Stripe signup to unlock unlimited safe AI caption rewrites + automatic weekly re-scans of their website.",
            "Step 4 (Days 5-7): Run your own scanner across 200 public Australian cosmetic clinic websites from Google Maps (most have live violations today!) and send a short, helpful email listing 2 risky phrases currently on their homepage with a link to your self-serve tool.",
        ],
        "your_weekly_job": "3.5 hrs/week: Add any newly fined phrases from TGA's weekly infringement RSS feed into your dictionary and review automated outreach/search ads.",
        "ai_backend_job": "Crawls websites, flags restricted medical/cosmetic wording, rewrites Instagram/Meta ads safely on demand, and alerts clinics every week if staff post a risky word.",
        "main_catch": "Never promise a '100% legal guarantee'—frame it clearly as a pre-publication compliance screening & rewrite assistant so you carry zero legal liability.",
    },
    "Post-SBSCH Payday Super Calculator, Switcher & Xero-Refugee Affiliate Hub (Self-Serve)": {
        "one_liner_money": "Small Australian employers hit by the July 2026 ATO super clearing house closure & Xero price hike use your free calculator, click your recommended cheaper payroll provider (paying you A$80-A$250/signup), or buy a A$99 switch guide.",
        "what_it_is": (
            "On 1 July 2026, two things angered hundreds of thousands of tiny Australian employers at the same time: the ATO permanently closed its "
            "free Small Business Superannuation Clearing House (SBSCH) for Payday Super, and Xero hiked prices again. You build a fast, helpful "
            "Australian comparison website with a free Payday Super Cashflow & Penalty Calculator. Visitors figure out the cheapest replacement "
            "software and click your tracked partner links—software companies pay you A$80 to A$250 for every signup, with zero client work."
        ),
        "who_pays": "Payroll & accounting software companies (Employment Hero, Square Payroll, MYOB, Reckon, QuickBooks) pay you affiliate commissions, plus small business owners buy your A$99 DIY Switch Kit.",
        "how_they_pay": "Automatic affiliate payouts via Impact/PartnerStack/direct partner programs (A$80-A$250 per signup) + instant A$99 Stripe downloads.",
        "your_profit_math": "45 affiliate signups/mo at A$140 avg (A$6,300) + 35 kits at A$99 (A$3,465) = ~A$9,765/mo at 94% margin (only ~A$75/mo hosting).",
        "step_by_step_build": [
            "Step 1 (Day 1): Sign up for 5 Australian payroll/accounting affiliate & referral programs (Impact.com, PartnerStack, Square, MYOB, Reckon, QuickBooks).",
            "Step 2 (Days 2-3): Build a clean web page with 2 free interactive tools: (a) 'Post-SBSCH Clearing House Cost Comparator' and (b) 'Payday Super Cashflow & Late-Penalty Calculator'.",
            "Step 3 (Day 3): Put clear 'Switch Now' buttons next to each recommended tool using your affiliate links, plus a A$99 Stripe download for a step-by-step DIY Switch & EOFY Checklist Kit.",
            "Step 4 (Days 4-7): Use AI to write 30 super-specific Australian help pages ('Best SBSCH Replacement for a 2-Staff Plumber', 'Cheapest Xero Alternative Australia 2026') and test A$150 of Google Search ads.",
        ],
        "your_weekly_job": "2.5 hrs/week: Keep pricing tables up to date, check affiliate conversion dashboards, and expand top-performing Google Search keywords.",
        "ai_backend_job": "Runs all calculator math instantly in the browser, drafts factual Australian comparison guides, and delivers A$99 digital kits automatically.",
        "main_catch": "Affiliate payouts take 30-60 days to hit your bank, so diversify across 5+ payroll partners and keep the instant A$99 Stripe kit for immediate cash.",
    },
    "Micro-PE AI-Ops Roll-Up: Buy Cash-Flowing Boring Digital Assets (Plugins, Directories, Micro-SaaS)": {
        "one_liner_money": "Instead of building from scratch, use A$25k-A$100k to buy an existing profitable software plugin or website that ALREADY makes A$1k-A$4k/month, let AI run 90% of support/updates, and pocket the monthly cash.",
        "what_it_is": (
            "If you have capital to deploy, you don't need to gamble on finding customers from zero. Every week on Acquire.com, Flippa, and "
            "Microns.io, burned-out solo developers sell boring, profitable websites, WordPress/Shopify plugins, or small tools that already "
            "make A$15k-A$50k/year in real profit for around 2.5x to 3x annual profit. You buy one through Escrow.com, get Stripe revenue "
            "hitting your bank on Day 1, plug in AI to handle customer support & bug fixes, raise neglected 2021 prices by 30%, and pocket a "
            "35%-55% annual cash return (or sell it later for 4x+)."
        ),
        "who_pays": "The existing 50-500 paying customers you inherit on Day 1 when the business transfers to your Stripe/Shopify Partner account.",
        "how_they_pay": "Existing recurring monthly/annual subscriptions or app-store billing already flowing into the business before you even buy it.",
        "your_profit_math": "Example: Buy a boring plugin making US$1,500/mo profit (US$18k/yr) for US$45,000 (2.5x). Cut manual support with AI + lift prices 30% -> US$2,200/mo (US$26.4k/yr) = ~58% annual cash return, and later resell for US$80k-US$100k.",
        "step_by_step_build": [
            "Step 1 (Days 1-3): Set a strict buy-box on Acquire.com, Flippa, and Microns.io: price US$20k-US$80k, operating 2+ years, >70% profit margin, B2B plugin/utility/directory (avoid pure Google-blog SEO sites).",
            "Step 2 (Days 4-10): Use an AI screener to review 30 listings and shortlist the top 5 boring, under-monetized assets (e.g., hasn't raised prices since 2022, ugly landing page, manual email support).",
            "Step 3 (Days 11-20): Verify EVERY number before making an offer—demand read-only Stripe/Shopify billing access, Google Analytics, and code inspection. Never trust screenshots!",
            "Step 4 (Days 21-35): Negotiate an all-cash close at 2.5x-3.0x trailing annual profit through Escrow.com with a 15% 30-day handover holdback.",
            "Step 5 (Post-Close): Connect an AI helpdesk to resolve 85% of tickets, use a coding agent to fix old bugs, add annual billing & a 25-35% price bump for new signups, and watch monthly cashflow jump.",
        ],
        "your_weekly_job": "6 hrs/week: During deal hunt, review listings & verify Stripe data; once owned, spend 2-3 hrs/week approving AI bug fixes, checking Stripe cashflow, and hunting Asset #2.",
        "ai_backend_job": "Audits listing P&Ls for red flags, handles 85%+ of inherited customer support tickets, writes bug fixes/feature updates, and sends automated onboarding/renewal emails.",
        "main_catch": "Buying a shrinking lemon is the only way to lose big—walk away immediately if revenue is down >20% year-over-year, traffic relies on one fragile source, or the seller refuses read-only Stripe access.",
    },
    "AI-Powered AU Liquidation & Gov-Auction Arbitrage Flipper (Grays / Pickles / Lloyds -> eBay)": {
        "one_liner_money": "AI scans thousands of unreserved Australian auction lots on Lloyds, Grays & Pickles, finds commercial tools, IT gear & appliances selling for 2x-4x more on eBay AU, and tells you the exact max bid so you flip them for cash in 7-21 days.",
        "what_it_is": (
            "This is pure physical buy-low, sell-high flipping in Australia—zero clients, zero software selling, zero sales calls. Every week, "
            "Lloyds Auctions, Grays, and Pickles dump millions of dollars of liquidated retail stock, commercial tools, espresso machines, IT "
            "networking gear, and insurance-claim appliances with awful titles and blurry photos. Manual flippers can only check a handful of "
            "items. Your AI scans thousands of lots, reads the model numbers off the photos, checks real 90-day eBay Australia 'Sold' prices, "
            "subtracts all fees & postage, and hands you 15 guaranteed profit bids each morning."
        ),
        "who_pays": "Everyday Australian buyers & tradies already shopping on eBay Australia, Facebook Marketplace, and Gumtree.",
        "how_they_pay": "Direct eBay checkout (cash into your bank in 2 days) or instant PayID/cash pickup on Facebook Marketplace (0% seller fee!).",
        "your_profit_math": "Deploy A$10,000 working capital -> buy A$10k of verified commercial tools/gear (all-in with buyer's premium) -> resell for ~A$17,000 -> after ~A$2,200 eBay/shipping fees, net ~A$4,800 profit every 3 weeks (~A$7k-A$15k/mo as you scale to A$20k float).",
        "step_by_step_build": [
            "Step 1 (Day 1): Open free bidder accounts on Lloyds Auctions, Grays, and Pickles near your metro area (so you can inspect or use cheap local pickup), plus an eBay Australia Business Seller account.",
            "Step 2 (Days 2-3): Run an AI Auction Comp-Checker script: feed in upcoming auction catalog pages -> AI reads brand/model from titles & photos -> looks up real 90-day eBay AU SOLD prices -> subtracts 20% auction buyer's premium, 13.4% eBay fee, and shipping -> prints your exact 'Do Not Bid Above $X' ceiling.",
            "Step 3 (Days 4-7): Stick strictly to A$300-A$2,500 retail-value boxed/commercial items (Makita/Milwaukee kits, commercial coffee grinders, Cisco/Ubiquiti switches, sealed appliances)—skip A$20 junk and untested broken electronics.",
            "Step 4 (Days 7-14): Collect winning lots (or book courier pickup), snap 3 clean photos, let AI auto-write SEO-rich eBay + Facebook Marketplace listings in 15 seconds each, and ship via MyPost Business/Sendle.",
            "Step 5 (Ongoing): Reinvest profits into a A$10k-A$20k rolling float focused on your top 3 fastest-selling categories.",
        ],
        "your_weekly_job": "8 hrs/week: Place disciplined bids up to your AI ceiling, inspect/pick up local lots once or twice a week, wipe/test items, and hand parcels to AusPost/courier.",
        "ai_backend_job": "Reads model numbers from thousands of auction lots, calculates exact fee-adjusted profit spreads against live eBay AU sold history, writes listings, and drafts buyer Q&A replies.",
        "main_catch": "Never bid on 'untested/salvage' electronics without inspecting, and ALWAYS factor in the 16%-22% auction buyer's premium + GST + bulky freight before bidding.",
    },
    "Ad-Library Cloned Niche DTC Micro-Brand (AU E-Commerce + 3PL + AI Creative Engine)": {
        "one_liner_money": "Find niche physical products already selling profitably for 90+ days in US/UK Meta ads, stock a branded batch in an Australian 3PL warehouse for 2-day delivery, and run AI-made video/photo ads straight to 24/7 Shopify card checkout.",
        "what_it_is": (
            "Forget pitching businesses—sell a real, useful physical product straight to Australian consumers buying on Apple Pay, Shop Pay, "
            "and Afterpay while you sleep. Instead of guessing what people want, you check Meta Ad Library & TikTok Creative Center for niche "
            "problem-solving products (4WD/caravanning gear, pet shedding/mobility gear, posture/sleep pillows, tradie ute organizers) that "
            "overseas brands have been profitably advertising for 90+ days straight. You order a small branded batch into a Sydney/Melbourne "
            "warehouse (so you crush slow 3-week overseas dropshippers with 2-day AusPost shipping) and let AI churn out fresh ads & handle support."
        ),
        "who_pays": "Australian everyday consumers (pet owners, 4WD/caravan owners, tradies, home buyers) shopping on Instagram, Facebook, and TikTok.",
        "how_they_pay": "Direct 24/7 Shopify checkout (Apple Pay, Shop Pay, Visa/Mastercard, Afterpay) depositing cash into your AU bank every 3 days.",
        "your_profit_math": "Sell hero product at A$89 (+ bundle upsell -> A$105 avg order). Landed product + 3PL shipping = A$25, Meta/TikTok ad cost = A$35, fees = A$4 -> ~A$41 net profit per order. At 15 orders/day = ~A$18,000/month net profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-3): Browse Meta Ad Library & TikTok Creative Center for non-restricted problem-solving products running 15+ ads for >90 days in the US/UK with weak local AU competition.",
            "Step 2 (Days 3-5): Read the competitor's 1-3 star Amazon reviews so you fix their #1 complaint, and order a 30-50 unit air-freight test batch from a vetted supplier (A$1,000-A$1,500) to avoid tying up big cash upfront.",
            "Step 3 (Days 5-8): Spin up a clean Australian Shopify store (Shop Pay + Afterpay + 'Dispatched from Sydney/Melbourne in 24h' badge) and connect an AI customer support bot + Klaviyo abandoned-cart emails.",
            "Step 4 (Days 9-14): Use AI image/video tools + 2 AU UGC creators to test 12 distinct ad hooks on A$500 Meta spend. Only order a 300-500 unit bulk batch into an AU 3PL warehouse (Pik Pak / Invenco) once ads hit >=2.5x return on ad spend.",
        ],
        "your_weekly_job": "7 hrs/week: Turn off losing ads, increase budget on winning ads, check AU 3PL stock levels, and launch 1-2 add-on products to sell to existing buyers.",
        "ai_backend_job": "Mines competitor review flaws, generates 20+ fresh ad variations/week, writes product pages & Klaviyo emails, and auto-answers 95% of 'Where is my parcel?' support tickets.",
        "main_catch": "Expect your first 1-2 product tests to flop before finding a winner—cap every test at A$500 ad spend and avoid restricted health/electrical goods that trigger TGA or RCM compliance issues.",
    },
    "Self-Serve Wallet Solar, Battery & Commercial Finance Lead Engine (Paid Ads + AI Qualifier)": {
        "one_liner_money": "Run Australian solar+battery rebate ads, let a 45-second AI SMS/Voice bot qualify the homeowner and book an appointment, and get paid A$350-A$450 per booking automatically out of a local installer's prepaid Stripe wallet.",
        "what_it_is": (
            "Solar/battery installers and commercial equipment finance brokers hate paying A$3,000/month agency retainers with no results, and "
            "they hate shared lead sites that sell the same homeowner to 5 competitors. You run your own consumer-facing '2026 Home Battery "
            "Rebate Checker' ads on Meta/Google. When a homeowner fills in their bill and postcode, your AI texts/calls them within 45 seconds "
            "to confirm they own the home and want a quote, books them straight onto one local installer's calendar, and automatically deducts "
            "A$350-A$450 from that installer's prepaid Stripe credit balance."
        ),
        "who_pays": "Just 5 to 12 local CEC-accredited Australian solar/battery installers (or commercial finance brokers)—you only need 1 partner per metro zone!",
        "how_they_pay": "Partners pre-load A$1,500-A$3,000 into their Stripe wallet up front (auto-recharging when low), so THEIR money funds your ongoing ad spend.",
        "your_profit_math": "Spend ~A$160-A$200 on Meta/Google ads + AI SMS to book 1 exclusive verified appointment -> charge partner wallet A$400 -> pocket ~A$200 net spread per booking. 120 bookings/month across 8 partners = ~A$24,000/month net profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-2): Call 25 local CEC solar & battery installers in 1 metro city with an easy zero-risk offer: 'Don't pay me a retainer—just pay A$350 per exclusive homeowner appointment booked on your calendar.' Close 2-3 partners in 48 hours.",
            "Step 2 (Days 3-4): Launch a crisp 5-step consumer quiz ('Check Your 2026 NSW/QLD/VIC Battery Rebate Eligibility') with SMS OTP phone verification and explicit AU Spam Act consent checkbox.",
            "Step 3 (Days 4-6): Hook the quiz to a 45-second AI SMS/Voice qualifier (Twilio/Vapi) that confirms roof ownership, quarterly power bill, and preferred call time, then drops the event directly on the installer's calendar.",
            "Step 4 (Days 6-7): Spend A$1,000 of your own test float to prove you can book qualified appointments under A$200 each—then switch partners onto auto-recharging A$2,000 Stripe wallets and add more postcodes.",
        ],
        "your_weekly_job": "6 hrs/week: Watch Meta/Google cost-per-booking, rotate fresh rebate ad creatives weekly, and review any occasional invalid-lead credit request from your 5-10 partners.",
        "ai_backend_job": "Qualifies every lead inside 45 seconds via SMS/Voice, checks postcode routing, books appointments onto partner calendars, and auto-deducts/recharges Stripe wallets.",
        "main_catch": "Keep lead quality tight with mandatory SMS OTP verification and clear replacement rules (e.g., wrong number = auto-credit) so installers keep their wallets topped up month after month.",
    },
    "Off-Market AU Subdividable & Dual-Occupancy Land Spotter (Option / Finder Fees or Co-Invest)": {
        "one_liner_money": "AI filters newly rezoned Australian suburban blocks with old houses, mails owners automatically, and hands warm off-market sellers to cash-ready local duplex/townhouse builders for A$20k-A$40k per deal.",
        "what_it_is": (
            "Recent 2025-2026 state rezoning reforms in NSW, VIC, and QLD quietly turned thousands of ordinary older suburban blocks near train "
            "stations into prime duplex or townhouse sites—and most long-term owners have no idea. Meanwhile, local small builders can't make "
            "a profit buying at competitive Domain/REA auctions. You pay for property/zoning data, let Python/AI isolate the exact 500 prime "
            "off-market lots, send personalized physical letters via API, and when an owner calls back ready to sell quietly without agent fees, "
            "you package the deal to 1 of your 10 local builders for a A$20k-A$40k fee (via a licensed buyer's-agent split or Call Option)."
        ),
        "who_pays": "Active boutique Australian duplex/townhouse developers and builders (or you buy/control the site via a Call Option and profit on assignment/JV).",
        "how_they_pay": "Lump-sum A$20,000 to A$40,000 settlement wire per site (structured legally via a licensed buyer's-agent partnership or solicitor-drafted Put & Call Option).",
        "your_profit_math": "Spend ~A$2,200 mailing 1,000 AI-filtered rezoned lots + A$500/mo data -> close 1 off-market site every 45-60 days at A$28,000 avg fee = ~A$14,000-A$20,000/month net solo.",
        "step_by_step_build": [
            "Step 1 (Days 1-3): Sort the legal rail FIRST—either strike a 70/30 referral split with a licensed AU buyer's agent (so you never breach state real-estate licensing laws), OR engage a property solicitor to prepare a standard Call Option template.",
            "Step 2 (Days 3-5): Pull 15 active local duplex/townhouse builders straight from public council DA approval lists (they literally list their company names!) and ask what suburbs/lot sizes they are actively buying right now.",
            "Step 3 (Days 6-9): Use Cotality/Landchecker + state zoning maps + Python to filter 500 prime lots (>=650m2, >=15m frontage, newly up-zoned, zero flood/heritage overlay, owned 15+ years).",
            "Step 4 (Days 10-14): Connect ClickSend Post API to mail 300 warm, personalized physical letters (~A$650 total): 'Looking for a level 700m2+ block in [Suburb]—private sale, zero agent fees or open homes.' Answer warm callbacks and present deals to your builder list.",
        ],
        "your_weekly_job": "8 hrs/week: Answer warm homeowner callbacks from your letters, double-check the feasibility numbers, and connect ready sellers with your 10 cash-ready builders.",
        "ai_backend_job": "Filters 50,000+ parcels down to the top 500 profitable development blocks, calculates quick build/sale feasibility math, and automatically prints & posts tailored letters.",
        "main_catch": "Never charge an unlicensed real-estate commission in Australia—always operate either through a licensed buyer's-agent split partner or as principal under a solicitor-drafted Option/JV deed.",
    },
    "Shopify Nov-2026 Delisting Replacement Micro-Apps (AU GST, AusPost & Surcharge Compliance)": {
        "one_liner_money": "Build a dead-simple US$19-US$39/mo Australian Shopify plugin (like ATO GST Tax Invoices or AusPost Shipping Rules) and list it in the Shopify App Store—where 152,000 Aussie stores search and install with 1 click.",
        "what_it_is": (
            "In late November 2026, Shopify wiped out over 7,000 apps (1 in 5 apps on the entire store!), leaving huge gaps in Shopify's search "
            "results. Even better, Shopify handles all discovery, trust, and credit-card billing AND charges 0% revenue share on your first "
            "US$1,000,000! You build 1 or 2 laser-focused apps Australian stores desperately need—like instant ATO-compliant 'Tax Invoice' PDFs "
            "with ABN & 10% GST splits, or cleaner AusPost/MyPost Business rates—list them at US$19-US$39/month, and collect passive recurring payouts."
        ),
        "who_pays": "The 152,000+ active Australian Shopify store owners (+ 30,000 NZ stores) already searching inside the Shopify App Store.",
        "how_they_pay": "1-click native Shopify Billing (Free starter tier -> US$19/mo -> US$39/mo) paid straight to your bank by Shopify—zero sales calls, zero chargebacks.",
        "your_profit_math": "350 paying stores at US$25/mo average = US$8,750/mo (~A$13,500/mo). Minus ~US$65/mo hosting = ~A$13,400/mo pure recurring profit (plus the app itself can be sold for 4x-6x annual profit!).",
        "step_by_step_build": [
            "Step 1 (Days 1-2): Pick 1 painfully specific AU gap (e.g., 'AU/NZ GST Tax Invoice & ABN PDF' where the #1 app only has 11 reviews, OR 'Simple AusPost MyPost Rates' where Shippit has 3.0 stars).",
            "Step 2 (Days 3-7): Use Shopify CLI + an AI coding agent to build the single-purpose app with Shopify's native Billing API (Free up to 30 orders/mo, US$19/mo Growth, US$39/mo Pro).",
            "Step 3 (Days 8-12): Submit to Shopify App Store review and install an AI-powered in-app help chat that fixes merchant ABN/shipping settings in 60 seconds.",
            "Step 4 (Days 13-30): Personally help your first 20 free/paid installs so you bank 15+ five-star reviews (that locks you onto Page 1 of Shopify App Store search!), and run US$150 of native Shopify App Store keyword ads.",
        ],
        "your_weekly_job": "4 hrs/week: Watch App Store keyword rankings, review AI support logs, and keep Shopify API versions current so your app stays 5-star rated.",
        "ai_backend_job": "Generates compliant PDFs/shipping rules 24/7, handles 95% of merchant setup chat questions, and alerts you to any Shopify API updates.",
        "main_catch": "App Store review takes ~5-7 days and you need your first 15 five-star reviews to rank organically—give white-glove fast chat support to your first 20 users and the rest runs on autopilot.",
    },
    "Programmatic AU Niche Directories & Paid-Listing Portals (NDIS, Strata, 4WD, Regional Trades)": {
        "one_liner_money": "Build a clean Australian comparison directory from free public registries (like NDIS providers or 4WD fitout shops), get free Google/ChatGPT traffic, and let businesses click a Stripe button to pay A$129/mo for the #1 'Featured' badge.",
        "what_it_is": (
            "Instead of selling marketing services to businesses, YOU own the website buyers visit when they search 'Best NDIS Plan Manager in "
            "Geelong' or 'Top 4WD Fitout Shop in Townsville'. You pull free official Australian business data (ABR Bulk Extract, NDIS Registered "
            "Provider lists, state trade licences) to auto-build 1,500 clean, factual suburb pages. Every business gets a free profile—with a "
            "big 'Claim & Feature Your Business at #1 (A$129/mo)' Stripe button right at the top."
        ),
        "who_pays": "High-value Australian local specialists (NDIS providers, strata builders, 4WD/caravan workshops, dental clinics) who already spend A$1,000+/month on expensive Google Ads.",
        "how_they_pay": "Self-serve Stripe subscription: A$99/month 'Verified Badge' or A$179/month '#1 Featured in Suburb + Direct Quote Button'.",
        "your_profit_math": "120 featured businesses at A$129/mo = A$15,480/month passive income. Hosting + domain costs ~A$60/month = ~A$15,400/month net profit.",
        "step_by_step_build": [
            "Step 1 (Day 1): Pick ONE high-value Australian vertical with free public data (e.g., NDIS Registered Providers, Strata Remedial Builders, or 4WD/Caravan Specialists).",
            "Step 2 (Days 2-4): Download the free official registry + ABR data and run a Python script to generate 1,500 fast, genuinely useful suburb comparison pages with verified ABN, services, and clean JSON-LD schema (loved by Google & ChatGPT).",
            "Step 3 (Day 5): Add a 1-click 'Claim & Upgrade to Featured (A$129/mo)' Stripe Checkout button on every profile page + an embeddable 'Top Rated 2026' badge (gives you free backlinks!).",
            "Step 4 (Days 6-14): Email 200 listed businesses a link to their live profile offering a A$79/mo 'Founding Featured' spot for the first 30 signups while Google & AI Search traffic ramps up.",
        ],
        "your_weekly_job": "3.5 hrs/week: Keep registry data fresh quarterly, review new featured signups, and monitor Google Search Console rankings.",
        "ai_backend_job": "Cleans & updates public registry data, builds structured suburb comparison pages, sends automated 'You had 18 local views this month—claim your profile' emails, and bills upgrades via Stripe.",
        "main_catch": "Don't publish thin generic AI-written fluff or Google will ignore it—use real verified data (ABN status, NDIS registration groups, licence numbers, pricing tiers) so pages genuinely beat Yellow Pages.",
    },
    "High-RPM Faceless AU Finance, Property & 4WD Media + Affiliate Cashflow Network": {
        "one_liner_money": "Run a faceless Australian YouTube channel + newsletter using original AI data charts on interest rates, super, property or 4WD gear—banks & YouTube pay you A$20-A$45 per 1,000 views + A$150-A$600 per affiliate signup.",
        "what_it_is": (
            "Zero customers, zero invoices, zero sales calls ever. Australian personal finance, superannuation, property suburbs, and 4WD/caravan "
            "content pays some of the highest ad rates and affiliate commissions in the world. Using AI research, Python/Remotion animated data "
            "charts, and voiceovers, you publish 3 crisp 8-minute visual explainers per week (e.g. 'RBA Rate Cut: Top 10 Suburbs Under $750k') "
            "plus a short Beehiiv email brief. YouTube pays ad revenue automatically, and Australian banks/super funds/brokers pay A$150-A$600 "
            "per signup through affiliate links in your descriptions."
        ),
        "who_pays": "YouTube AdSense (funded by advertisers), Australian financial/gear affiliate networks (Commission Factory, Impact), and Beehiiv's automatic newsletter Ad Network.",
        "how_they_pay": "Automatic monthly direct deposits from Google AdSense, Commission Factory AU, and Beehiiv—zero manual invoicing or sponsor chasing.",
        "your_profit_math": "200,000 monthly AU views at A$28 RPM (A$5,600) + 40 affiliate signups at A$180 avg (A$7,200) + newsletter ads (A$3,200) = ~A$16,000/month passive media cashflow.",
        "step_by_step_build": [
            "Step 1 (Day 1): Pick 1 high-paying Australian niche (AU Super/Finance/Tax OR AU Property Suburbs OR 4WD/Caravanning) and join Commission Factory AU, Impact.com, and Beehiiv.",
            "Step 2 (Days 2-3): Build a repeatable AI video workflow that pulls real RBA/ABS/ATO/suburb numbers, renders clean animated data charts (so it is 100% original—never generic stock-video AI slop!), and adds crisp narration.",
            "Step 3 (Days 4-14): Publish your first 8 visual explainer videos + 16 vertical YouTube Shorts/TikToks, putting tracked affiliate links + a free Beehiiv cheat-sheet signup right in every description.",
            "Step 4 (Day 15+): Put a clear 'General Information Only—Not Financial Advice' line on every video, optimize thumbnails/titles (80% of clicks!), and reinvest early affiliate payouts into Beehiiv Boosts to grow your email list faster.",
        ],
        "your_weekly_job": "5 hrs/week: Pick the 3 hottest Australian headlines/data stories, double-check all numbers, design punchy thumbnails/titles, and hit publish.",
        "ai_backend_job": "Pulls fresh ABS/RBA/ATO stats, drafts tight retention scripts, renders original animated charts & captions, and sends automated Beehiiv affiliate email sequences.",
        "main_catch": "YouTube demonetizes lazy stock-footage AI channels—making clean original data charts + tight human-checked titles is what keeps RPMs at A$25-A$45 and builds a sellable media asset.",
    },
    "Self-Serve AusTender + State Gov Tender Alert & Instant Compliance-Matrix Tool (A$49/mo)": {
        "one_liner_money": "Pull free Australian government tenders from the official AusTender API, let AI turn 80-page RFT PDFs into a 1-page Go/No-Go email brief, and undercut TenderLink (A$1,140-A$2,160/yr) with a flat A$49/mo credit-card subscription.",
        "what_it_is": (
            "Right now, thousands of Australian builders, cleaners, IT firms, and contractors pay TenderLink A$95 to A$180+GST EVERY MONTH just "
            "for clunky emails linking to 80-page government tender PDFs (and TenderLink even caps them at 1-7 downloads!). Meanwhile, the "
            "Australian Government publishes tender data freely via the official AusTender OCDS API. You build a cleaner A$49/month self-serve "
            "site that emails contractors a 60-second AI summary of every matching tender (budget, due date, mandatory insurances, pass/fail "
            "criteria) plus a 1-click Word compliance checklist."
        ),
        "who_pays": "Australian SME contractors (builders, electricians, commercial cleaners, IT/cyber shops, civil engineers) who already bid on government/council work.",
        "how_they_pay": "Self-serve Stripe subscription: A$49/month unlimited tender alerts + 1-page AI summaries, or A$129/month with auto-generated Word bid compliance skeletons.",
        "your_profit_math": "250 self-serve contractors at A$65 blended/mo = A$16,250/month revenue. Minus ~A$150 hosting & ~A$100 AI PDF-parsing tokens = ~A$16,000/month net profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-2): Connect the free official AusTender OCDS API plus public NSW/VIC/QLD state tender feeds into a simple searchable web app.",
            "Step 2 (Days 3-4): Add an AI PDF reader that turns any 80-page RFT PDF into a 1-page Go/No-Go brief (closing date, mandatory licences/insurances, estimated budget, key deliverables) for under 3 cents per tender.",
            "Step 3 (Day 5): Add a 1-click 'Export Word Bid Compliance Matrix' button and wire Stripe self-serve plans (Free 3/wk digest -> A$49/mo -> A$129/mo).",
            "Step 4 (Days 6-14): Pull 200 Australian SMEs that recently won A$50k-A$500k contracts directly from the public AusTender OCDS API -> email them 2 free AI-summarized live tenders matching their trade today with a A$49/mo signup link, plus run Google Search ads on 'TenderLink alternative'.",
        ],
        "your_weekly_job": "4 hrs/week: Keep state tender connectors healthy, monitor Google Search ads, and check self-serve Stripe signups.",
        "ai_backend_job": "Monitors AusTender & state portals daily, matches tenders to each contractor's trade, summarizes 80-page PDFs into 1-page briefs, and exports Word compliance matrices.",
        "main_catch": "Don't stop at federal AusTender alone—add NSW, VIC, and QLD state feeds in Week 1 so small local contractors see plenty of regional tenders right away.",
    },
    "Self-Serve LLM Token-Bill Slasher & MCP Spend-Cap Proxy (Drop-In 1-Line URL Swap)": {
        "one_liner_money": "Developers & startups spending US$500-US$5,000/mo on OpenAI/Claude swap 1 line of code to route through your US$49/mo proxy, which cuts their API bill 40%-60% and stops runaway agent loops automatically.",
        "what_it_is": (
            "Every developer building AI apps in 2026 has either woken up to a surprise US$800 bill from a stuck agent loop or is wasting half "
            "their OpenAI/Claude budget sending simple tasks to expensive models. Enterprise gateways like Portkey charge US$5,000+/month. "
            "You run a fast, self-serve US$49/month developer proxy: devs sign in with GitHub, change ONE `base_url` line in their code, "
            "and your proxy automatically caches repeat prompts, routes easy prompts to 10x cheaper models, and enforces a hard dollar kill-switch."
        ),
        "who_pays": "Global indie SaaS founders, AI builders, dev agencies, and 2-to-20 person startups paying in USD on a company credit card.",
        "how_they_pay": "Self-serve Stripe (Free up to 10k calls -> US$49/mo Pro -> US$149/mo Team). Zero demos—devs sign up in 2 minutes because it literally saves them US$300+/mo immediately.",
        "your_profit_math": "300 paid workspaces at US$65 blended/mo = US$19,500/mo (~A$30,000/mo). Edge worker hosting + Redis costs ~US$160/mo = ~A$29,700/mo net profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-4): Build a lightweight OpenAI/Anthropic/Gemini-compatible proxy on Cloudflare Workers or Fly.io with 3 killer features: (a) hard daily/hourly spend kill-switch, (b) Redis cache for repeat prompts, (c) automatic cheap-model routing for simple tasks.",
            "Step 2 (Day 5): Offer strict 'Zero-Prompt-Storage' privacy mode (hashes only) so developers trust routing production traffic through it.",
            "Step 3 (Day 6): Add a free 'Upload Your OpenAI/Claude Usage CSV' calculator on your homepage that tells any dev in 10 seconds: 'You could have saved US$412 last month.'",
            "Step 4 (Day 7+): Launch with a live cost-savings benchmark on Show HN, Reddit r/SaaS & r/LocalLLaMA, and X—and send every paid user an automated Monday email: 'This week you saved $284 and blocked 1 runaway loop.'",
        ],
        "your_weekly_job": "5 hrs/week: Keep model pricing tables updated weekly, watch edge latency/uptime, and post transparent developer benchmarks.",
        "ai_backend_job": "Routes, caches, and caps millions of API calls automatically with <15ms overhead and emails weekly dollar-savings proof receipts so users never cancel.",
        "main_catch": "Developers have zero patience for slow or down proxies—deploy on multi-region edge with automatic direct-provider failover so you never break a customer's app.",
    },
    "Niche Digital Templates, SOPs & Calculator Storefront (Etsy + Gumtree/Shopify + Search Ads)": {
        "one_liner_money": "Sell one-time-payment A$49-A$129 Australian Excel/Google Sheets calculators (property development feasibility, tradie job-costing, NDIS budget trackers) on Shopify & Etsy—instant download, 95% profit, zero calls.",
        "what_it_is": (
            "People are sick of paying A$149/month subscriptions for software they barely open. Australian property investors, owner-builders, "
            "tradies, and NDIS self-managers will gladly pay A$59 to A$129 ONCE for a rock-solid, pre-built Australian Excel/Google Sheets "
            "calculator with exact AU stamp duty, GST, and margin-scheme formulas already built in. You create a catalog of 10-15 high-intent "
            "Australian sheets, film crisp 15-second screen demos, and sell instant digital downloads 24/7 on Shopify and Etsy."
        ),
        "who_pays": "Australian property investors/small developers, tradies, NDIS self-managed families, and small business owners who prefer Excel/Sheets over monthly SaaS bills.",
        "how_they_pay": "Instant Apple Pay / Stripe / Etsy checkout (A$49-A$99 per pack + A$39 'Complete Bundle' checkbox at checkout -> ~A$82 average order).",
        "your_profit_math": "150 downloads/month across your catalog at A$75 avg = A$11,250/month revenue. Minus ~A$2,200 Meta/Google ads & A$60 hosting = ~A$9,000/month net profit with zero shipping or calls.",
        "step_by_step_build": [
            "Step 1 (Days 1-2): Build and rigorously test 2 flagship Australian Excel/Sheets packs using Python `openpyxl`: (a) AU Property Development & Duplex Feasibility Calculator (A$79 vs Feasly's A$1,639/yr) and (b) AU Tradie Quote, GST & Profit Calculator (A$59).",
            "Step 2 (Day 3): Record a 2-minute walkthrough video for buyers + a punchy 15-second vertical screen-recording showing the dashboard updating live when you type a purchase price.",
            "Step 3 (Day 3): List both on your own Shopify store (Apple Pay + A$39 bundle upsell) AND on Etsy (free built-in marketplace traffic).",
            "Step 4 (Days 4-7): Run A$200 in Meta Reels screen-demo ads + Google exact-match search ('property development feasibility spreadsheet Australia'). Once hitting >=3x return, expand to a 12-pack Australian catalog.",
        ],
        "your_weekly_job": "3 hrs/week: Double-check annual AU tax/stamp-duty updates, add 1 new niche sheet every couple weeks, and scale winning ads.",
        "ai_backend_job": "Generates formula-tested spreadsheets, writes product listings & ad scripts, delivers instant download links via email, and sends cross-sell bundle offers.",
        "main_catch": "Don't make generic US Etsy planners (crowded and cheap)—stick strictly to boring, high-value Australian financial/business spreadsheets where A$79 once replaces a A$1,500/yr subscription.",
    },
    "Xero-to-Odoo / Light-Accounting 1-Click Migration Utility (Self-Serve for AU Micro-Businesses)": {
        "one_liner_money": "Micro-businesses angry at Xero's July 2026 price hike upload their standard Xero CSV export, pay A$149 on Stripe, and download clean 1-click import files for Odoo Free AU or budget accounting + a 7-year ATO archive ZIP.",
        "what_it_is": (
            "Nearly 90% of Australian businesses have 4 or fewer staff and hate paying A$80-A$110/month for Xero after stacked annual price hikes—"
            "especially when Odoo offers 100% free Australian accounting! The ONLY thing keeping them trapped in Xero is the headache of moving "
            "their contacts, Chart of Accounts, GST codes, and 7-year ATO records without paying a bookkeeper A$1,000. You run a self-serve "
            "A$149 file converter: they export their CSVs from Xero, upload them to your site, and download ready-to-import Odoo AU / QuickBooks / "
            "Reckon packs in 5 minutes—zero Xero API fees and zero sales calls."
        ),
        "who_pays": "Price-sensitive Australian, NZ, and UK sole traders, contractors, and 1-to-4 person businesses ready to ditch Xero.",
        "how_they_pay": "One-time A$149 Stripe checkout per migration (+ affiliate bounties if they switch to QuickBooks/Reckon/Rounded).",
        "your_profit_math": "80 self-serve migrations/month at A$149 (A$11,920) + A$3,000 partner bounties = ~A$14,900/month revenue. Hosting costs ~A$90/month + ~A$2,000 search ads = ~A$12,800/month net profit.",
        "step_by_step_build": [
            "Step 1 (Days 1-4): Build a deterministic Python web tool that accepts standard Xero CSV/Excel exports (Contacts, Chart of Accounts, Open Invoices, Trial Balance), maps every AU GST tax code cleanly, checks debits=credits to the cent, and outputs ready-to-import Odoo Free AU (`l10n_au`) & budget-app files + a clean 7-year ATO archive ZIP.",
            "Step 2 (Day 4): Add automatic 24-hour file deletion (for customer privacy) and a A$149 Stripe Checkout wall right after showing a free 'Migration Preview & Balance Check: 100% Matched!'.",
            "Step 3 (Day 5): Film a clear 8-minute YouTube tutorial: 'How to Ditch Xero's 2026 Price Hike and Move to Odoo Free AU in 10 Minutes' linking straight to your tool.",
            "Step 4 (Days 6-14): Run A$200 of exact-match Google Search ads on 'leave Xero keep data', 'migrate Xero to Odoo Australia', and 'cancel Xero export'—paying A$149 once to save A$900/year sells itself!",
        ],
        "your_weekly_job": "4 hrs/week: Watch Google Search ad returns, handle rare edge-case CSV formatting tweaks, and keep AU/NZ/UK GST mapping current.",
        "ai_backend_job": "Parses uploaded exports, validates double-entry balances deterministically, maps messy custom account names, bundles the 7-year ATO archive ZIP, and auto-deletes files after 24 hours.",
        "main_catch": "Never let an AI 'guess' accounting numbers—use strict Python double-entry balance checks so every converted trial balance matches to the exact cent.",
    },
}


# Jargon replacements for auto-synthesizing plain English on existing deals
_JARGON_SUBS: list[tuple[str, str]] = [
    (r"\bICP\b", "target customer"),
    (r"\bWTP\b", "willingness to pay"),
    (r"\bGTM\b", "customer acquisition"),
    (r"\bSDE\b", "annual profit"),
    (r"\bARR\b", "annual recurring revenue"),
    (r"\bMRR\b", "monthly recurring revenue"),
    (r"\bLTV\b", "lifetime customer value"),
    (r"\bCAC\b", "cost to win a customer"),
    (r"\bROAS\b", "return on ad spend"),
    (r"\bARPU\b", "average monthly payment"),
    (r"\bSMBs\b", "small businesses"),
    (r"\bSMB\b", "small business"),
    (r"\bB2B\b", "business-to-business"),
    (r"\bDTC\b", "direct-to-consumer"),
    (r"\bSaaS\b", "monthly software"),
    (r"(?<!\()\bDMARC\b(?!\))", "email-spoofing lock (DMARC)"),
    (r"(?<!\()\bBEC\b(?!\))", "invoice-spoofing fraud"),
]

# Already built turnkey repos so the user can filter them in/out with 1 click
BUILT_REPO_MAP: list[tuple[str, str]] = [
    ("Hacked WordPress, Expired-SSL & Broken-Site Emergency Rescue", "VanguardShield"),
    ("Passive SMB Cyber-Exposure, Invoice-Spoofing (BEC)", "VanguardShield"),
    ("Elder & Family Scam-Shield SMS", "VanguardShield"),
    ("Personal Data-Broker, Doxxing & Background-Check Removal", "VanguardShield"),
    ("SMB Cyber-Insurance Questionnaire & Essential-Eight", "VanguardShield"),
    ("Reputation Defense, ToS Review Removal", "ReviewShield"),
    ("AI Micro-Influencer Whitelisting & Spark-Ads", "SparkDesk"),
    ("Cafe, Salon & Tradie WorkSafe", "SafeLog"),
    ("High-Risk Merchant Account & Offshore Compliance Broker", "MeridianISO"),
    ("Shopify Nov-2026 Delisting Replacement Micro-Apps", "ShopForge"),
    ("Global Shopify & WooCommerce Micro-App Suite", "ShopForge"),
    ("Self-Serve TGA Cosmetic & Supplement Ad-Shield", "ClaimGuard"),
    ("Instant OAIC Dec-2026 APP 1.7 AI/ADM Privacy Policy Fixer", "PrivPulse"),
    ("Self-Serve AusTender + State Gov Tender Alert", "TenderBrief"),
    ("Self-Serve AUSTRAC Tranche 2 'AML-in-a-Box'", "TrancheBox"),
    ("ADA / Website Accessibility Lawsuit Shield", "AccessGuard"),
    ("Micro-PE AI-Ops Roll-Up: Buy Cash-Flowing Boring Digital Assets", "AssetSnipe"),
    ("AI-Powered AU Liquidation & Gov-Auction Arbitrage Flipper", "AssetSnipe"),
    ("Distressed Digital Business, Domain & Liquidation Asset Sniping", "AssetSnipe"),
    ("EU261 & UK261 Flat-Fee (€29) Automated Flight-Delay Cash Claim Bot", "ClaimWing"),
    ("EU Pay Transparency Directive Job-Ad Scanner", "PayScope"),
    ("Amazon FBA Zero-Commission Flat-Fee Reimbursement Bot", "FBAReclaim"),
    ("EU Digital Product Passport (DPP) & GPSR QR Compliance Generator", "GPSRPass"),
    ("On-Demand 3D-Printed Obsolete Replacement Parts", "PartForge"),
]


def get_built_repo_label(title: str) -> str:
    t = (title or "").lower()
    for prefix, repo_label in BUILT_REPO_MAP:
        if prefix.lower() in t:
            return repo_label
    return ""


def classify_market_scope(opp: dict[str, Any]) -> str:
    """Classify each opportunity as 'Global (USD)', 'US / Global Remote', or 'Australia Local'."""
    blob = " ".join(
        [
            str(opp.get("title") or ""),
            str(opp.get("tagline") or ""),
            str(opp.get("edge_profile") or ""),
            str((opp.get("memo") or {}).get("market_sizing", {}).get("sam") or ""),
        ]
    ).lower()

    if any(
        k in blob
        for k in (
            "hmrc",
            "making tax digital",
            "eu digital product passport",
            "eu pay transparency",
            "eu261",
            "uk261",
            "mercari jp",
            "us-to-europe",
            "post-de-minimis",
            "pci dss 4.0",
            "directive (eu) 2023/2673",
            "global privacy control",
            "cyber resilience act",
            "eu ai act",
            "e-invoicing",
            "peppol",
            "dmcc act",
            "empco",
            "scan-find-sell",
        )
    ):
        return "Global (USD)"

    if any(
        k in blob
        for k in (
            "austrac",
            "oaic",
            "app 1.7",
            "tga ",
            "sbsch",
            "payday super",
            "austender",
            "grays / pickles / lloyds",
            "off-market au subdividable",
            "au solar",
            "tradie",
            "ndis",
            "xero-to-odoo",
            "australia local",
            "australian clinics",
            "au gst",
        )
    ):
        # Some AU-launched plays are easily global, but tag strictly AU-catalyst ones cleanly
        if "global" in blob and "worldwide" in blob:
            return "Global (USD)"
        return "Australia Local"

    if any(
        k in blob
        for k in (
            "ada / website accessibility",
            "county foreclosure",
            "property-tax over-assessment",
            "hospital & surprise medical bill",
            "hoa / strata",
        )
    ):
        return "US / Global Remote"

    return "Global (USD)"


def _plainify(text: str) -> str:
    if not text:
        return ""
    out = str(text).strip()
    # Strip internal Stage-2 marker if present
    if "STAGE-2 LIVE VC VERIFICATION" in out:
        out = out.split("STAGE-2 LIVE VC VERIFICATION")[0].strip()
    for pat, repl in _JARGON_SUBS:
        out = re.sub(pat, repl, out)
    # Prevent double-nested parentheticals if source already explained it
    out = out.replace("email-spoofing lock (email-spoofing lock (DMARC))", "email-spoofing lock (DMARC)")
    out = re.sub(r"\s+", " ", out).strip()
    return out


def _first_sentences(text: str, max_sentences: int = 2, max_chars: int = 340) -> str:
    cleaned = _plainify(text)
    if not cleaned:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    picked = " ".join(parts[:max_sentences]).strip()
    if len(picked) > max_chars:
        picked = picked[: max_chars - 1].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
    return picked


def _fmt_money(val: Any) -> str:
    try:
        n = int(round(float(val or 0)))
    except Exception:
        n = 0
    if n >= 1000 and n % 1000 == 0:
        return f"${n // 1000}k"
    return f"${n:,}"


def build_plain_english_guide(opp: dict[str, Any]) -> dict[str, Any]:
    """Return a rich, jargon-free Plain-English Playbook dict for any SoloVC opportunity."""
    title = str(opp.get("title") or "").strip()
    if title in CUSTOM_PLAIN_ENGLISH:
        return dict(CUSTOM_PLAIN_ENGLISH[title])

    memo = opp.get("memo") or {}
    # If memo already stores a custom plain_english block, preserve it
    if isinstance(memo.get("plain_english"), dict) and memo["plain_english"].get("step_by_step_build"):
        return dict(memo["plain_english"])

    pe = memo.get("problem_evidence") or {}
    ue = memo.get("unit_economics") or {}
    bp = memo.get("solo_ai_blueprint") or {}
    gtm = memo.get("gtm") or {}
    rc = memo.get("risk_critique") or {}
    checklist = opp.get("checklist") or []

    tagline = _plainify(opp.get("tagline") or "")
    exec_short = _first_sentences(memo.get("executive_summary") or "", max_sentences=2, max_chars=360)
    what_it_is = tagline
    if exec_short and exec_short.lower()[:40] not in tagline.lower():
        what_it_is = f"{tagline} {exec_short}".strip() if tagline else exec_short
    if not what_it_is:
        what_it_is = f"A streamlined 1-person business in {opp.get('category', 'this niche')} where AI handles the repetitive work behind the scenes."

    who_pays = _plainify(pe.get("icp") or "Everyday customers or small businesses experiencing this exact problem right now.")
    how_they_pay = _plainify(
        ue.get("pricing_model") or opp.get("business_model") or "Direct online payment via Stripe checkout or recurring subscription."
    )

    low = _fmt_money(opp.get("est_monthly_profit_low"))
    high = _fmt_money(opp.get("est_monthly_profit_high"))
    cap = _fmt_money(opp.get("startup_capital_usd"))
    burn = _plainify(ue.get("monthly_burn") or "low monthly software/hosting costs")
    first_dollar = str(opp.get("time_to_first_dollar_label") or "1-3 weeks")
    your_profit_math = (
        f"Start with about {cap} upfront (ongoing running cost: {burn}). "
        f"Aim for your first cash in {first_dollar}, scaling to roughly {low}–{high}/month profit once running."
    )

    # Build concrete numbered Step 1..N from checklist + first_10_customers + validation_test
    steps: list[str] = []
    for idx, item in enumerate(checklist[:5], start=1):
        raw_step = item.get("step") if isinstance(item, dict) else str(item)
        clean_step = _plainify(raw_step)
        if clean_step:
            steps.append(f"Step {idx}: {clean_step}")

    first_10 = _plainify(gtm.get("first_10_customers") or "")
    val_7d = _plainify(gtm.get("validation_test_7d") or "")
    if first_10 and len(steps) < 5:
        steps.append(f"Step {len(steps) + 1} (First Money In): {first_10}")
    if val_7d and len(steps) < 5:
        steps.append(f"Step {len(steps) + 1} (Quick 7-Day Proof Test): {val_7d}")
    if not steps:
        steps = [
            f"Step 1: Set up a simple 1-page website explaining the offer ({how_they_pay}) with Stripe checkout.",
            f"Step 2: Configure the AI workflow to deliver the core result automatically.",
            f"Step 3: Put the offer in front of {who_pays[:100]} and validate your first 3-5 paying buyers before scaling.",
        ]

    hrs = opp.get("human_hours_per_week") or 5
    your_weekly_job = _plainify(
        bp.get("human_role") or f"Roughly {hrs} hrs/week overseeing quality, reviewing customer payments, and tweaking marketing."
    )
    agents = bp.get("ai_agents") or []
    if agents:
        agent_summaries = [
            f"{_plainify(a.get('role', 'AI helper'))} ({_plainify(a.get('task', ''))})"
            for a in agents[:3]
            if isinstance(a, dict)
        ]
        ai_backend_job = " · ".join(agent_summaries)
    else:
        ai_backend_job = "Handles lead finding, automated delivery, and routine customer replies 24/7 in the background."

    main_catch = _first_sentences(
        rc.get("bear_case") or rc.get("payment_platform_risk") or "Test demand with a small budget first before scaling up.",
        max_sentences=2,
        max_chars=280,
    )

    one_liner_money = _first_sentences(
        f"{tagline}" if tagline else f"Charge {how_they_pay} to {who_pays}.",
        max_sentences=1,
        max_chars=185,
    )

    return {
        "one_liner_money": one_liner_money,
        "what_it_is": what_it_is,
        "who_pays": who_pays,
        "how_they_pay": how_they_pay,
        "your_profit_math": your_profit_math,
        "step_by_step_build": steps,
        "your_weekly_job": your_weekly_job,
        "ai_backend_job": ai_backend_job,
        "main_catch": main_catch,
    }
