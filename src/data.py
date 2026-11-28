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

# Listings. One dict per home. Each gets a page at /homes/<slug>/.
#   listed     - date it went live (YYYY-MM-DD). The NEW badge shows for 7 days after this, then drops off by itself.
#   settles    - estimated settlement date (YYYY-MM-DD). Cards show the quarter, the listing shows the date.
#   price      - full price in dollars. breakdown must add up to it exactly (the build checks).
#   photos     - files in public/img/listings/. First one is the card image.
#   developer  - key in DEVELOPERS below.
_INCL = ['Ducted heating and cooling throughout', 'Stone benchtops to kitchen and bathrooms', '900mm cooktop and 600mm oven',
         'Landscaped front yard', 'Fencing to all boundaries', 'Driveway and letterbox', 'Flyscreens to all windows',
         'Site costs to standard block conditions']
_RISK = ('weather delays during the framing stage over winter, and council timing on the final occupancy certificate, '
         'which has added 2-4 weeks in this council area.')

LISTINGS = [
    dict(slug='3-bed-house-land-clyde-north', sample=True, title='3-bed house & land', suburb='Clyde North', region='south-east',
         type='house-land', developer='example-homes', listed='2026-11-26', settles='2027-10-14', starts='2026-03', build='~18 months',
         price=612000, breakdown=[('Base house & land price', 561400), ('Site costs (standard block)', 18600),
                                  ('Standard inclusions package', 26000), ('Council & connection fees', 6000)],
         beds=3, baths=2, cars=2, land=350, size=210, storeys='Single', orientation='North rear', photos=['01'],
         inclusions=_INCL, risk=_RISK),
    dict(slug='4-bed-house-land-tarneit', sample=True, title='4-bed house & land', suburb='Tarneit', region='western',
         type='house-land', developer='example-homes', listed='2026-11-25', settles='2027-03-20', starts='2026-02', build='~14 months',
         price=548000, breakdown=[('Base house & land price', 502000), ('Site costs (standard block)', 16000),
                                  ('Standard inclusions package', 24000), ('Council & connection fees', 6000)],
         beds=4, baths=2, cars=2, land=392, size=228, storeys='Single', orientation='East rear', photos=['02'],
         inclusions=_INCL, risk=_RISK),
    dict(slug='3-bed-house-land-armstrong-creek', sample=True, title='3-bed house & land', suburb='Armstrong Creek', region='geelong',
         type='house-land', developer='coastline-built', listed='2026-11-10', settles='2026-12-18', starts='2025-11', build='~12 months',
         price=479000, breakdown=[('Base house & land price', 441000), ('Site costs (standard block)', 12000),
                                  ('Standard inclusions package', 20500), ('Council & connection fees', 5500)],
         beds=3, baths=2, cars=1, land=320, size=180, storeys='Single', orientation='North rear', photos=['03'],
         inclusions=_INCL, risk=_RISK),
    dict(slug='3-bed-townhouse-officer', sample=True, title='3-bed townhouse', suburb='Officer', region='south-east',
         type='townhouse', developer='example-homes', listed='2026-11-27', settles='2027-06-30', starts='2026-05', build='~13 months',
         price=585000, breakdown=[('Base price', 563000), ('Standard inclusions package', 16000), ('Council & connection fees', 6000)],
         beds=3, baths=2, cars=1, land=180, size=165, storeys='Double', orientation='North front', photos=['04'],
         inclusions=_INCL[:4] + _INCL[6:7], risk=_RISK),
    dict(slug='4-bed-house-land-mickleham', sample=True, title='4-bed house & land', suburb='Mickleham', region='northern',
         type='house-land', developer='northline-homes', listed='2026-11-18', settles='2027-08-15', starts='2026-04', build='~16 months',
         price=629000, breakdown=[('Base house & land price', 578000), ('Site costs (standard block)', 19000),
                                  ('Standard inclusions package', 26000), ('Council & connection fees', 6000)],
         beds=4, baths=2, cars=2, land=400, size=236, storeys='Single', orientation='North rear', photos=['05'],
         inclusions=_INCL, risk=_RISK),
    dict(slug='2-bed-apartment-wyndham-vale', sample=True, title='2-bed apartment', suburb='Wyndham Vale', region='western',
         type='apartment', developer='northline-homes', listed='2026-11-05', settles='2027-11-30', starts='2026-06', build='~17 months',
         price=438000, breakdown=[('Apartment price', 432000), ('Owners corporation set-up', 6000)],
         beds=2, baths=1, cars=1, land=None, size=78, storeys='Level 2', orientation='North facing', photos=['06'],
         inclusions=['Split system heating and cooling', 'Stone benchtops to kitchen and bathroom', 'Induction cooktop', 'Secure car space', 'Storage cage'],
         risk='lift and services fit-out can push practical completion by 4-6 weeks on mid-rise buildings.'),
    dict(slug='3-bed-house-land-donnybrook', sample=True, title='3-bed house & land', suburb='Donnybrook', region='northern',
         type='house-land', developer='northline-homes', listed='2026-10-30', settles='2027-05-12', starts='2026-01', build='~15 months',
         price=559000, breakdown=[('Base house & land price', 515000), ('Site costs (standard block)', 15000),
                                  ('Standard inclusions package', 23000), ('Council & connection fees', 6000)],
         beds=3, baths=2, cars=2, land=336, size=196, storeys='Single', orientation='West rear', photos=['07'],
         inclusions=_INCL, risk=_RISK),
    dict(slug='4-bed-house-land-bendigo', sample=True, title='4-bed house & land', suburb='Huntly', region='regional',
         type='house-land', developer='coastline-built', listed='2026-10-22', settles='2027-02-26', starts='2025-12', build='~12 months',
         price=512000, breakdown=[('Base house & land price', 472000), ('Site costs (standard block)', 14000),
                                  ('Standard inclusions package', 21000), ('Council & connection fees', 5000)],
         beds=4, baths=2, cars=2, land=512, size=220, storeys='Single', orientation='North rear', photos=['08'],
         inclusions=_INCL, risk=_RISK),
    dict(slug='3-bed-townhouse-pakenham', sample=True, title='3-bed townhouse', suburb='Pakenham', region='south-east',
         type='townhouse', developer='example-homes', listed='2026-11-14', settles='2027-09-01', starts='2026-05', build='~15 months',
         price=569000, breakdown=[('Base price', 548000), ('Standard inclusions package', 15000), ('Council & connection fees', 6000)],
         beds=3, baths=2, cars=2, land=200, size=172, storeys='Double', orientation='North rear', photos=['09'],
         inclusions=_INCL[:4] + _INCL[6:7], risk=_RISK),
]

# Developers. Shown on each listing under "Who's building this".
#   checked - the plain-English result of Newlo's own check. Leave '' until a check is done; the line then hides.
DEVELOPERS = {
    'example-homes': dict(name='Example Homes', note='Sample developer', projects=14,
        checked='We looked at their last two projects: both settled within six weeks of the original estimate, finishes matched '
                'the display home inspected at contract stage, and no major defects were reported at handover.', checked_count=2),
    'northline-homes': dict(name='Northline Homes', note='Sample developer', projects=9,
        checked='We looked at their last two projects: one settled on time, one ran nine weeks late because of a supplier change. '
                'Both handed over with minor defects that were fixed within the maintenance period.', checked_count=2),
    'coastline-built': dict(name='Coastline Built', note='Sample developer', projects=6, checked='', checked_count=0),
}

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
