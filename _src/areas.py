"""Text for the city pages, the service areas page and the collision reporting list."""
import specialty
from design import CERTIFICATE_NUMBER, PHONE, SMS, TEL

OPERATOR_LOOKUP = "https://www.clientinformation.mto.gov.on.ca/tssea"

MISSISSAUGA_HOODS = [
    "City Centre &amp; Square One", "Port Credit", "Streetsville", "Meadowvale", "Meadowvale Village", "Erin Mills",
    "Churchill Meadows", "Lisgar", "Malton", "Cooksville", "Clarkson", "Lorne Park", "Lakeview", "Mineola",
    "Applewood", "Rathwood", "Hurontario", "Mississauga Valleys", "Heartland", "East Credit", "Sheridan", "Fairview",
]
MISSISSAUGA_ROADS = [
    "Hurontario Street", "Dundas Street", "Eglinton Avenue", "Mavis Road", "Erin Mills Parkway",
    "Winston Churchill Boulevard", "Lakeshore Road", "Airport Road (Pearson area)",
]

AREA_BLURBS = {
    "Brampton": "Local breakdown assistance and vehicle transport in Brampton, including Bramalea and Mount Pleasant, subject to availability.",
    "Oakville": "Local service in Oakville, from Bronte to Glen Abbey, subject to availability.",
    "Etobicoke": "Local service in Etobicoke, including commercial areas and hotels, subject to availability.",
    "Burlington": "For a tow from Burlington to an Oakville repair shop, confirm the receiving entrance, key handoff and whether the shop can accept a non-running car.",
    "Vaughan": "For a pickup in a Vaughan plaza, give the nearest storefront, parking row and driveway. Mention if the exit is gated or the car has a damaged wheel.",
    "Halton Hills": "For a car stuck near Georgetown or Acton, name the nearest crossroad and describe the ground between the vehicle and the driveway.",
    "Milton": "For a dealer or yard pickup in Milton, check the release hours, who holds the keys and which gate a truck can use. Tell us if the car can roll.",
    "Toronto": "For a condo pickup in Toronto, send the ramp street, parking level and clearance. Tell us whether the concierge needs to arrange vehicle access.",
}

AREA_HELP = {
    "Burlington": (specialty.FLATBED, "Flatbed loading and drop-off"),
    "Vaughan": ("/services/flat-tire-change.html", "Check spare tire options"),
    "Halton Hills": (specialty.RECOVERY, "Request a winch-out assessment"),
    "Milton": ("/services/vehicle-transport.html", "Arrange vehicle transport"),
    "Toronto": (specialty.GARAGE, "Check underground access"),
}


# Where a collision is reported depends on where it happened. Read on each police service's own page
# on 2026-12-23. Check again every quarter: centres move and hours change.
REPORT_ANCHOR = "/services/accident-recovery.html#where-to-report"
PEEL_REPORTS = "https://www.peelpolice.ca/reporting-records/report-a-crime-or-incident/collision-reporting/"
HALTON_REPORTS = "https://www.haltonpolice.ca/reporting/report-a-collision/"
TORONTO_REPORTS = "https://www.tps.ca/services/collision-reporting/"
YORK_REPORTS = "https://www.yrp.ca/reports-and-services/report-something/report-motor-vehicle-collision"
REPORTING = (
    ("Mississauga and Brampton",
     "Use any Peel police centre: 3030 Erin Mills Parkway or 7150 Mississauga Road in Mississauga, or Shoppers World Brampton at 499 Main Street South. "
     "The Mississauga Road centre closes on weekends. During business hours, a car towed from the scene goes straight to a centre.",
     PEEL_REPORTS, "Peel police hours and rules"),
    ("Etobicoke and Toronto",
     "Toronto police centres are at 113 Toryork Drive in North York and 39 Howden Road in Scarborough. Every vehicle towed from the scene must go directly to one of them.",
     TORONTO_REPORTS, "Toronto police hours and rules"),
    ("Oakville", "Halton police centre at 95 Oak Walk Drive, closed on weekends. Halton asks you to start the report online first.",
     HALTON_REPORTS, "Halton police hours and rules"),
    ("Burlington", "Halton police centre at 3800 Constable Henshaw Boulevard. Start the report online first.",
     HALTON_REPORTS, "Halton police hours and rules"),
    ("Milton and Halton Hills", "Both use the Halton police centre at 7930 Hornby Road in Halton Hills, closed on Sundays. Start the report online first.",
     HALTON_REPORTS, "Halton police hours and rules"),
    ("Vaughan", "York police take these reports online. Call 1-866-876-5423 for an incident number first, then send the report within 72 hours.",
     YORK_REPORTS, "York police steps"),
)
CITY_REPORT = {
    "Mississauga": "Peel police centres on Erin Mills Parkway and Mississauga Road",
    "Brampton": "Peel police centre at Shoppers World Brampton",
    "Etobicoke": "Toronto police centre at 113 Toryork Drive, North York",
    "Oakville": "Halton police centre at 95 Oak Walk Drive",
    "Burlington": "Halton police centre at 3800 Constable Henshaw Boulevard",
    "Milton": "Halton police centre at 7930 Hornby Road, Halton Hills",
    "Halton Hills": "Halton police centre at 7930 Hornby Road",
    "Toronto": "Toronto police centres at 113 Toryork Drive and 39 Howden Road",
    "Vaughan": "York police take reports online, after you call for an incident number",
}
NEARBY = {
    "Mississauga": ("Oakville", "Brampton", "Etobicoke", "Milton"),
    "Brampton": ("Mississauga", "Vaughan", "Halton Hills"),
    "Etobicoke": ("Mississauga", "Toronto", "Vaughan"),
    "Oakville": ("Mississauga", "Burlington", "Milton"),
    "Toronto": ("Etobicoke", "Vaughan", "Mississauga"),
    "Milton": ("Oakville", "Burlington", "Halton Hills", "Mississauga"),
    "Burlington": ("Oakville", "Milton"),
    "Vaughan": ("Brampton", "Etobicoke", "Toronto"),
    "Halton Hills": ("Brampton", "Milton", "Mississauga"),
}


GTA_CITY_PAGES = {
    "Brampton": (
        "City",
        "Need a tow truck in Brampton? Call or text for towing or roadside assistance. Share the pickup entrance, vehicle condition and repair shop address.",
        "If your vehicle breaks down in Brampton, tell dispatch what happened, where the vehicle is parked, and where you want it taken. We provide towing and roadside assistance in Brampton, with dispatch available 24/7.",
        (
            ("Find the right entrance in Bramalea or Mount Pleasant",
             "In a shopping lot or at a multi-entrance property, send the entrance street, nearest storefront and parking row. A pin at the vehicle is more useful than the address of the whole property."),
            ("Arrange a repair shop drop-off",
             "Confirm which driveway or service bay the shop wants used. For an after-hours drop-off, ask how the shop receives keys. Tell dispatch if a wheel is locked, the car cannot shift into neutral, or you do not have the key."),
        ),
    ),
    "Etobicoke": (
        "AdministrativeArea",
        "Need towing or roadside assistance in Etobicoke? Call or text with the pickup entrance, vehicle details and destination for an upfront quote.",
        "ABR PRO Towing - Roadside Assistance provides towing and roadside assistance in Etobicoke. Call or text dispatch 24/7 and tell us which street or driveway gives access to your vehicle.",
        (
            ("Share the vehicle entrance, especially at condos",
             "Near Humber Bay or Mimico, a building address can lead to the lobby while the vehicle is in a garage off another street. Send the driveway or entrance pin, parking level and stall. If the gate needs concierge access, tell dispatch who can open it."),
            ("Let dispatch check garage access",
             "Share the lowest posted clearance you know, whether the vehicle can roll and steer, and whether the keys are available. Dispatch checks access and equipment before confirming a garage pickup."),
        ),
    ),
    "Oakville": (
        "City",
        "Need roadside assistance or a tow in Oakville? Call or text with your pickup location and destination for availability and an upfront quote.",
        "Need a tow truck in Oakville or help where you’re parked? Call or text dispatch 24/7 to check availability and get an upfront quote.",
        (
            ("Car won’t start or have a flat tire?",
             "For a no-start in Glen Abbey or a flat tire in Bronte, send the nearest intersection and the entrance to use. Tell us what happens when you turn the key or whether you have a usable spare. We’ll check if roadside assistance can save you a tow."),
            ("Identify the driveway and unit around Speers Road",
             "At a business park or dealership with several entrances, share the unit or service department and mark the driveway used for vehicle access. Tell dispatch where the vehicle is parked and whether there is room to load it."),
            ("Plan a scheduled move or dealership handoff",
             "Give the pickup and receiving addresses, the vehicle make and model, and whether it starts, rolls and steers. For a tow to a shop on Speers Road, check if it accepts after-hours drop-offs and where the driver should leave the keys."),
        ),
    ),
    "Toronto": (
        "City",
        "Need a tow truck in Toronto? Call or text with the street, parking level and destination. We confirm the arrival time and total before dispatch.",
        "Stuck in a Toronto condo garage or on a street with a parking limit? Call or text dispatch 24/7. We’re based in Mississauga, so ask for the arrival time at your address before you decide.",
        (
            ("Find the garage ramp in Liberty Village, King West or CityPlace",
             "A tower can have its lobby on one street and the garage ramp on another street or a lane. Send a pin at the ramp, the parking level, the stall and the lowest posted height. Tell us who can open the gate at this hour."),
            ("Clear a streetcar track or a live lane first",
             "On Queen, King, Dundas or College, say right away if the car is on or near the tracks. If it’s blocking traffic and you can’t move it safely, stay out of the road and call 911. Then call us with the nearest cross street."),
            ("North York, Scarborough and High Park pickups",
             "For a plaza, name the nearest store and the entrance street. For a side street, say which side the car is on and whether it’s one way. A truck may need to come in from the other end."),
        ),
    ),
    "Milton": (
        "City",
        "Need a tow truck in Milton? Call or text from Old Milton, Willmott or Campbellville with your pickup and destination for a quote before dispatch.",
        "Car won’t start in Milton, or need one moved from a dealer or yard? Call or text dispatch 24/7 with the pickup, the vehicle and where it needs to go.",
        (
            ("Newer streets: Willmott, Harrison and Hawthorne Village",
             "If your garage opens onto a lane behind the house, send a pin on the lane, not the front door, and say if parked cars narrow it. On a newer street that maps don’t show yet, give the nearest main intersection."),
            ("Dealer, auction or yard pickup",
             "Check the release hours, who holds the keys and which gate a truck can use. Ask the yard for the release number and keep the ownership papers ready. Tell us if the car rolls, steers and has air in the tires."),
            ("Campbellville and country roads",
             "Give the number on the address sign at the driveway and the nearest crossroad. Say if the car is on gravel, grass or a slope, because that decides the equipment."),
        ),
    ),
    "Burlington": (
        "City",
        "Need a tow truck in Burlington? Call or text from downtown, Aldershot or Appleby with your parking level or street for a quote before dispatch.",
        "Need a tow or roadside help in Burlington? Call or text dispatch 24/7. Tell us the lot, garage level or street, and which shop or home the car is going to.",
        (
            ("Stuck in the Waterfront Parking Garage?",
             "The city’s downtown garage is at 414 Locust Street. Its levels carry a number and a letter, such as 1A, so send both with your stall and the lowest height sign you pass. In an open city lot, send the lot number from the sign."),
            ("Heading to a shop on Fairview Street or Harvester Road",
             "Confirm which driveway the shop uses for deliveries and whether it can take a car that doesn’t run. After hours, ask where the driver should leave the keys and if the car can stay outside."),
            ("Aldershot, Tyandaga and the escarpment",
             "On a hill or a steep driveway, tell us which way the car faces and whether the parking brake holds. In snow, say how far the wheels are from bare pavement."),
        ),
    ),
    "Vaughan": (
        "City",
        "Need a tow truck in Vaughan? Call or text from Woodbridge, Maple or Concord with your unit, plaza or driveway for a quote before dispatch.",
        "Broken down in Vaughan or moving a car between shops? Call or text dispatch 24/7 with the exact entrance, the vehicle and the destination.",
        (
            ("Concord and Woodbridge industrial units",
             "Several businesses can share one address. Send the unit number, the side of the building and whether the car is at a loading dock or inside a bay. If trucks block the yard at certain hours, tell us when it’s clear."),
            ("Plazas and malls",
             "At a large mall such as Vaughan Mills, give the nearest mall entrance or store and any row marker you can see. In a plaza, name the storefront and the driveway you came in by. Mention a gated exit or a damaged wheel."),
            ("Towers near the Vaughan Metropolitan Centre",
             "Send the garage entrance, parking level and lowest posted height. Ask the building whether a tow needs to be booked with security, and who can meet the driver."),
        ),
    ),
    "Halton Hills": (
        "City",
        "Need a tow truck in Georgetown or Acton? Call or text ABR PRO Towing with your crossroad and vehicle for a quote before dispatch.",
        "Stuck in Georgetown, Acton or on a country road in Halton Hills? Call or text dispatch 24/7. We’re based in Mississauga, so ask for the arrival time before you decide.",
        (
            ("Georgetown and Acton downtown lots",
             "A town lot isn’t an easy place to leave a car overnight: the town’s overnight lot spaces need a monthly permit. If yours won’t start in the evening, call before the lots empty. Name the lot, such as Edith Street or Willow Street, and the street you entered from."),
            ("Glen Williams, Limehouse, Norval and side roads",
             "House numbers can be far apart. Give the number on the address sign, the side road and the nearest line or crossroad, or text a map pin. Say if there’s room for a truck to turn around."),
            ("Off the driveway or in soft ground",
             "Describe the ground between the car and the driveway: snow, mud, grass or a slope. Tell us how deep the wheels sit and which way the car needs to come out. Don’t keep spinning the wheels."),
        ),
    ),
}


CITY_COVERS = {
    "Brampton": "Streets, driveways, shops and parking lots, including Bramalea, Mount Pleasant and downtown",
    "Etobicoke": "Streets, condos and parking garages, including Humber Bay and Mimico",
    "Oakville": "Streets, driveways, dealerships and parking lots, including Glen Abbey, Bronte, Speers Road and downtown",
    "Toronto": "Streets, condo garages and plazas, including downtown, Liberty Village, High Park, North York and Scarborough, when we can reach you",
    "Milton": "Streets, dealers and yards, including Old Milton, Willmott, Hawthorne Village and Campbellville",
    "Burlington": "Streets, garages and shops, including downtown, Aldershot, Tyandaga, Appleby and Fairview Street",
    "Vaughan": "Streets, plazas and industrial units, including Woodbridge, Maple, Concord and Kleinburg",
    "Halton Hills": "Streets, driveways and country roads, including Georgetown, Acton, Glen Williams and Limehouse",
}
CITY_FAQ = {
    "Brampton": [
        ("How do I check a tow truck operator in Brampton?",
         f'The province certifies tow operators, not the city. Ask for the operator’s certificate number. It must also be on the truck. Search it on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a> to see if the operator is registered and what its maximum rates are. Ours is {CERTIFICATE_NUMBER}.'),
        ("Can you tow my car from Brampton to another city?",
         "Yes, from authorized pickups. Send both addresses so the quote covers the whole trip, and check that the shop can take the car. You choose where it goes, unless police or another official directs the tow."),
        ("My car died on a Brampton street. Can it stay there overnight?",
         'Not without permission. Brampton doesn’t allow street parking from 2 to 6 a.m., or for more than three hours. You can ask the city for a free <a href="https://www.brampton.ca/EN/residents/Parking/pages/permission-to-park.aspx">parking consideration</a>, but not during winter weather events. Otherwise, move the car before 2 a.m.'),
        ("My car won’t start in my Brampton driveway. Do I need a tow?",
         'Not always. If the engine clicks or cranks slowly, ask about a <a href="/services/battery-boost.html">battery boost</a> first. If it still won’t start, dispatch can quote a tow to the shop you choose.'),
    ],
    "Etobicoke": [
        ("Does the City of Toronto license tow trucks in Etobicoke?",
         f'Not any more. The <a href="https://www.toronto.ca/services-payments/permits-licences-bylaws/tow-trucks/tow-truck-owners/">city’s licensing ended</a> on January 1, 2024, when Ontario’s towing law took over. Operators now need a provincial certificate. Ours is {CERTIFICATE_NUMBER}, and you can check any operator on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a>.'),
        ("Can you pick up a car from an Etobicoke condo garage at night?",
         f'Dispatch is open 24/7, but the building decides who can enter. Ask the concierge or security who can open the gate, then text us the entrance street, level and lowest posted clearance. See how <a href="{specialty.GARAGE}">underground garage towing</a> works.'),
        ("My car won’t start on an Etobicoke street. How long can it stay?",
         'Where no sign says otherwise, Toronto’s limit is <a href="https://www.toronto.ca/services-payments/streets-parking-transportation/applying-for-a-parking-permit/parking-by-laws-regulations/parking-regulations/">three hours</a>. If the city has declared a major snowstorm, parking on signed snow routes isn’t allowed at all, so ask for a tow or a boost early.'),
        ("Can I text you instead of calling?",
         f'Yes. Text a map pin, the vehicle, what happened and where it needs to go to <a href="{SMS}">{PHONE}</a>. Call if you need an answer right away.'),
    ],
    "Oakville": [
        ("Who can I call for a tow truck in Oakville at night?",
         f'Call or text ABR PRO Towing at <a href="{TEL}">{PHONE}</a> at any hour, including holidays. We’re based in Mississauga, so ask for the arrival time at your address before you decide.'),
        ("Can you tow my car from Oakville to a Mississauga or Burlington shop?",
         "Yes, from authorized pickups. Send both addresses so the quote covers the whole trip, and ask the shop where to leave the car and keys if it’s closed."),
        ("Can a car that won’t start stay on an Oakville street overnight?",
         'Street parking is limited to three hours unless signs say otherwise. For longer, or between 2 and 6 a.m., ask the town for a free <a href="https://www.oakville.ca/transportation-roads/parking/parking-permits/courtesy-on-street-parking-permit/">courtesy permit</a>. Each vehicle can get up to 15 days a year.'),
        ("Is a boost or a tire change enough, or do I need a tow?",
         'Tell dispatch what you see. A slow or clicking start may only need a <a href="/services/battery-boost.html">battery boost</a>, and a flat with a usable spare may only need a <a href="/services/flat-tire-change.html">tire change</a>. A damaged wheel or a car that still won’t start usually needs a tow.'),
    ],
    "Toronto": [
        ("How long can a broken-down car stay on a Toronto street?",
         'Where no sign says otherwise, the limit is <a href="https://www.toronto.ca/services-payments/streets-parking-transportation/applying-for-a-parking-permit/parking-by-laws-regulations/parking-regulations/">three hours</a>. On a permit street you need a permit, and the city sells <a href="https://www.toronto.ca/services-payments/streets-parking-transportation/applying-for-a-parking-permit/temporary-on-street-parking/">24-hour and 48-hour ones</a> to residents and their guests. In a declared major snowstorm, snow routes must be clear.'),
        ("My car is gone from a Toronto street. Was it towed?",
         "Call Toronto police at 416-808-2222. After snow clearing, a car may have been moved to a nearby street or a Green P lot instead of a yard. We don’t hold city-towed cars, but once yours is released we can take it to a shop or home."),
        ("Can you come to Toronto from Mississauga?",
         f'Often, yes, but we check the pickup first. Call or text <a href="{TEL}">{PHONE}</a> with the address and ask for the arrival time. If a closer truck makes more sense in an emergency, take it. Check any operator on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a>.'),
        ("Can you get my car out of a condo garage?",
         f'It depends on the height, the ramp and the space around the car. Send those details with a photo if you can. See how <a href="{specialty.GARAGE}">underground garage towing</a> works.'),
    ],
    "Milton": [
        ("Can my car stay on a Milton street overnight?",
         'Only with an exception. Milton limits street parking to five hours and doesn’t allow it from 2 to 6 a.m. You can request a <a href="https://www.milton.ca/parking-transportation/parking/parking-exceptions/">parking exception</a> online, up to 25 a year for each plate. It counts only once you have a confirmation number, and snow clearing cancels it.'),
        ("Can you tow a car from Milton to Mississauga or Oakville?",
         "Yes, from authorized pickups. Send both addresses so the quote covers the whole trip. If the shop is closed when you arrive, ask where to leave the car and keys."),
        ("I bought a car that doesn’t run. Can you pick it up in Milton?",
         'Yes. Have the seller confirm the car is ready and paid for, then send us the address and a photo. See <a href="/services/vehicle-transport.html">vehicle transport</a> for how booking works.'),
    ],
    "Burlington": [
        ("Can I leave a broken-down car on a Burlington street overnight?",
         'Not without an exemption. Burlington doesn’t allow street parking from 1 to 6 a.m. or for more than five hours. Ask for a <a href="https://www.burlington.ca/roads-parking-and-traffic/parking/parking-rules-and-exemptions/">parking exemption</a> first: each plate gets up to 15 days a year, and the city won’t cancel a ticket you got before asking.'),
        ("Is there somewhere legal to leave it downtown?",
         'The city says parking is free overnight in the <a href="https://www.burlington.ca/roads-parking-and-traffic/parking/parking-in-downtown-burlington/">Waterfront Parking Garage</a> at 414 Locust Street. Check the signs, and ask us about height limits before you plan a tow from inside.'),
        ("Can you tow my car from Burlington to Mississauga?",
         "Yes, from authorized pickups. Send both addresses, and say if a wheel is locked or the car won’t go into neutral. You get the total before we send a truck."),
    ],
    "Vaughan": [
        ("Can a car that won’t start stay on a Vaughan street?",
         'For a while. The limit is three hours between 6 a.m. and 6 p.m., and you need a permit from 2 to 6 a.m. <a href="https://www.vaughan.ca/residential/roads-and-traffic/parking-enforcement">Vaughan’s parking rules</a> also ban street parking while plows are clearing, even with a permit.'),
        ("I had a minor collision in Vaughan. Where do I take the car?",
         f'York police take these reports online. Call 1-866-876-5423 first. They tell you if your collision qualifies and give you an incident number, then you report within 72 hours. That means the car can usually go straight to your shop or home. See <a href="{REPORT_ANCHOR}">the steps for each city</a>.'),
        ("Can you move a car between two shops in Vaughan?",
         f'Yes, once both shops agree on a time. Send the unit numbers and say if the car rolls and steers. For a low car or one with drivetrain damage, ask about <a href="{specialty.FLATBED}">flatbed towing</a>.'),
    ],
    "Halton Hills": [
        ("Can I leave my car on a Georgetown or Acton street overnight in winter?",
         'No. From November 15 to April 15, <a href="https://www.haltonhills.ca/parking">the town bans street parking</a> from 2 to 6 a.m. If the car won’t start, sort out a boost or a tow before 2 a.m., or move it to a private driveway. The rest of the year, the limit is six hours unless a sign says otherwise.'),
        ("Can you pull my car out of a snowbank or soft ground?",
         f'Often, if a truck can stand on firm ground close enough. Text a photo that shows the car and the driveway. See what to tell us before a <a href="{specialty.RECOVERY}">winch-out</a>.'),
        ("How long will a truck take to reach Halton Hills?",
         f'It depends on where the truck is, the roads and the weather. Call <a href="{TEL}">{PHONE}</a> and ask for a time at your address before you agree.'),
    ],
}


CITY_PICKUPS = {
    "Brampton": f"""
    <h2>Stuck in a downtown parking garage?</h2>
    <p>For the City Hall garage, the building address is on Wellington Street West but vehicles enter from George Street South. Confirm the garage name on the <a href="https://www.brampton.ca/en/residents/Parking/Pages/municipal-parking-garages.aspx">City of Brampton garage list</a>. Send the level and clearance for an <a href="{specialty.GARAGE}">underground towing assessment</a>.</p>
    <p>For a car that needs to go from Brampton to a Mississauga mechanic, tell us about any locked wheels and the shop’s receiving hours when requesting a <a href="{specialty.FLATBED}">flatbed quote</a>.</p>""",
    "Etobicoke": f"""
    <h2>How much does a tow truck cost in Etobicoke?</h2>
    <p>For a no-start in a Mimico visitor stall, ask if a <a href="/services/battery-boost.html">jump start at the stall</a> could save a trip to the shop. If the car needs to leave, ask what the <a href="{specialty.GARAGE}">garage pickup</a> includes.</p>
    <p>For a trip to a shop in Mississauga, compare quotes for the same destination. Check whether moving the car from the stall to a loading point, the <a href="{specialty.FLATBED}">flatbed trip</a> and applicable tax are all in the total.</p>""",
    "Oakville": f"""
    <h2>Need a tow truck in a downtown Oakville lot?</h2>
    <p>Send the lot number from the sign and the side street you used to enter. The <a href="https://www.oakville.ca/transportation-roads/parking/find-parking/parking-lots-and-garages/">Town of Oakville parking guide</a> lists numbered lots. If you’re below ground, include the level and check the <a href="{specialty.GARAGE}">garage access details</a>.</p>
    <p>For a low car going to a Speers Road shop, ask about <a href="{specialty.FLATBED}">flatbed towing</a> and describe the available loading space. If a plow bank has trapped your car in a driveway, ask about a <a href="{specialty.RECOVERY}">winch-out</a> before booking a trip to the shop.</p>""",
    "Toronto": f"""
    <h2>Boost, tire change or tow?</h2>
    <p>If the car clicks or the lights are dim, ask if a <a href="/services/battery-boost.html">boost at your stall</a> could work before you book a tow. With a flat, check for a usable spare and the wheel-lock key, then ask about a <a href="/services/flat-tire-change.html">spare tire change</a>. If the car has to leave a <a href="{specialty.GARAGE}">garage</a>, ask how it will reach the truck.</p>""",
    "Milton": f"""
    <h2>Before you book a tow in Milton</h2>
    <p>On a cold morning, a <a href="/services/battery-boost.html">battery boost</a> in the driveway may be all you need. For a car that sits low or has no keys, ask about a <a href="{specialty.FLATBED}">flatbed</a> and send a photo of the wheels. Out of gas on a country road? Ask about <a href="{specialty.FUEL}">fuel delivery</a> and say if it’s gas or diesel.</p>""",
    "Burlington": f"""
    <h2>Low cars, motorcycles and garages</h2>
    <p>For a low car or an all-wheel-drive car going to a shop, ask about <a href="{specialty.FLATBED}">flatbed towing</a>. For a bike, say if it rolls and how heavy it is when you ask about <a href="{specialty.MOTORCYCLE}">motorcycle towing</a>. If you’re inside a garage, check the <a href="{specialty.GARAGE}">access details</a> first.</p>""",
    "Vaughan": f"""
    <h2>Vans, fleets and flat tires</h2>
    <p>For a loaded work van, tell us the weight on board and whether the back doors need to stay reachable. With a flat, ask about a <a href="/services/flat-tire-change.html">spare tire change</a> before you book a tow. For a move you can plan, send both addresses for <a href="/services/vehicle-transport.html">vehicle transport</a>.</p>""",
    "Halton Hills": f"""
    <h2>Winter help in Georgetown and Acton</h2>
    <p>A car that won’t crank may only need a <a href="/services/battery-boost.html">boost</a>. One that’s stuck may need a <a href="{specialty.RECOVERY}">winch-out</a> and no tow at all. Tell dispatch which it is, and if the driveway has been plowed. Keys locked in a running car? Say so first and ask about a <a href="/services/car-lockout.html">lockout</a>.</p>""",
}


# An example photo for each city page. The caption says what it shows and never names a place we can't prove.
CITY_PHOTO = {
    "Brampton": ("tow-truck-cargo-van-dollies", "a cargo van on tow dollies"),
    "Etobicoke": ("underground-garage-tow-dollies", "a car on tow dollies in a parking garage"),
    "Oakville": ("sports-car-on-flatbed", "a low car strapped on a flatbed"),
    "Toronto": ("suv-tow-dollies", "an SUV on tow dollies near condo towers"),
    "Milton": ("classic-car-on-flatbed", "a classic car strapped for transport"),
    "Burlington": ("underground-garage-tow-dollies", "a car on tow dollies in a parking garage"),
    "Vaughan": ("tow-truck-cargo-van-dollies", "a cargo van on tow dollies"),
    "Halton Hills": ("winter-pickup-tow-dollies", "a pickup on tow dollies in snow"),
}
