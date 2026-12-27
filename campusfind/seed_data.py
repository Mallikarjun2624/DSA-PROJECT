"""Seeds 60 synthetic campus lost & found records (zero real personal data)."""

from __future__ import annotations

from dsa.engine import CampusFindEngine


SYNTHETIC_ITEMS = [
    # Paired Lost & Found items (strong matches for F4)
    ("LST-1001", "Black Hydro Flask", "Water Bottle", "Matte black 32oz insulated bottle with a small mountain sticker.", "Central Library", "2026-12-18", "lost", "Student-A01"),
    ("FND-1002", "Black Hydro Flask", "Water Bottle", "Insulated black water bottle left near second-floor reading desk.", "Central Library", "2026-12-18", "found", "Librarian-Desk"),
    ("LST-1003", "Casio Scientific Calculator", "Electronics", "Casio fx-991EX ClassWiz calculator with blue slip-on cover.", "Lecture Hall 204", "2026-12-19", "lost", "Student-A04"),
    ("FND-1004", "Casio Scientific Calculator", "Electronics", "Scientific calculator fx-991EX found under row 3 bench.", "Lecture Hall 204", "2026-12-20", "found", "Lab-Support"),
    ("LST-1005", "Student ID Card", "ID Card", "B.Tech CSE semester 5 synthetic demo ID card in blue lanyard.", "Main Canteen", "2026-12-20", "lost", "Demo-Student-12"),
    ("FND-1006", "Student ID Card", "ID Card", "Campus ID card with blue lanyard handed to canteen counter.", "Main Canteen", "2026-12-20", "found", "Staff-Canteen"),
    ("LST-1007", "Data Structures Textbook", "Book", "Paperback textbook with green bookmark and highlighted chapter 4.", "Engineering Block A", "2026-12-17", "lost", "Student-B07"),
    ("FND-1008", "Data Structures Textbook", "Book", "DSA paperback book found near block A stairwell.", "Engineering Block A", "2026-12-18", "found", "Security-Post"),
    ("LST-1009", "Honda Bike Keys", "Keys", "Silver key ring with two keys and a red braided keychain.", "Parking Lot", "2026-12-21", "lost", "Student-C02"),
    ("FND-1010", "Honda Bike Keys", "Keys", "Motorcycle key set with red tag near two-wheeler bay.", "Parking Lot", "2026-12-21", "found", "Security-Gate"),
    ("LST-1011", "Wireless Earbuds Case", "Electronics", "White charging case with tiny scratch on lid.", "Sports Complex", "2026-12-19", "lost", "Student-D05"),
    ("FND-1012", "Wireless Earbuds Case", "Electronics", "White wireless earbud case found near badminton court.", "Sports Complex", "2026-12-20", "found", "Sports-Desk"),
    ("LST-1013", "Brown Leather Wallet", "Wallet", "Bi-fold synthetic leather wallet with transit pass (no cash).", "Bus Bay", "2026-12-16", "lost", "Student-E11"),
    ("FND-1014", "Brown Leather Wallet", "Wallet", "Brown wallet dropped near campus shuttle boarding stop.", "Bus Bay", "2026-12-16", "found", "Transport-Office"),
    ("LST-1015", "Blue Denim Jacket", "Clothing", "Medium denim jacket left after evening seminar.", "Auditorium", "2026-12-15", "lost", "Student-F03"),
    ("FND-1016", "Blue Denim Jacket", "Clothing", "Denim jacket draped over seat B-14.", "Auditorium", "2026-12-16", "found", "Event-Volunteer"),
    ("LST-1017", "Round Metal Eyeglasses", "Eyewear", "Thin gold-frame prescription glasses in grey hard case.", "Innovation Lab", "2026-12-22", "lost", "Student-G08"),
    ("FND-1018", "Round Metal Eyeglasses", "Eyewear", "Glasses inside grey case near 3D printer station.", "Innovation Lab", "2026-12-22", "found", "Lab-Assistant"),
    ("LST-1019", "USB-C Charger", "Electronics", "65W white laptop charger with velcro cable strap.", "Engineering Block B", "2026-12-23", "lost", "Student-H01"),
    ("FND-1020", "USB-C Charger", "Electronics", "White USB-C power adapter left plugged in room B-108.", "Engineering Block B", "2026-12-23", "found", "Faculty-Desk"),

    # Duplicate names across locations/dates (tests Linear Search & Hash multi-value indexing)
    ("LST-1021", "Steel Water Bottle", "Water Bottle", "Silver 750ml bottle with dent near base.", "Main Canteen", "2026-12-12", "lost", "Student-J01"),
    ("FND-1022", "Steel Water Bottle", "Water Bottle", "Plain stainless steel water bottle.", "Lecture Hall 204", "2026-12-14", "found", "Janitorial-Team"),
    ("LST-1023", "Steel Water Bottle", "Water Bottle", "Silver insulated bottle with blue cap.", "Sports Complex", "2026-12-15", "lost", "Student-J02"),
    ("FND-1024", "Steel Water Bottle", "Water Bottle", "Metallic bottle left on gym bench.", "Sports Complex", "2026-12-15", "found", "Sports-Desk"),
    ("LST-1025", "Student ID Card", "ID Card", "Demo ID card without lanyard, ECE branch.", "Admin Block", "2026-12-11", "lost", "Demo-Student-25"),
    ("FND-1026", "Student ID Card", "ID Card", "ID card picked up outside accounts office.", "Admin Block", "2026-12-11", "found", "Reception"),
    ("LST-1027", "Spiral Notebook", "Book", "Red cover A4 spiral notebook for Discrete Math.", "Central Library", "2026-12-10", "lost", "Student-K01"),
    ("FND-1028", "Spiral Notebook", "Book", "Red notebook filled with graph theory notes.", "Central Library", "2026-12-11", "found", "Librarian-Desk"),
    ("LST-1029", "Spiral Notebook", "Book", "Black spiral notebook for Operating Systems.", "Engineering Block A", "2026-12-13", "lost", "Student-K02"),
    ("FND-1030", "Spiral Notebook", "Book", "Unlabeled dark spiral notebook.", "Main Canteen", "2026-12-14", "found", "Staff-Canteen"),

    # Distinct items (including no-match lost cases for F4 testing)
    ("LST-1031", "Yellow Umbrella", "Accessories", "Compact foldable yellow umbrella with wooden handle.", "Bus Bay", "2026-12-08", "lost", "Student-L01"),
    ("LST-1032", "Arduino Uno Kit", "Electronics", "Transparent box containing Uno board and jumper wires.", "Innovation Lab", "2026-12-09", "lost", "Student-L02"),
    ("LST-1033", "Silver Analog Watch", "Accessories", "Quartz wrist watch with navy strap.", "Hostel Corridor", "2026-12-07", "lost", "Student-L03"),
    ("LST-1034", "Green Canvas Backpack", "Bag", "Large canvas backpack with reflective strip.", "Auditorium", "2026-12-06", "lost", "Student-L04"),
    ("LST-1035", "Physics Lab Manual", "Book", "Annotated semester 3 physics laboratory record book.", "Engineering Block B", "2026-12-05", "lost", "Student-L05"),
    ("LST-1036", "Brass Padlock Key", "Keys", "Small single brass key for hostel locker.", "Hostel Corridor", "2026-12-04", "lost", "Student-L06"),
    ("LST-1037", "Maroon Hoodie", "Clothing", "Cotton pullover hoodie size L.", "Sports Complex", "2026-12-03", "lost", "Student-L07"),
    ("LST-1038", "Black Laptop Sleeve", "Bag", "14-inch padded neoprene sleeve with outer zip pocket.", "Central Library", "2026-12-02", "lost", "Student-L08"),
    ("LST-1039", "Polarized Sunglasses", "Eyewear", "Dark tortoise-shell frame sunglasses.", "Parking Lot", "2026-12-01", "lost", "Student-L09"),
    ("LST-1040", "USB Flash Drive 64GB", "Electronics", "Black swivel thumb drive with red LED.", "Engineering Block A", "2026-11-30", "lost", "Student-L10"),

    # Additional found items across categories
    ("FND-1041", "Canvas Tote Bag", "Bag", "Off-white tote bag containing a pencil pouch.", "Main Canteen", "2026-12-22", "found", "Staff-Canteen"),
    ("FND-1042", "Lab Coat Size M", "Clothing", "White cotton lab coat left on hook.", "Innovation Lab", "2026-12-21", "found", "Lab-Assistant"),
    ("FND-1043", "HDMI Adapter Cable", "Electronics", "USB-C to HDMI dongle found at podium.", "Lecture Hall 204", "2026-12-20", "found", "AV-Team"),
    ("FND-1044", "Blue Plastic Bottle", "Water Bottle", "1L sipper bottle left near court entrance.", "Sports Complex", "2026-12-19", "found", "Sports-Desk"),
    ("FND-1045", "Keychain with Compass", "Keys", "Carabiner keychain with two silver keys.", "Bus Bay", "2026-12-18", "found", "Transport-Office"),
    ("FND-1046", "Engineering Drawing Tube", "Accessories", "Black cylindrical poster tube.", "Engineering Block B", "2026-12-17", "found", "Security-Post"),
    ("FND-1047", "Algorithms Reference Book", "Book", "Hardcover algorithms book left on return cart.", "Central Library", "2026-12-16", "found", "Librarian-Desk"),
    ("FND-1048", "Black Card Holder", "Wallet", "Slim synthetic card holder with blank metro card.", "Admin Block", "2026-12-15", "found", "Reception"),
    ("FND-1049", "Reading Glasses", "Eyewear", "Black rectangular frames inside zipper pouch.", "Auditorium", "2026-12-14", "found", "Event-Volunteer"),
    ("FND-1050", "Wireless Mouse", "Electronics", "Grey compact optical mouse without receiver.", "Engineering Block A", "2026-12-13", "found", "Faculty-Desk"),

    # Extra synthetic items to reach 60 active/varied records
    ("LST-1051", "Power Bank 10000mAh", "Electronics", "Slim matte grey battery pack.", "Central Library", "2026-12-24", "lost", "Student-M01"),
    ("FND-1052", "Power Bank 10000mAh", "Electronics", "Grey portable charger found near charging bay.", "Central Library", "2026-12-24", "found", "Librarian-Desk"),
    ("LST-1053", "Red Hair Scrunchie Set", "Accessories", "Small zip pouch with hair ties.", "Hostel Corridor", "2026-12-23", "lost", "Student-M02"),
    ("FND-1054", "Black Cap", "Clothing", "Cotton baseball cap with plain visor.", "Parking Lot", "2026-12-22", "found", "Security-Gate"),
    ("LST-1055", "Library Membership Card", "ID Card", "Synthetic demo library pass card.", "Central Library", "2026-12-21", "lost", "Demo-Student-55"),
    ("FND-1056", "Graphing Ruler Set", "Accessories", "Transparent geometry box left on desk.", "Lecture Hall 204", "2026-12-20", "found", "Janitorial-Team"),
    ("LST-1057", "Thermal Coffee Mug", "Water Bottle", "Navy steel travel mug with flip lid.", "Admin Block", "2026-12-19", "lost", "Student-M07"),
    ("FND-1058", "Thermal Coffee Mug", "Water Bottle", "Navy insulated mug left in seminar lounge.", "Admin Block", "2026-12-19", "found", "Reception"),
    ("LST-1059", "Small Coin Pouch", "Wallet", "Teal fabric zip pouch.", "Main Canteen", "2026-12-18", "lost", "Student-M09"),
    ("FND-1060", "Python Programming Guide", "Book", "Paperback Python starter guide.", "Engineering Block B", "2026-12-17", "found", "Faculty-Desk"),
]


def seed_database_if_empty(engine: CampusFindEngine) -> int:
    """Seed 60 synthetic records and 3 initial pending claims if DB is empty."""
    if engine.db is not None and engine.db.count_items() > 0:
        return 0

    for item_id, name, cat, desc, loc, dt, rtype, alias in SYNTHETIC_ITEMS:
        engine.add_item(
            item_id=item_id,
            name=name,
            category=cat,
            description=desc,
            location=loc,
            date=dt,
            report_type=rtype,
            reporter_alias=alias,
        )

    # Seed 3 pending claim requests in FIFO order to demonstrate the Claim Queue (F5)
    engine.submit_claim(
        "FND-1002",
        "Student-A01",
        "Has a small blue mountain sticker on the bottom side.",
    )
    engine.submit_claim(
        "FND-1004",
        "Student-A04",
        "Serial ending 442 inside battery cover; blue slip case.",
    )
    engine.submit_claim(
        "FND-1010",
        "Student-C02",
        "Two silver keys with a frayed red braided keychain tag.",
    )

    return len(SYNTHETIC_ITEMS)
