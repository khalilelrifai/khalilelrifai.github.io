"""Service-specific dispatch information shared by the service and local pages."""
from html import escape


GARAGE = "/services/underground-towing.html"
FLATBED = "/services/flatbed-towing.html"
RECOVERY = "/services/winch-out-recovery.html"
FUEL = "/services/fuel-delivery.html"
MOTORCYCLE = "/services/motorcycle-towing.html"


GUIDES = {
    GARAGE: {
        "name": "Underground Garage Towing",
        "short": "Car stuck in a condo or parking garage? Check the entrance, level and clearance before arranging a tow.",
        "title": "Underground Towing in Mississauga & the GTA",
        "desc": "Need a tow from a condo or parking garage in Mississauga or the GTA? Call or text the entrance, parking level and posted clearance for an access check and quote.",
        "h1": "Underground parking garage towing in Mississauga and the GTA",
        "lead": "Car stuck in a condo, plaza or office garage? Call or text the vehicle entrance, parking level and lowest posted clearance, because a street address can take the driver to the lobby. Dispatch checks access and equipment before confirming a pickup.",
        "bullets": ["Entrance street, ramp or gate", "Level, zone and stall or pillar", "Clearance, vehicle and key access"],
        "body": """<h2>Is the car stuck, or will it just not start?</h2>
<p>If the dash lights dim or you hear clicking, ask whether a <a href="/services/battery-boost.html">battery boost</a> at your stall could avoid a tow. For a flat tire, tell us if you have a usable spare. If the car needs to leave the garage, tell us which wheels can move and where it needs to go.</p>
<h2>What matters for a low-clearance pickup</h2>
<ol>
  <li><strong>Identify the vehicle entrance.</strong> At a condo, check whether visitors and residents use different ramps. Tell us if a concierge or building contact needs to open a gate. Keep access codes private.</li>
  <li><strong>Describe the route to the stall.</strong> Give the posted height and units if known. A second ramp, a tight turn or a lower sign between levels can change the options. If you don’t know the clearance, say so.</li>
  <li><strong>Describe the car in place.</strong> Is it facing in or out? Is a pillar beside it? Tell us about a locked wheel, missing keys or a vehicle that won’t shift out of park. There’s no need to move it to check.</li>
</ol>
<div class="callout"><p><strong>Near Square One?</strong> Identify the mall, condo or municipal garage by name. For example, the <a href="https://www.mississauga.ca/services-and-programs/transportation-and-streets/parking/paid-parking/parking-garages/">City of Mississauga</a> lists both the Civic Centre and Central Library garage entrances on Duke of York Boulevard. Include the facility name and level with the street.</p></div>
<h2>From the parking stall to the repair shop</h2>
<p>An underground pickup can involve two separate steps. Ask how the car will reach a suitable loading area and how it will travel to the shop. If you need a <a href="/services/flatbed-towing.html">flatbed</a>, mention that when you call. We’ll explain what the quote covers and what needs an on-site check before you approve work.</p>
""",
        "faq": [
            ("Can a tow truck enter any underground garage?", "No. The posted height is only one part of the access check. The ramp, turns, overhead obstructions and space around the vehicle also matter. Dispatch must confirm a suitable option for your garage."),
            ("What should I text if my map pin shows the wrong tower?", "Send the street at the vehicle entrance, tower or garage name, level and nearest stall or pillar number. Include the vehicle make and model and the problem you noticed."),
            ("Can I request a tow from a visitor stall?", "Tell us whether you’re authorized to move the vehicle and who can provide access. This service is for a vehicle you can authorize us to move. For a parking complaint, contact property management."),
        ],
    },
    FLATBED: {
        "name": "Flatbed Towing",
        "short": "Need the whole vehicle carried on a truck? Check loading space, vehicle requirements and the drop-off.",
        "title": "Flatbed Towing in Mississauga & the GTA",
        "desc": "Request a flatbed tow in Mississauga or the GTA. Share the vehicle model, wheel condition, loading space and destination for an equipment check and quote.",
        "h1": "Flatbed towing in Mississauga and the GTA",
        "lead": "A flatbed carries the whole vehicle off the road. Call or text the year, make, model and both addresses. Tell us if the car sits low, has a locked wheel or needs a specific transport method.",
        "bullets": ["Vehicle model and transport instructions", "Wheel condition and loading space", "Receiving address and drop-off hours"],
        "body": """<h2>When should I ask for a flatbed tow truck?</h2>
<p>Check the towing section of the owner’s manual if it’s available. If it specifies that all wheels must be off the ground, share that instruction with dispatch. For an AWD vehicle, an EV or a sports car, give the exact model and any changes to the ride height. Dispatch checks the requirements for that vehicle.</p>
<h2>Can the truck load and unload at both ends?</h2>
<ul>
  <li><strong>At the pickup</strong>, describe the driveway slope, space in front of the car and any tight turns. Tell us if the car starts, rolls and steers, or what you already know if it doesn’t.</li>
  <li><strong>In a garage</strong>, check <a href="/services/underground-towing.html">underground towing access</a> first. A vehicle may need to reach a suitable outdoor loading point before it can travel on a flatbed.</li>
  <li><strong>At the destination</strong>, confirm the receiving driveway and where the shop wants a non-running vehicle left. For an after-hours drop, ask how the shop accepts keys.</li>
</ul>
<div class="callout"><p><strong>Example for a dealer handoff</strong> If you’re moving a car from Mississauga to a service department on Speers Road in <a href="/towing-oakville.html">Oakville</a>, send the service entrance and unit number. A showroom address can lead to a different driveway.</p></div>
<h2>How much does a flatbed tow cost?</h2>
<p>Distance is only part of the quote. A car that rolls straight onto a bed is a different job from one with damaged wheels or limited clearance. Ask for the total with loading, mileage, unloading and applicable tax. For a planned dealer or auction move, see <a href="/services/vehicle-transport.html">scheduled vehicle transport</a>.</p>
""",
        "faq": [
            ("Can you transport a car that won’t start?", "Tell us whether the keys are available, the wheels are free and the car can shift into neutral. A no-start and a car with locked wheels may need different loading arrangements."),
            ("Can a lowered car go on a flatbed?", "Tell dispatch about the front lip, ground clearance and driveway angle. Equipment and loading space must be checked before a pickup can be accepted."),
            ("Does a flatbed quote include pulling a vehicle out of snow?", 'Mention the snow before booking. A <a href="/services/winch-out-recovery.html">winch-out</a> may be needed first. Ask dispatch to identify the recovery and transport work in the quote.'),
        ],
    },
    RECOVERY: {
        "name": "Winch-Out and Vehicle Recovery",
        "short": "Stuck in snow, mud or a ditch? Explain where the wheels are and whether you’ll also need a tow.",
        "title": "Winch-Out & Vehicle Recovery in Mississauga & the GTA",
        "desc": "Car stuck in snow, mud or a ditch in Mississauga or the GTA? Call for a winch-out assessment. Describe the ground, vehicle position and nearest safe access.",
        "h1": "Winch-out and vehicle recovery in Mississauga and the GTA",
        "lead": "If you’re in immediate danger or in a live traffic lane, call 911 first. For a vehicle stuck off the road or on an accessible property, call or text the nearest entrance and describe where the wheels are.",
        "bullets": ["Safe location and nearest access", "Ground surface and vehicle position", "Visible damage and onward towing needs"],
        "body": """<h2>Do you need a winch-out, a tow or both?</h2>
<p>A winch-out helps move a stuck vehicle to accessible ground. A tow takes it to another destination. If the car is already on firm pavement and won’t start, ask about a <a href="/services/battery-boost.html">jump start</a> or <a href="/services/emergency-towing.html">breakdown tow</a> instead.</p>
<h2>Stuck in snow? Do this first</h2>
<ol>
  <li><strong>Get safe first.</strong> Keep away from traffic and from a car that’s leaning. If a storm traps you, stay inside the vehicle.</li>
  <li><strong>Stop spinning the wheels.</strong> Spinning can dig the tires in deeper and make the recovery harder.</li>
  <li><strong>Keep the exhaust pipe clear of snow</strong>, if you can reach it safely, before and while the engine runs. A blocked pipe can push carbon monoxide into the car.</li>
</ol>
<h2>What to tell dispatch about the ground</h2>
<ul>
  <li><strong>Snowbank or icy driveway</strong> — say whether the wheels are buried, the car is resting on packed snow or a plow bank blocks the entrance.</li>
  <li><strong>Mud or soft ground</strong> — describe which wheels have sunk and how far the vehicle is from a firm driveway or parking surface.</li>
  <li><strong>Ditch or slope</strong> — describe the angle and any obvious obstacles only from a safe location. Say if the vehicle is leaning, damaged or near water. Don’t approach it to take measurements.</li>
</ul>
<div class="callout"><p><strong>Restricted towing zones are excluded.</strong> If you’re safe and need a tow in a restricted zone, call 511. See <a href="https://www.ontario.ca/page/tow-zone-program">Ontario’s Tow Zone Program</a>. If there was a collision, tell us about any official instructions before arranging <a href="/services/accident-recovery.html">accident recovery</a>.</p></div>
<h2>How a recovery quote works</h2>
<p>For a snowed-in parking lot in Mississauga or a soft driveway near Georgetown, share the entrance a truck could use. The quote can depend on how far the wheels are from firm ground, how deep they sit, the equipment needed and the time the work takes. Those details also decide whether the recovery is possible. Ask what can be quoted now, what needs an on-site assessment and whether onward towing is included. Agree to any additional work and its price before it begins.</p>
""",
        "faq": [
            ("Can I request a ditch pull without booking a tow?", "Yes, you can request a recovery assessment on its own. If there is damage or the vehicle cannot be driven safely, ask for a separate quote to take it to a repair shop."),
            ("Do you need a photo to quote a winch-out?", "Start with a call and describe what you can see safely. If details are unclear, dispatch may need an on-site assessment. Don’t enter traffic or return to an unstable vehicle for a photo."),
            ("Is recovery equipment available at any hour?", "Dispatch answers 24/7, including holidays. Availability for your job depends on the location, conditions and equipment required. Call to confirm before making plans."),
        ],
    },
    FUEL: {
        "name": "Emergency Fuel Delivery",
        "short": "Ran out of gas? Tell us where the vehicle is and which fuel it takes, and we’ll check a delivery.",
        "title": "Emergency Fuel Delivery in Mississauga & the GTA",
        "desc": "Ran out of gas in Mississauga or the GTA? Call or text 24/7 with your location and fuel type. We confirm availability, the amount and the total before dispatch.",
        "h1": "Emergency fuel delivery in Mississauga and the GTA",
        "lead": "Out of gas? Get somewhere safe, then call or text your location, vehicle and fuel type. Dispatch confirms availability, the amount of fuel and the total before you approve the delivery.",
        "bullets": ["Exact location and safe access", "Vehicle model and fuel type", "What happened when it stopped"],
        "body": """<h2>What to do when you run out of gas</h2>
<ol>
  <li><strong>Get out of traffic.</strong> Steer to a safe spot while the car still rolls and turn on the hazard lights. If you’re stopped in a live traffic lane or feel unsafe, call 911 first.</li>
  <li><strong>Stop cranking the engine.</strong> Repeated attempts can drain the battery and wear the starter. Then you’d need two kinds of help instead of one.</li>
  <li><strong>Send a map pin.</strong> Add the nearest intersection, the direction you were driving or the parking row. For a garage, give the level and the vehicle entrance.</li>
</ol>
<h2>Which fuel does your vehicle take?</h2>
<p>Check the label inside the fuel door or the fuel section of the owner’s manual. Tell dispatch whether it’s gas or diesel, and mention the grade if the label asks for premium. Wait for dispatch to confirm that we can bring that fuel to your pickup. If you’re not sure what it takes, say so before anything goes into the tank.</p>
<div class="callout"><p><strong>Already put in the wrong fuel?</strong> Don’t start the engine or switch on the ignition. More fuel won’t fix it, because a shop needs to drain the tank. Ask about a <a href="/services/emergency-towing.html">tow to your mechanic</a> instead of a delivery.</p></div>
<h2>Is it out of fuel, or is it something else?</h2>
<ul>
  <li><strong>The gauge is on empty and the engine turns over but won’t catch.</strong> A fuel delivery is a reasonable first step.</li>
  <li><strong>You hear clicking, or the dash lights are dim.</strong> The battery may be the problem. Ask about a <a href="/services/battery-boost.html">battery boost</a>.</li>
  <li><strong>The gauge shows fuel but the engine died.</strong> Extra fuel may not help. Describe any warning lights so dispatch can discuss a tow.</li>
</ul>
<h2>After the fuel goes in</h2>
<p>The engine can take longer than usual to start after the tank runs dry. Some diesel vehicles need the fuel system primed first, so follow the steps in the owner’s manual. Once it’s running, drive straight to a gas station. A roadside delivery is meant to get you there, not to replace a fill-up.</p>
<p>If the engine still won’t start, tell us before the driver leaves. We’ll quote a tow separately, and you decide.</p>
""",
        "faq": [
            ("Could coverage I already have pay for fuel delivery?", "It might. Check any plan you have through an auto club, your insurer or your vehicle’s warranty first, because some include roadside fuel delivery. Otherwise, ask dispatch for a quote and how payment works before you approve anything."),
            ("What does the fuel delivery total include?", "Two things: the delivery and the fuel itself. Ask dispatch for both in one total, with applicable tax, before you approve it."),
            ("How much fuel will the driver bring?", "Dispatch confirms the amount for your vehicle and location when you call. Plan to drive straight to the nearest station afterwards."),
            ("Can you bring fuel to a parking garage?", "Tell us the garage, level and entrance before you book. Dispatch has to confirm that the building allows it and that there’s a safe way to add fuel there."),
        ],
    },
    MOTORCYCLE: {
        "name": "Motorcycle Towing",
        "short": "Bike won’t start, or can’t be ridden? Share the model, whether it rolls and both addresses.",
        "title": "Motorcycle Towing in Mississauga & the GTA",
        "desc": "Motorcycle towing in Mississauga and the GTA. Call or text the make and model, whether the bike rolls and both addresses for an equipment check and a quote.",
        "h1": "Motorcycle towing in Mississauga and the GTA",
        "lead": "Need a motorcycle moved to a repair shop or home? Call or text the make and model, what happened and where it’s going. Dispatch checks whether suitable equipment is available and confirms the total before you approve the pickup.",
        "bullets": ["Make, model and any modifications", "Whether it rolls, steers and stands", "Both addresses and drop-off hours"],
        "body": """<h2>What to tell dispatch about the bike</h2>
<ul>
  <li><strong>Type and size.</strong> A sport bike, a heavy touring bike and a scooter load differently. Say if it’s a trike or has a sidecar.</li>
  <li><strong>Can it roll and steer?</strong> Mention a flat tire, a seized wheel, a disc lock, or a steering lock with no key.</li>
  <li><strong>Is it standing or on its side?</strong> Tell us about broken levers, a bent wheel or a stand that won’t hold. Don’t try to lift a heavy bike alone.</li>
  <li><strong>What sits low?</strong> Fairings, exhausts and lowering kits affect the loading angle.</li>
</ul>
<h2>Get the motorcycle ready for pickup</h2>
<ol>
  <li><strong>Take photos from each side.</strong> They give you a record of its condition before loading.</li>
  <li><strong>Remove loose items.</strong> Take off bags, phone mounts and anything else that could fall during the trip. Switch off the alarm.</li>
  <li><strong>Find the tie-down points.</strong> If the owner’s manual has a transport section, tell dispatch what it says when you book, and have it ready for the driver.</li>
  <li><strong>Have the key ready.</strong> It may be needed to release the steering or find neutral.</li>
</ol>
<div class="callout"><p><strong>Smell gas or see a leak?</strong> Move away from the bike and keep flames and cigarettes clear. Call 911 if there’s immediate danger, and tell dispatch about the leak before we send a truck.</p></div>
<h2>Picking up from a garage, shed or storage unit</h2>
<p>Measure the doorway if it looks tight, and describe any steps, ramp or sharp turn between the bike and the street. For a condo stall, check <a href="/services/underground-towing.html">underground garage access</a> first. The bike may need to be rolled to a loading area before it can go on a truck.</p>
<h2>Booking a trip to the shop in riding season</h2>
<p>If the bike won’t start after winter storage, call the repair shop before you book. Ask when it can take the bike, which entrance to use and where to leave the key. Then send us both addresses and the time you’d like. For longer trips, see <a href="/services/vehicle-transport.html">scheduled vehicle transport</a>.</p>
<h2>After a crash or a drop</h2>
<p>If anyone is hurt, call 911 first. Once everyone is safe, tell us whether police or a reporting centre has given you instructions, and read about <a href="/services/accident-recovery.html">accident recovery</a>. Describe the damage from where you’re standing. Don’t go back into traffic to check the bike.</p>
""",
        "faq": [
            ("Can a tow truck tow a motorcycle?", "It depends on the truck and its equipment. The owner’s manual may say how the bike must be transported, and some manuals warn against towing with a wheel on the ground. Share those instructions with dispatch. We check the model, its condition and the loading space before accepting the job."),
            ("How much does it cost to tow a motorcycle?", "The distance, the bike’s size and condition, and the loading access all affect the quote. Send both addresses with the details above. We confirm the total before you approve the tow."),
            ("Can you pick up a motorcycle from a condo garage?", "Send the building’s vehicle entrance, the parking level and the posted clearance. Dispatch has to confirm access and suitable equipment before accepting a garage pickup."),
        ],
    },
}


def links():
    return '<ul class="chips">' + "".join(
        f'<li><a href="{path}">{escape(guide["name"])}</a></li>'
        for path, guide in GUIDES.items()
    ) + "</ul>"


def cards():
    items = "".join(
        f'<a class="card" href="{path}"><h3>{escape(guide["name"])}</h3>'
        f'<p>{escape(guide["short"])}</p><span class="more">Pickup details →</span></a>'
        for path, guide in GUIDES.items()
    )
    return f"""<section class="section soft" id="specialty-towing">
  <div class="wrap">
    <div class="section-head"><h2>Help for specific situations</h2></div>
    <div class="grid grid-3">{items}</div>
  </div>
</section>"""
