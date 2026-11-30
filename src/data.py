"""Newlo content. Edit this file to add, change or remove listings, regions, guides and FAQs.

Listings marked sample=True are placeholders from the Figma design. They show a "Sample" tag.
Replace them with real listings (or delete them) before launch.
"""

# Regions - used by Browse filters, the home page, Newlo Match and area guides.
# slug: (name, suburbs line, image)
REGIONS = {
    'south-east': ('South East growth corridor', 'Clyde North, Officer, Pakenham + 6 more', 'img/regions/south-east.webp'),
    'western': ('Western growth corridor', 'Tarneit, Wyndham Vale + 4 more', 'img/regions/western.webp'),
    'northern': ('Northern growth corridor', 'Mickleham, Donnybrook + 3 more', 'img/regions/northern.webp'),
    'geelong': ('Geelong & Surf Coast', 'Armstrong Creek + 2 more', 'img/regions/geelong.webp'),
    'regional': ('Regional Victoria', 'Bendigo, Ballarat + 5 more', 'img/regions/regional.webp'),
}

TYPES = {'house-land': 'House & land', 'townhouse': 'Townhouse', 'apartment': 'Apartment'}

# Listings. One dict per home, page at /homes/<slug>/. Source: Kenekt (portal.kenekt.com.au/property/<kenekt>).
#   kenekt     - Kenekt package ID (BP-...). Shown as the reference on enquiries.
#   listed     - date it went live on Newlo (YYYY-MM-DD). NEW badge for 7 days after this.
#   verified   - Kenekt's "Status Verified" date. Shown as "Price checked".
#   land_reg   - Kenekt's land registration: 'YYYY-MM', 'Q1 2027', 'Registered' or 'Titled'. Not a settlement date.
#   kind       - optional design type shown in the title, e.g. 'multi-generational home'.
#   inclusions - optional list, only what Kenekt states.
#   settles    - estimated settlement date (YYYY-MM-DD) only once a builder confirms one. Leave out until then.
#   price      - package price. build_price + land_price must equal it (the build checks).
#   photos     - Kenekt image keys (the part after ken-prod-images.imgix.net/). First is the card image.
#   floorplan  - Kenekt image key for the floor plan.
#   rooms      - (room, m2) from Kenekt's room table.
_ACCLAIM = dict(
    project='Acclaim', suburb='Donnybrook', postcode='3064', region='northern', type='house-land',
    pricing='Fixed price, full turnkey', storeys='Single storey', listed='2026-11-29', verified='2026-11-27',
    estate=['About 39km from the Melbourne CBD, with Donnybrook Station within walking distance.',
            'Hume Freeway and Melbourne Airport nearby, plus local bus routes.',
            'Kalkallo Town Centre close by. A shopping village is proposed within the estate.',
            'A Prep to Year 12 school is proposed. Donnybrook Primary and Hume Anglican Grammar are nearby.',
            'Proposed sports reserve, parks, playgrounds and walking and cycling paths.'],
    estate_photos=['ml3bs1cw8xvol7ykcxyqh65jucb3', '5haoj8tnrllwz1xqwaikyer06gas', 'bs29p20c7zchkwzx5p37rz1wqee6', 'hyoubngpvmnnlew4j3d45piw2n0f'],
)
LISTINGS = [
    dict(_ACCLAIM, kenekt='BP-9109249', slug='634-heatwoles-mews-donnybrook', street='634 Heatwoles Mews',
         beds=3, baths=2, cars=2, size=137.6, land=220, land_w=10.5, land_l=21.0, land_reg='2026-09',
         price=638650, build_price=346650, land_price=292000,
         rooms=[('Ground floor', 98.97), ('Garage', 35.62), ('Porch', 3.04)],
         photos=['2uslgtnvjx3ywmxtplylev4neun2'], floorplan='437x4q88z7u28qvxtwvhdv2rbhfh'),
    dict(_ACCLAIM, kenekt='BP-6689215', slug='519-silage-crescent-donnybrook', street='519 Silage Crescent',
         beds=4, baths=2, cars=2, size=149.5, land=312, land_w=12.5, land_l=25.0, land_reg='2026-04',
         price=730400, build_price=356400, land_price=374000,
         rooms=[('Ground floor', 107.90), ('Garage', 35.76), ('Porch', 5.57)],
         photos=['m2zklviqaykdwg5hc8gyq8xk7mpb'], floorplan='d078lac7ur8haprkjtstrygrl0xn'),
    dict(_ACCLAIM, kenekt='BP-8871845', slug='517-silage-crescent-donnybrook', street='517 Silage Crescent',
         beds=4, baths=2.5, cars=2, size=176.5, land=312, land_w=12.5, land_l=25.0, land_reg='2026-04',
         price=753250, build_price=379250, land_price=374000,
         rooms=[('Ground floor', 137.31), ('Garage', 36.09), ('Porch', 3.09)],
         photos=['eqegqabvhjm4sjlh0gjsq5it56z8'], floorplan='r6byfgbxcc2cg5vnqa1018xb7ymj'),
    dict(_ACCLAIM, kenekt='BP-1939614', slug='518-silage-crescent-donnybrook', street='518 Silage Crescent',
         beds=4, baths=2.5, cars=2, size=180.1, land=312, land_w=12.5, land_l=25.0, land_reg='2026-04',
         price=756100, build_price=382100, land_price=374000,
         rooms=[('Ground floor', 140.98), ('Garage', 36.03), ('Porch', 3.09)],
         photos=['2uslgtnvjx3ywmxtplylev4neun2'], floorplan='66y6gqrpwzzwefxv66f3nhpp868d'),
]

_DUNHELEN = dict(
    project='Dunhelen', suburb='Greenvale', postcode='3059', region='northern', type='house-land',
    pricing='Fixed price', storeys='Single storey', listed='2026-12-01', land_reg='Q1 2027', estate_photos=[], rooms=[],
    estate=['Melbourne Airport is about 13km away.',
            'Craigieburn and Roxburgh Park stations are a short drive, and the 543 bus stops within walking distance.',
            'Greenvale Shopping Centre and Craigieburn Central are nearby for everyday shopping.',
            'The estate keeps existing woodland and heritage buildings, with parks and reserves through it.'],
)
LISTINGS += [
    dict(kenekt='BP-1223322', slug='223-morea-road-donnybrook', street='223 Morea Road', project='Acclaim', suburb='Donnybrook', postcode='3064',
         region='northern', type='house-land', kind='multi-generational home', pricing='Fixed price', storeys='Single storey',
         listed='2026-12-01', verified='2026-11-24', land_reg='Q1 2027',
         beds=4, baths=4.5, cars=2, size=209.3, land=350, land_w=12.5, land_l=28.0,
         price=801741, build_price=429741, land_price=372000, rooms=[],
         inclusions=['All-electric home', 'Induction cooktop', 'Heat pump hot water system', 'Cooling'],
         estate=_ACCLAIM['estate'], estate_photos=[],
         photos=['w90q8rmg8qn7esp1uu5194uibqw5'], floorplan='j1xuvn3pu54u0k1fwlzz7jtzmyht'),
    dict(_DUNHELEN, kenekt='BP-1684548', slug='156-hancock-way-greenvale', street='156 Hancock Way', verified='2026-11-23',
         beds=4, baths=2, cars=1, size=149.4, land=213, land_w=8.5, land_l=25.0, price=743054, build_price=374054, land_price=369000,
         photos=['nzkmns5ypnt5stfrlwg99hyh7hpp'], floorplan='mot4lozd6mhp83xon7vzvvpma7i8'),
    dict(_DUNHELEN, kenekt='BP-3288768', slug='157-hancock-way-greenvale', street='157 Hancock Way', verified='2026-11-23',
         beds=4, baths=2, cars=1, size=149.4, land=213, land_w=8.5, land_l=25.0, price=740054, build_price=371054, land_price=369000,
         photos=['r8q4sqhr3b8qj2lp2bvs8w5w1oga'], floorplan='mot4lozd6mhp83xon7vzvvpma7i8'),
    dict(_DUNHELEN, kenekt='BP-4689090', slug='175-hancock-way-greenvale', street='175 Hancock Way', verified='2026-11-23',
         beds=4, baths=2, cars=2, size=155.7, land=263, land_w=12.5, land_l=21.0, price=782452, build_price=354452, land_price=428000,
         photos=['6hc2imktr5mfyv0fs4fylgppfkid'], floorplan='1mhdtyaeq08h3h462dw9ubcoryx0'),
    dict(_DUNHELEN, kenekt='BP-9706019', slug='173-hancock-way-greenvale', street='173 Hancock Way', verified='2026-11-23',
         beds=3, baths=2, cars=2, size=139.1, land=221, land_w=10.5, land_l=21.0, price=724688, build_price=344688, land_price=380000,
         photos=['w6asam5wttdbdlr0eeiefjtg764u'], floorplan='0azuzscs20vax4oe74d9z2gvnhey'),
    dict(kenekt='BP-4211120', slug='322-pembroke-street-winter-valley', street='322 Pembroke Street', project='Aberdeen', suburb='Winter Valley', postcode='3358',
         region='regional', type='house-land', pricing='Fixed price, full turnkey', storeys='Single storey',
         listed='2026-12-01', verified='2026-11-27', land_reg='2027-12',
         beds=4, baths=2, cars=2, size=149.5, land=448, land_w=14.0, land_l=32.0,
         price=662100, build_price=392100, land_price=270000,
         rooms=[('Ground floor', 107.90), ('Garage', 35.76), ('Porch', 5.57)], estate=[], estate_photos=[],
         photos=['m2zklviqaykdwg5hc8gyq8xk7mpb'], floorplan='d078lac7ur8haprkjtstrygrl0xn'),
    dict(kenekt='BP-9976015', slug='42-werrakata-avenue-wollert', street='42 Werrakata Avenue', project='City Views', suburb='Wollert', postcode='3750',
         region='northern', type='house-land', pricing='Fixed price, full turnkey', storeys='Single storey',
         listed='2026-12-01', verified='2026-11-23', land_reg='Titled',
         beds=4, baths=2, cars=2, size=194.9, land=390, land_w=12.5, land_l=31.7,
         price=876329, build_price=380429, land_price=495900, rooms=[],
         inclusions=['2590mm ceiling height (upgraded)', 'Minimum 7-star energy rating', 'Heating and cooling', 'Colour-through concrete driveway and porch'],
         estate=['About 23km north of the Melbourne CBD, with city skyline views.',
                 'Next to a reserve, and close to primary and secondary schools, early learning and childcare.',
                 'IGA Wollert nearby, and about 5 minutes to Coles at Aurora Village.',
                 'Easy access to the Hume Freeway. A train station at Aurora Village is proposed.'],
         estate_photos=[], photos=['g33pr11cs25048246w5iy4r9axs7'], floorplan='hc6lgs6t8brskwmc0qal1suvhvpf'),
]

# Area guides - New Around Victoria. body empty = card only, no "Read the full guide" link.
GUIDES = [
    dict(slug='whats-new-in-geelong', region='geelong', place='Geelong', img='img/guides/geelong.webp', featured=True,
         intro="Geelong has quietly become one of Victoria's busiest new-build corridors. Here's what's going up, what it costs, and what to know before you commit.",
         body=["Armstrong Creek and the Surf Coast fringe are carrying most of the activity right now, with a mix of house-and-land packages and smaller townhouse developments aimed at buyers priced out of Melbourne's inner suburbs.",
               "Prices here still sit below the metro growth corridors, though settlement timelines are running a little longer than they were two years ago as builders work through longer order books.",
               "If you're weighing Geelong against somewhere closer to the city, the trade-off is straightforward: more land, more house, longer commute. Worth checking train timetables before you fall in love with a floor plan."]),
    dict(slug='whats-new-in-clyde-north', region='south-east', place='Clyde North', img='img/guides/clyde-north.webp',
         intro='Estates, schools and the trade-offs of buying at the edge of the South East corridor.', body=[]),
    dict(slug='whats-new-in-tarneit', region='western', place='Tarneit', img='img/guides/tarneit.webp',
         intro='Rail access, land sizes and what Tarneit buyers ask us most.', body=[]),
    dict(slug='whats-new-in-mickleham', region='northern', place='Mickleham', img='img/guides/mickleham.webp',
         intro="The north's fastest-filling estates and what's still to come.", body=[]),
    dict(slug='whats-new-in-bendigo', region='regional', place='Bendigo', img='img/guides/bendigo.webp',
         intro='Why regional buyers are looking past Ballarat, and what new stock looks like.', body=[]),
    dict(slug='whats-new-in-officer', region='south-east', place='Officer', img='img/guides/officer.webp',
         intro='A smaller market with longer build queues. What that means for your timeline.', body=[]),
    dict(slug='whats-new-in-wyndham-vale', region='western', place='Wyndham Vale', img='img/guides/wyndham-vale.webp',
         intro="Townhouses, apartments and the west's mid-price sweet spot.", body=[]),
]

# New To Know - buyer education FAQs. Plain, no wordplay (legal and process content).
FAQS = [
    ('What does "settlement" actually mean?',
     "Settlement is the day ownership legally transfers to you. You pay the remaining balance, get the keys, and it's officially yours. "
     "For an off-the-plan home, that day comes once construction is finished and an occupancy certificate is issued, not on whatever date was written on your contract."),
    ('What happens if my build is delayed?',
     "Most contracts allow for some delay before you have any rights to act. Check the sunset clause: it sets the latest date the developer can finish by. "
     "Ask the developer for their current build programme and how many weeks of delay the contract allows, and get a solicitor to read that clause before you sign."),
    ("What's the difference between a deposit and a holding deposit?",
     "A holding deposit is a small, usually refundable amount that takes a property off the market while you decide. "
     "A deposit is paid when you sign the contract, is commonly around 10% of the price, and is held in trust until settlement. Ask in writing whether any amount is refundable and when."),
    ("Can I make changes after I've signed?",
     "Sometimes, but changes after signing are called variations and usually cost more, take longer and can push out your settlement date. "
     "Ask what the cut-off is for changes and get every variation priced and agreed in writing."),
    ('What should I check before signing a contract with a developer?',
     "Have a solicitor or conveyancer review the contract and vendor statement. Check the sunset clause, what's included in the price, "
     "what site costs could change, the deposit terms, and the developer's history on recent projects. If something is vague, ask for it in writing."),
]

# For Developers stats. Keep these to things that are true today.
DEV_STATS = [
    ('No', 'lock-in contracts', '#FFB8BC', 'M45 50L203.601 0L380 27L416 241L203.601 305L0 210L45 50Z', '0 0 416 305'),
    ('100%', 'of listings show a real settlement date and full pricing', '#C4DBD8', 'M0 55.1128L226.605 0L416 58.4865L411.495 195.151L248.023 338L4.51076 201.899L0 55.1128Z', '0 0 416 338'),
    ('VIC-wide', 'reach across every growth corridor and region', '#B2C7DE', 'M20.7467 72.7561L265.324 0L416 125.967V245.415L193.258 316L50.2253 260.618L0 165.057L20.7467 72.7561Z', '0 0 416 316'),
]
