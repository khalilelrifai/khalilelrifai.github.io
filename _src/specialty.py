"""Service-specific dispatch information shared by the service and local pages."""
from html import escape


GARAGE = "/services/underground-towing.html"
FLATBED = "/services/flatbed-towing.html"
RECOVERY = "/services/winch-out-recovery.html"


GUIDES = {
    GARAGE: {
        "name": "Underground Garage Towing",
        "short": "Car stuck in a condo or parking garage? Check the entrance, level and clearance before arranging a tow.",
        "title": "Underground Towing in Mississauga & the GTA",
        "desc": "Need a tow from a condo or parking garage in Mississauga or the GTA? Call or text the entrance, parking level and posted clearance for an access check and quote.",
        "h1": "Underground parking garage towing in Mississauga and the GTA",
        "lead": "A street address can take a driver to the lobby instead of your car. Call or text the vehicle entrance, parking level and lowest posted clearance you know. Dispatch checks access and equipment before confirming a pickup.",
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
    <div class="section-head"><h2>When a standard pickup won’t work</h2></div>
    <div class="grid grid-3">{items}</div>
  </div>
</section>"""
