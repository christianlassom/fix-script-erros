import os
import re
from datetime import datetime
from pathlib import Path
from tkinter import Tk, filedialog, simpledialog
import pandas as pd
import pdfplumber


def clean_text(value):
    """Normalize extracted PDF text by collapsing repeated whitespace."""
    return re.sub(r"\s+", " ", str(value or "")).strip()


# ============================================================
# BANK SELECTION
# ============================================================


def prompt_user_for_bank():
    """Prompts the user to manually select a bank from a list."""
    prompt_text = (
        "Please choose the bank for these statements:\n\n"
        "1 - Wells Fargo\n"
        "2 - Bank of America\n"
        "3 - Chase\n\n"
        "Enter the option number (1, 2, or 3):"
    )

    choice = simpledialog.askstring("Select Bank", prompt_text)

    if choice == "1":
        return "WELLS_FARGO"
    elif choice == "2":
        return "BOA"
    elif choice == "3":
        return "CHASE"
    else:
        print("⚠️ Invalid or cancelled selection. Defaulting to UNKNOWN.")
        return "UNKNOWN"


def detect_bank(pdf_path):
    """Detect Wells Fargo, Bank of America, or Chase from statement text."""
    with pdfplumber.open(pdf_path) as pdf:
        first_pages_text = ""
        for page in pdf.pages[:2]:
            first_pages_text += (page.extract_text() or "") + "\n"

    text_upper = first_pages_text.upper()

    if "WELLS FARGO" in text_upper:
        return "WELLS_FARGO"
    if "BANK OF AMERICA" in text_upper or "BANKOFAMERICA" in text_upper:
        return "BOA"
    if "JPMORGAN CHASE" in text_upper or "CHASE" in text_upper:
        return "CHASE"

    return "UNKNOWN"


# ============================================================
# TRANSACTION CLASSIFICATION
# ============================================================


def classify_transaction(description, amount):
    desc = str(description).strip().upper()

    if "SENDER" in desc and not any(k in desc for k in ["PAYMENT", "CARD", "BILL"]):
        return "Deposits"
    if "BOOK TRANSFER CREDIT" in desc:
        return "Deposits"

    Zelle_To = ["ZELLE TO", "ZELLE PAYMENT TO", "ZELLE RECURRING"]
    if amount < 0 and any(Zelle_To1 in desc for Zelle_To1 in Zelle_To):
        return "Zelle Payment"

    Card_Purchase_Returns = ["CARD PURCHASE RETURN"]
    if amount > 0 and any(Card_Purchase_Returns1 in desc for Card_Purchase_Returns1 in Card_Purchase_Returns):
        return "Deposits"

    Purchase_Returns = ["PURCHASE RETURN"]
    if amount > 0 and any(Purchase_Returns1 in desc for Purchase_Returns1 in Purchase_Returns):
        return "Deposits"

    construction = [
        "LOWE'S", "LOWES",
        "HOME DEPOT",
        "CISCO FLOORING",
        "THE FLOORING RESOU",
        "BOONE DISTRIBUTORS",
        "CONWAY ACE HDWE",
        "IMECA", "BERRY LUMBER","CONTRACTOR'S WH" ,"KELLY-MOORE PAINTS","BERCO REDWOOD",
        "SHERWIN WILLIAMS","MEEK BLDG","VULCAN CALMAT","9594 CED"
    ]
    if amount < 0 and any(construct in desc for construct in construction):
        return "Materials"

    utilities = [
        "ORANGECNTYCC",
        "DUKE-ENERGY","DUKEENERGY",
        "CSC SERVICEWORKS",
        "ORANGE COUNTY UTIL",
        "OUC",
        "KISSIMMEE UTILITY",
        "SAC CNTY WST","CITYOFSAC-UTILITIES","SACRAMENTO MUNICIPAL","SACRAMENTO RECYCLING","WILL ELECTRIC SUPPLY"


    ]
    if amount < 0 and any(utili in desc for utili in utilities):
        return "Utilities"

    home_expense = ["WINDRIVERENVIRONME"]
    if amount < 0 and any(home_expense1 in desc for home_expense1 in home_expense):
        return "Home Expenses"

    supplies = [
        "STAPLES",
        "DOLLARTREE",
        "DOLLAR TREE",
        "DOLLARTRE",
        "DOLLAR GENERAL",
        "DOLLAR TR","ACE HDWE"
    ]
    if amount < 0 and any(supplies1 in desc for supplies1 in supplies):
        return "Supplies"

    Mortgage = ["CARRINGTON M"]
    if amount < 0 and any(Mortgage1 in desc for Mortgage1 in Mortgage):
        return "Mortgage"

    Rent = ["RENT","BELL-B1940OP","PROVENCE AT"]
    if amount < 0 and any(Rent1 in desc for Rent1 in Rent):
        return "Rent"

    Ridesharing = [
        "LYFT", "UBER TECHNOLOGIES", "UBER *TRIP","UBER   * PEND", "UBER *ONE", "TAXI",
        "LICENCIA", "LIC."
    ]
    if amount < 0 and any(ridesharing1 in desc for ridesharing1 in Ridesharing):
        return "Ridesharing"

    taxes = ["USATAXPYMT", "IRS USATAXPYMT", "ADP TAX"]
    if amount < 0 and any(taxes1 in desc for taxes1 in taxes):
        return "Taxes"

    Accounting = ["APPLETREE", "TAX ZONE INC", "BUSINESS FINANCIAL ZONE", "PROFESSIONAL TAX & BUSINE"]
    if amount < 0 and any(Accounting1 in desc for Accounting1 in Accounting):
        return "Accounting"

    fl_taxes = ["FLA DEPT REVENUE"]
    if amount < 0 and any(fl_taxes1 in desc for fl_taxes1 in fl_taxes):
        return "Florida Dept Revenue Taxes"

    Tools = ["HARBOR FREIGHT", "CONWAY ACE HARDWARE"]
    if amount < 0 and any(Tools1 in desc for Tools1 in Tools):
        return "Tools"

    Travel = ["AEROPUERTO", "CAR LEASE", "EUROPCAR", "MCO","AMERICAN AIR","DELTA AIR","PRICELN","ALLIANZ TRAVEL INS"]
    if amount < 0 and any(Travel1 in desc for Travel1 in Travel):
        return "Travel"

    Office_expense = [
        "HOMEGOODS",
        "WESTEND CHAIRS",
        "AMAZON",
        "AMZN",
        "IKEA",
        "HOBBYLOBB",
        "AMERICAN SIGNATURE",
        "IPOSTAL", "MULTIBOXES GRANOLLERS", "FREEUP STORAG","EBAY",
        "BEST BUY","AMERICAN FREIGHT"
    ]
    if amount < 0 and any(office in desc for office in Office_expense):
        return "Office Expense"



    Postage = [
        "USPS",
        "UPS"

    ]
    if amount < 0 and any(Postage1 in desc for Postage1 in Postage):
        return "Postage"

    Printing = [
        "OV COPY INC",


    ]
    if amount < 0 and any(Printing1 in desc for Printing1 in Printing):
        return "Printing"



    Subscriptions = ["NETFLIX", "SPOTIFY", "APPLE.COM", "WMT PLUS", "GROUPON", "WHEREBY","APPLE COM"]
    if amount < 0 and any(subscript in desc for subscript in Subscriptions):
        return "Dues and Subscriptions"

    Software = ["SEQUOIA CPE","AVETTA"]
    if amount < 0 and any(Software1 in desc for Software1 in Software):
        return "Software"

    Advertising = ["GOOGLE *ADS", "TIKTOK"]
    if amount < 0 and any(advertising1 in desc for advertising1 in Advertising):
        return "Advertising"

    Owners_withdrawal = ["CASH EWITHDRAWAL", "ATM WITHDRAWAL", "ATM"]
    if amount < 0 and any(Owners_withdrawal1 in desc for Owners_withdrawal1 in Owners_withdrawal):
        return "Owners Withdrawal"

    Property_Taxes = ["PMT*ORANGE COUNTY", "OSCEOLA COUNTY"]
    if amount < 0 and any(Property_Taxes1 in desc for Property_Taxes1 in Property_Taxes):
        return "Property Taxes"

    Transfers = [
        "WESTERN PAYMENT",
        "WU DIGITAL",
        "WUVISAAFT",
        "WT",
        "REMITLY",
        "ONLINE TRANSFER TO", "WISE", "FX OUT", "WIRE OUT",
    ]
    if amount < 0 and any(transfer1 in desc for transfer1 in Transfers):
        return "Transfers"

    Tolls = ["CFX", "SUNPASS"]
    if amount < 0 and any(tolls1 in desc for tolls1 in Tolls):
        return "Tolls"

    Parking = ["CITY PARKING","ABM ORLANDO INT","UNIV PARKING","EPIC PARKING","BRICKELL CITY","MERRICK CONDO ASSOC"]
    if amount < 0 and any(Parking1 in desc for Parking1 in Parking):
        return "Parking"

    Insurance = ["GEICO", "STATE FARM", "PROGRESSIVE", "FRANKCRUM", "WILLIAMS & STAZZ", "IPFS", "KEMPER AUTO", "PROG AMERICAN",
                 "PROG SELECT INS","THREE INSURANCE","AAA INSURANCE", "BIBERK INSURANCE"
                 ]
    if amount < 0 and any(insurance1 in desc for insurance1 in Insurance):
        return "Insurance"

    Workerscomp_Insurance = ["ADP PAY-BY-PAY"]
    if amount < 0 and any(Workerscomp_Insurance1 in desc for Workerscomp_Insurance1 in Workerscomp_Insurance):
        return "Workerscomp Insurance"

    Life_Insurance = ["PROMERICA", "OSCAR", "MANHATTANLIFE"]
    if amount < 0 and any(Life_Insurance1 in desc for Life_Insurance1 in Life_Insurance):
        return "Life and Health Insurance"

    if "NON-WELLS FARGO ATM TRANSACTION FEE" in desc:
        return "Non-Wells Fargo Service Fees"

    restaurants = [
        "LA GRANJA", "CLICKS - CASSE", "CAFE DE COLOMB", "WDW TAMU TAMU",
        "WDW CHAKRANADI", "MEMORIES OF PE", "ROMO LLC", "ROLEN FOOD",
        "RUBY WINTER", "LA ABUNDANCIA", "KINGDOM SUSHI", "OH QUE BUENO",
        "LA PATA GORDA", "PISCO DORAL", "BOXI PARK", "YOGURT BREEZE",
        "SILVIO CARVALH", "LECHONERA LATINA", "FIVE STAR BREAKTIM",
        "WET WILLIES", "RIVER STREET", "TARTINI PIZZERIA", "TACOS MY GUEY",
        "COLOMBIAN GRIL", "CASA TUA CUCIN", "EL PORTAL RESTAURA", "MILLERS",
        "CAFE PINTON", "MATIAS ARGENTINIAN", "LONGHORN", "CHINA HUT",
        "CHILI'S", "IHOP", "CHICK-FIL-A", "OLIVE GARDEN", "HOUSE OF PHO",
        "PANERA", "SUSHI BENTO", "DAVE & BUSTERS", "AAKI RESTAURANT",
        "EL AREPAZO CRIOLLO", "TACOS VALLARTA", "TACOS EL RANCHO",
        "TUCASARESTAURA", "HIBACHI EXPRESS", "TACOS EL CHIGUINO",
        "TU CASA RESTAURA", "TORTILLERIA Y REST", "MARIACHI MEXIC", "CHINA SUN",
        "SMOKEMADE MEAT", "EL PRIMO LA CASA", "CHOMP HOUSE GRILL", "CULVERS",
        "MANNYS", "AZTECA DORO", "BJ'S RESTAURANTS", "THE LIBRARY MADRID", "BACARI",
        "PESCADERIA LA CEN", "PICCOLO PARADISO", "IL FORNAIO", "CELICIOSO",
        "LA MONTERIA", "PORTA VIA", "SOUTH BEVERLY", "VIA ALLORO", "SUGARFISH","SUSHI KATANA",
        "MI LLANO STEAK HOUSE","PRONTO AMORE","OLEARYS TIKI BAR","PORT 27- PIZZA","BWW",
        "SHEILA B'Z","SHIRASONI JAPANESE REST","YUE HUANG RESTAURANT","TEXAS ROADHOUSE","PETE'S RESTAURANT","CHEESECAKE",
        "NENAS MEXICAN CUISINE","TACOS EL JALISCIENCE"

    ]
    if amount < 0 and any(rest in desc for rest in restaurants):
        return "Meals"

    creditcards = [
        "CAPITAL ONE", "AMERICAN EXPRESS", "DISCOVER E-PAYMENT", "CREDIT ONE",
        "BK OF AMER", "VISA", "CONCORA CREDIT PAYMENT",
        "CONCORA CREDIT ORIG", "APPLECARD", "U.S. BANK", "AMERICA CREDIT CARD PAYMENT",
        "AMERICA BUSINESS CARD BILL PAYMENT", "PAYMENT TO CRD","DISCOVER","SYNCB PAYMENT","MERRICK BANK"
    ]
    if amount < 0 and any(creditcard1 in desc for creditcard1 in creditcards):
        return "Credit Cards"

    Internet = ["SPECTRUM", "AT&T", "ATT", "FRONTIER"]
    if amount < 0 and any(internet1 in desc for internet1 in Internet):
        return "Internet"

    Telephone = ["PHONE", "US MOBILE","VERIZON","VZWRLSS"]
    if amount < 0 and any(Telephone1 in desc for Telephone1 in Telephone):
        return "Telephone"

    Legal = ["LEGAL","USCIS","BUSINESS SAVING ZONE"]
    if amount < 0 and any(Legal1 in desc for Legal1 in Legal):
        return "Legal and Professional Fees"

    Salaries = ["ADP WAGE"]
    if amount < 0 and any(Salaries1 in desc for Salaries1 in Salaries):
        return "Salaries"

    PayrollFees = ["ADP PAYROLL FEES"]
    if amount < 0 and any(PayrollFees1 in desc for PayrollFees1 in PayrollFees):
        return "Payroll Fees"

    License = ["CINELYTIC RIGHTS","VEHICLE TAG RENEW","OSECOLA TAX","SUNBIZ","CONTRACTORS INTELLIGE","DMV"]
    if amount < 0 and any(License1 in desc for License1 in License):
        return "Licenses and Permits"

    Continuing_Education = ["ALLIED SCHOOL"]
    if amount < 0 and any(Continuing_Education1 in desc for Continuing_Education1 in Continuing_Education):
        return "Continuing Education"



    meal_store = [
        "COSTCO", "PUBLIX", "BRAVO", "MEAT EMPORIUM", "WAL-MART", "WALMART","INSTACART",
        "SAMSCLUB", "SAMS CLUB", "LA LECHONERA", "PRESIDENT 7635",
        "PRESIDENTE SPRMRKT", "POLLO", "TACO BELL", "CAFE DEL HIDALGO",
        "MARCOS PIZZA", "ARGENTINIAN BAKERY", "MECATOS BAKERY", "BURGER KING",
        "UBER *EATS", "UBER * EATS", "DOORDASH","WM SUPERC", "CHUCK E CHEESE",
        "THE FRESH MARKET", "MI BANDERA SUPERMA", "EL CAFETAL", "TARGET",
        "MALL MART", "STARBUCKS", "TWISTEE TREAT", "HAAGEN DAZS",
        "BOKATTO CREPERIE", "ROLLING BREAD", "EL PERRERO", "WDW MAIN ST. BAKER",
        "DOMINO'S", "WENDYS", "WENDY'S", "MCDONALD", "ARBYS", "KFC", "SUBWAY",
        "PANDA EXPRESS", "CHECKERS", "DUNKIN", "DD/BR", "SCOOTER'S COFFEE",
        "POPEYES", "ALDI", "PAPA JOHNS", "GRUBHUB", "CHARLEYS PHILLY",
        "TORTAS EL REY", "FRESHFIELDS FARM", "DEL TACO", "CANTEEN VENDI",
        "AUNTIE ANNE'S", "TACO EXPRESS", "DOWNTOWN DELI", "BUSY BEE SUPER",
        "MARKET 888", "BJS",
        "HERBOLARIO NAVARR ZAPATA", "SSR CASTELLO-GOYA MADRID", "COMERCIALIZADORA VILLANUEVA",
        "VIANDAS DE JULIAN", "WHOLEFDS", "SPROUTS FARMER", "EXPVILLANUEVA",
        "NAIF VILLANUEVA", "SIMPLY ALCALA","FORTUNA BAKERY","SHAKE SHACK", "CRACKER BARREL",
        "RED ROBIN","NATURISSIMO","LOTUS BLOSSOM CAFE","BONCHON", "MAS FUEGO SACRAMENTO","IN-N-OUT",

    ]
    if amount < 0 and any(store in desc for store in meal_store):
        return "Meals"

    entertainment = [
        "KLARNA", "AVIAGAMESINC", "CRAYOLA EXPERIENCE", "THE ELSER HOTEL",
        "COURTYARD ORLANDO", "LOEWS PORFINO", "LOEWS HOTELS HARD",
        "EPIC GAMES", "LOEWS", "WDW POLAR PUB ", "NAYAX", "PLAYSTATION",
        "GAMESTOP", "DARKSIDE VIDEO", "BELLA COLINA CLUB", "STOREY LAKE CLUB",
        "COVE RESORT",
        "WEEDWORKS", "ENTRADAS EVENTOS MADRID", "CERVECERIA EL DIA MADRID",
        "PICALAGARTOS MADRID", "CINES RENOIR", "DON JUEGO Y DON", "SEMINOLE FEED",
        "SOHO HOUSE", "CIUDAD BOSQUE","WONDERLAND GIFT","STUDIO MOVIE","HARD ROCK BET","FIVE BELOW","CINEPOLIS",
        "GAMETIME","ORLANDO SCIENCE CENTER","BREWS STREET GASTROP"
    ]
    if amount < 0 and any(entertain in desc for entertain in entertainment):
        return "Entertainment"

    disney_parks = [
        "WDW CONNECTION CAF", "WDW COM HALL WINDO", "WDW POPCORN CARTS",
        "WDW GLOW MERCH", "WDW EMPORIUM", "WDW CONE SHOP", "WDW PONGU PONGU",
        "WDW DRINKWALLAH", "WDW HARAMBE","SEAWORLD","WDW","DISNEY","EPCOT"
    ]
    if amount < 0 and any(disney in desc for disney in disney_parks):
        return "Entertainment"

    lodging = [
        "THE ELSER HOTEL", "LOEWS HOTELS HARD", "MARRIOTT", "WESTGATE",
        "HOTEL VILLANUEV", "SIXTY BEVERLY HIL", "THE MAYBOURNE","AIRBNB","EMBASSY SUITES","HILTON GARDEN INN"
    ]
    if amount < 0 and any(hotel in desc for hotel in lodging):
        return "Lodging"

    automotive = [
        "AUTOZONE", "REBEL#", "KING TIRE", "MISTER CAR WASH", "ADVANCE AUTO PA",
        "FIRESTONE", "O TOWN USED TIRES", "BIG DANS CAR WASH", "WATERS CW",
        "VIOC","CAR WASH","MODWASH","PREMIER OIL CHANGE","O'REILLY","AMERICAS-TIRE","WEATHERTECH"
    ]
    if amount < 0 and any(autoexpense in desc for autoexpense in automotive):
        return "Auto Expense"

    Repairs_and_Maintenance = [
        "CENTRAL VALLEY AIRC"
    ]
    if amount < 0 and any(Repairs_and_Maintenance1 in desc for Repairs_and_Maintenance1 in Repairs_and_Maintenance):
        return "Repairs and Maintenance"

    Waste_Fees = [
        "PUBLIC WORKS"
    ]
    if amount < 0 and any(Waste_Fees1 in desc for Waste_Fees1 in Waste_Fees):
        return "Waste Fees"



    Auto_Loans = ["TOYOTA", "NISSAN","WF"]
    if amount < 0 and any(Auto_Loans1 in desc for Auto_Loans1 in Auto_Loans):
        return "Auto Loans"

    Loans = ["AFFIRM", "FNBO"]
    if amount < 0 and any(Loans1 in desc for Loans1 in Loans):
        return "Loans"

    personal_care = [
        "CVS", "WALGREENS", "PIGTAILS & CREWCUT", "BE' U SALON", "PSYCHO BUNNY",
        "TJMAXX", "T.J. MAXX", "T J MAXX", "ABC FINE WINE", "SEPHORA", "MACY'S",
        "WOMENCARE", "HAIRCUT AND SH","GREAT CLIPS","HYPER MARTIAL ARTS"
    ]
    if amount < 0 and any(personalcare in desc for personalcare in personal_care):
        return "Personal Care"

    Medical_care = ["OPTICAL OUTLETS", "DOCTOR", "FARMACIA", "BINOJON", "ANA FUENSANTA", "GARRIDO MADRID",
                    "BLUEBERRY PEDIATRICS", "PEDIATRIC CARE OF FOUR"

                    ]
    if amount < 0 and any(Medical_care1 in desc for Medical_care1 in Medical_care):
        return "Medical Care"

    financial = ["CRYPTO.COM", "ACORNS"]
    if amount < 0 and any(financial1 in desc for financial1 in financial):
        return "Financial"

    family = [
        "KIDDIE ACADEMY", "PETSMART", "ANIMAL WORLD RIDES", "PETCO",
        "ARROW EXTERMIN", "IMPERIAL REPTILES", "PANDORA OF FLORIDA",
        "NEWBORN PHOTOS", "GUITAR CENTER", "UP IN SMOKE", "GARDEN BROS CIRCUS",
        "CHAMPS",
        "HELPING HAND", "CARDINAL NEWMAN", "MONTESSORI SCHOOL","SCHOLASTIC","WESTSIDE K-8-STORE",
        "MLT (SCHOOL)","PHOENIX ZOO"


    ]
    if amount < 0 and any(family1 in desc for family1 in family):
        return "Personal Expense"


    Donations = [
        "REAL LIFE CHURCH"


    ]
    if amount < 0 and any(Donations1 in desc for Donations1 in Donations):
        return "Donations"




    fuel_stations = [
        "7-ELEVEN", "SHELL", "EXXON", "MOBIL", "BP", "CHEVRON", "CIRCLE K",
        "SUNOCO", "WAWA", "RACETRAC", "SPEEDWAY", "VALERO", "MARATHON", "PILOT",
        "FLYING J", "CASEY'S", "QUIKTRIP", "SHEETZ", "MURPHY", "COSTCO GAS",
        "SAM'S CLUB", "CITGO", "JJ PETROLEUM", "LOVE'S", "E. S. GOYA MADRID","SAFEWAY FUEL","ARCO",
        "SAFEWAY"
    ]
    if amount < 0 and any(station in desc for station in fuel_stations):
        return "Fuel"

    clothing_store = [
        "ROSS", "MARSHALLS", "BURLINGTON", "MICHAELS STORES", "DONATO", "ECOALF","NIKEPOS","OLD NAVY"
    ]
    if amount < 0 and any(cloth in desc for cloth in clothing_store):
        return "Uniforms"

    Service_fees = ["MONTHLY SERVICE FEE", "SERVICE FEE", "OVERDRAFT FEE", "WIRE TRANS", "DOMESTIC INCOMING WIRE FEE",
                    "MONTHLY MAINTENANCE FEE"



                    ]
    if amount < 0 and any(service_fees1 in desc for service_fees1 in Service_fees):
        return "Service Fees"

    Merchant_fees = ["TRAN FEE"]
    if amount < 0 and any(Merchant_fees1 in desc for Merchant_fees1 in Merchant_fees):
        return "Merchant Fees"

    check_patterns = [
        r"\bCHECK\s*#?\s*\d{3,6}\b",
        r"\bCHK\s*#?\s*\d{3,6}\b",
        r"^CHECK\s+\d{3,6}",
        r"^CHK\s+\d{3,6}",
        r"^\d{3,6}\s+CHECK",
        r"^\d{3,6}\s+CHK",
    ]
    for pattern in check_patterns:
        if re.search(pattern, desc):
            return "Checks"

    if "MOBILE DEPOSIT" in desc:
        return "Deposits"

    Transfers_Received = ["BANKING TRANSFER FROM"]
    if amount > 0 and any(Transfers_Received1 in desc for Transfers_Received1 in Transfers_Received):
        return "Deposits"

    Zelle_Payment_From = ["ZELLE PAYMENT FROM"]
    if amount > 0 and any(Zelle_Payment_From1 in desc for Zelle_Payment_From1 in Zelle_Payment_From):
        return "Deposits"

    Interest_Payment_Deposit = ["INTEREST PAYMENT DEPOSIT"]
    if amount > 0 and any(Interest_Payment_Deposit1 in desc for Interest_Payment_Deposit1 in Interest_Payment_Deposit):
        return "Deposits"

    Payment_received = ["PAYMENT RECEIVED"]
    if amount > 0 and any(Payment_received1 in desc for Payment_received1 in Payment_received):
        return "Deposits"

    Real_Time_Transfer = ["REAL TIME TRANSFER"]
    if amount < 0 and any(Real_Time_Transfer1 in desc for Real_Time_Transfer1 in Real_Time_Transfer):
        return "Deposits"

    Chips_Credit = ["CHIPS CREDIT"]
    if amount < 0 and any(Chips_Credit1 in desc for Chips_Credit1 in Chips_Credit):
        return "Deposits"

    if "EDEPOSIT" in desc:
        return "Deposits"
    if "PURCHASE RETURN" in desc:
        return "Deposits"
    if "CARD FINAL CREDIT" in desc:
        return "Deposits"

    if amount < 0:
        return "Withdrawals"
    if amount > 0:
        return "Deposits"

    return "Other"


# ============================================================
# VENDOR EXTRACTION & ACCOUNTING FORMATTERS
# ============================================================


def extract_vendor(description, transaction_type):
    desc = str(description).strip()
    desc_upper = desc.upper()

    if transaction_type == "Zelle Payments":
        return re.sub(r"^.*?ZELLE\s+TO\s+", "", desc, flags=re.IGNORECASE).strip()

    if transaction_type == "Zelle Deposits":
        return re.sub(r"^.*?ZELLE\s+FROM\s+", "", desc, flags=re.IGNORECASE).strip()

    if transaction_type == "Checks":
        match = re.search(r"(?:CHECK|CHK)\s*#?\s*(\d{3,6})", desc, flags=re.IGNORECASE)
        return f"Check #{match.group(1)}" if match else desc

    if "MOBILE DEPOSIT" in desc_upper:
        return "Mobile Deposit"
    if "EDEPOSIT" in desc_upper:
        return "eDeposit"
    if transaction_type == "Service Fees":
        return "Bank Fee"
    if "PURCHASE RETURN" in desc_upper:
        return "Purchase Return"
    if "CARD FINAL CREDIT" in desc_upper:
        return "Card Credit"

    if "LOWE'S" in desc_upper:
        return "Lowes"
    if "HOME DEPOT" in desc_upper:
        return "Home Depot"
    if "COSTCO" in desc_upper:
        return "Costco"
    if "ATM WITHDRAWAL" in desc_upper:
        return "Owners Withdrawal"
    if "BUSINESS TO BUSINESS ACH DEBIT" in desc_upper:
        return "Merchant Fees"
    if "NETFLIX" in desc_upper:
        return "Netflix"

    if any(k in desc_upper for k in ["WUVISAAFT", "WU DIGITAL", "WESTERN PAYMENT"]):
        return "Western Union"
    if "KIDDIE ACADEMY" in desc_upper:
        return "Kiddie Academy"

    fuel_station2 = [
        "7-ELEVEN", "SHELL", "EXXON", "MOBIL", "BP", "CHEVRON", "CIRCLE K",
        "SUNOCO", "WAWA", "RACETRAC", "SPEEDWAY", "VALERO", "MARATHON", "PILOT",
        "FLYING J", "CASEY'S", "QUIKTRIP", "SHEETZ", "MURPHY USA", "COSTCO GAS",
        "SAM'S CLUB",
    ]
    for station2 in fuel_station2:
        if station2 in desc_upper:
            return station2

    mealstore2 = ["COSTCO", "PUBLIX", "BRAVO", "MEAT EMPORIUM", "WAL-MART", "SAMSCLUB", "SAMS CLUB"]
    for mealstore in mealstore2:
        if mealstore in desc_upper:
            return mealstore

    return desc


def add_category_columns(df):
    df["Deposits"] = 0.0
    df["Withdrawals"] = 0.0
    df["Type"] = ""
    df["Vendor"] = ""

    for index, row in df.iterrows():
        description = str(row["Description"]).strip()
        amount = float(row["Amount"])

        transaction_type = classify_transaction(description, amount)
        vendor = extract_vendor(description, transaction_type)

        df.at[index, "Type"] = transaction_type
        df.at[index, "Vendor"] = vendor

        if transaction_type in ["Deposits", "Zelle Deposits"]:
            df.at[index, "Deposits"] = abs(amount)
        elif amount < 0:
            df.at[index, "Withdrawals"] = abs(amount)
        else:
            df.at[index, "Deposits"] = abs(amount)

    return df


# ============================================================
# WELLS FARGO & BOA PARSERS
# ============================================================


def extract_wells_fargo(pdf_path):
    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        first_page_text = pdf.pages[0].extract_text() or ""
        year_matches = re.findall(r"\b20\d{2}\b", first_page_text)
        statement_year = int(year_matches[0]) if year_matches else datetime.now().year

        for page_number, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text() or ""
            page_upper = page_text.upper()

            if "ITEMS RETURNED UNPAID" in page_upper and "TRANSACTION HISTORY" not in page_upper:
                continue

            words = page.extract_words(x_tolerance=2, y_tolerance=3, keep_blank_chars=False)
            date_header = None
            for word in words:
                text = word["text"].strip().upper()
                if text in ("DATE", "FECHA") and word["x0"] < 100:
                    date_header = word
                    break

            if date_header is None:
                continue

            header_top = date_header["top"]

            # Dynamically locate column x-positions from the table header row
            dep_x_right = 455.0
            wd_x_right = 515.0
            for word in words:
                if abs(word["top"] - header_top) <= 12:
                    t = word["text"].strip().upper()
                    if "DEPOSITS" in t or "CREDITS" in t or "DEPÓSITOS" in t:
                        dep_x_right = word["x1"] + 5
                    elif "WITHDRAWALS" in t or "DEBITS" in t or "RETIROS" in t:
                        wd_x_right = word["x1"] + 5

            rows_by_top = {}
            for word in words:
                if word["top"] < header_top:
                    continue
                top_key = round(word["top"], 1)
                rows_by_top.setdefault(top_key, []).append(word)

            current_transaction = None
            for top in sorted(rows_by_top):
                row_words = sorted(rows_by_top[top], key=lambda w: w["x0"])
                row_text = " ".join(w["text"] for w in row_words).strip()
                row_upper = row_text.upper()

                if row_upper.startswith(("TOTALS", "TOTALES")) or row_upper.startswith("ITEMS RETURNED UNPAID"):
                    if current_transaction:
                        finalize_wf_transaction(current_transaction, rows, statement_year)
                        current_transaction = None
                    break

                date_word = None
                for word in row_words:
                    word_text = word["text"].strip()
                    if word["x0"] < 100 and re.fullmatch(r"\d{1,2}/\d{1,2}", word_text):
                        date_word = word
                        break

                if date_word is not None:
                    if current_transaction is not None:
                        finalize_wf_transaction(current_transaction, rows, statement_year)
                    current_transaction = {"date": date_word["text"].strip(), "description": "", "amount": None}

                if current_transaction is None:
                    continue

                description_parts = []
                for word in row_words:
                    x = word["x0"]
                    text = word["text"].strip()
                    if date_word and text == date_word["text"].strip() and abs(x - date_word["x0"]) < 1:
                        continue
                    if 140 <= x < 380:
                        description_parts.append(text)

                if description_parts:
                    description_text = " ".join(description_parts).strip()
                    if description_text:
                        if current_transaction["description"]:
                            current_transaction["description"] += " "
                        current_transaction["description"] += description_text

                # Extract amounts using right-aligned column edges (x1) and ignore Ending Daily Balance
                for word in row_words:
                    x0 = word["x0"]
                    x1 = word["x1"]
                    text = word["text"].strip()
                    clean_amount = text.replace("$", "").replace(",", "").strip()
                    if not re.fullmatch(r"\d+(?:\.\d{2})", clean_amount):
                        continue
                    try:
                        value = float(clean_amount)
                    except ValueError:
                        continue

                    if 380 <= x0 and x1 <= dep_x_right:
                        current_transaction["amount"] = value
                    elif dep_x_right < x0 and x1 <= wd_x_right:
                        current_transaction["amount"] = -value

            if current_transaction is not None:
                finalize_wf_transaction(current_transaction, rows, statement_year)
    return rows



def finalize_wf_transaction(transaction, rows, year):
    if transaction["amount"] is None:
        return
    try:
        transaction_date = pd.to_datetime(f"{transaction['date']}/{year}", format="%m/%d/%Y")
        rows.append([transaction_date, transaction["description"].strip(), transaction["amount"]])
    except Exception:
        return


def extract_boa(pdf_path):
    rows = []
    date_pattern = re.compile(r"\d{2}/\d{2}/\d{2}")
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for line in text.split("\n"):
                line = line.strip()
                if not line or re.match(r"(Date\s+Check|Total|Checks|^I$)", line, re.IGNORECASE):
                    continue
                dates = list(date_pattern.finditer(line))
                if not dates:
                    continue

                for i, match in enumerate(dates):
                    date = match.group()
                    start = match.end()
                    end = dates[i + 1].start() if i + 1 < len(dates) else len(line)
                    segment = line[start:end].strip()

                    amount_match = re.search(r"(-?\$?\d[\d,]*\.?\d*)$", segment)
                    if not amount_match:
                        continue
                    try:
                        amount = float(amount_match.group(1).replace("$", "").replace(",", ""))
                        description = segment[: amount_match.start()].strip()
                        rows.append([pd.to_datetime(date, format="%m/%d/%y"), description, amount])
                    except ValueError:
                        continue
    return rows


# ============================================================
# CHASE VISIBLE-ONLY COORDINATE EXTRACTION ENGINE
# ============================================================


def _is_white_or_hidden_char(c):
    """Returns True for Chase's invisible white-text structural tags (*start* / *end*)."""
    color = c.get("non_stroking_color")
    if color is None:
        return False
    if isinstance(color, (int, float)) and color >= 0.99:
        return True
    if isinstance(color, (tuple, list)):
        if len(color) == 1 and isinstance(color[0], (int, float)) and color[0] >= 0.99:
            return True
        if len(color) >= 3 and all(isinstance(v, (int, float)) and v >= 0.99 for v in color[:3]):
            return True
    return False


def _extract_chase_summary_totals(first_page_text):
    """Reads expected Deposits and Withdrawals from Chase's Page 1 CHECKING SUMMARY."""
    expected_deposits = None
    expected_withdrawals = 0.0
    found_any_withdrawal = False

    for line in first_page_text.split("\n"):
        u = line.upper()
        amt_match = re.search(r"(-?\$?[\d,]+\.\d{2})\s*$", line.strip())
        if not amt_match:
            continue
        val = abs(float(amt_match.group(1).replace("$", "").replace(",", "")))

        if "DEPOSITS AND ADDITIONS" in u and "TOTAL" not in u:
            expected_deposits = val
        elif any(
            k in u
            for k in (
                "CHECKS PAID",
                "ATM & DEBIT CARD WITHDRAWALS",
                "ELECTRONIC WITHDRAWALS",
                "OTHER WITHDRAWALS",
                "FEES",
            )
        ) and "TOTAL" not in u:
            expected_withdrawals += val
            found_any_withdrawal = True

    return expected_deposits, (expected_withdrawals if found_any_withdrawal else None)


def parse_statement(pdf_path, bank_type):
    """Extracts Chase transactions after stripping invisible white-text structural markers."""
    rows = []

    deposit_headers = ("DEPOSITS AND ADDITIONS",)
    withdrawal_headers = (
        "ATM & DEBIT CARD WITHDRAWALS",
        "ELECTRONIC WITHDRAWALS",
        "OTHER WITHDRAWALS",
        "CHECKS PAID",
        "FEES",
    )
    stop_section_markers = (
        "TOTAL DEPOSITS AND ADDITIONS",
        "TOTAL ATM & DEBIT CARD WITHDRAWALS",
        "TOTAL ELECTRONIC WITHDRAWALS",
        "TOTAL OTHER WITHDRAWALS",
        "TOTAL CHECKS PAID",
        "TOTAL FEES",
        "ATM & DEBIT CARD SUMMARY",
        "DAILY ENDING BALANCE",
        "DAILY ENDING",
    )

    with pdfplumber.open(pdf_path) as pdf:
        statement_year = datetime.now().year
        expected_dep, expected_wd = None, None

        if pdf.pages:
            first_page_text = pdf.pages[0].extract_text() or ""
            year_match = re.search(
                r"\b20\d{2}\s*through\s*[A-Za-z]+\s*\d{1,2},?\s*(20\d{2})",
                first_page_text,
                flags=re.IGNORECASE,
            )
            if year_match:
                statement_year = int(year_match.group(1))
            expected_dep, expected_wd = _extract_chase_summary_totals(first_page_text)

        current_section = None  # "DEPOSIT", "WITHDRAWAL", or "CHECKS"

        for page in pdf.pages:
            # 1. Strip invisible white-text structural tags (*start* / *end*) and right-margin barcode (x0 > 565)
            visible_page = page.filter(
                lambda obj: obj.get("object_type") != "char"
                or (not _is_white_or_hidden_char(obj) and obj.get("x0", 0) <= 565)
            )

            words = visible_page.extract_words(x_tolerance=2.5, y_tolerance=1.5, keep_blank_chars=False)
            words = [w for w in words if w["x0"] <= 565]

            # 2. Cluster words into horizontal visual lines (4.0pt vertical tolerance)
            words.sort(key=lambda w: (w["top"], w["x0"]))
            visual_lines = []
            for w in words:
                if not visual_lines or abs(w["top"] - visual_lines[-1]["top"]) > 4.0:
                    visual_lines.append({"top": w["top"], "words": [w]})
                else:
                    visual_lines[-1]["words"].append(w)

            current_tx = None

            for vline in visual_lines:
                row_words = sorted(vline["words"], key=lambda w: w["x0"])
                full_row_text = clean_text(" ".join(w["text"] for w in row_words))
                upper_row = full_row_text.upper()

                if not full_row_text:
                    continue

                if re.match(r"^PAGE\s+\d+\s+OF\s+\d+$", upper_row):
                    continue
                if upper_row in ("DATE DESCRIPTION AMOUNT", "DESCRIPTION DATE AMOUNT"):
                    continue
                if "CHECK NO." in upper_row and "DATE PAID" in upper_row:
                    continue

                # Detect section headers
                if any(h in upper_row for h in deposit_headers):
                    if current_tx and current_tx["amount"] is not None:
                        rows.append(current_tx)
                    current_tx = None
                    current_section = "DEPOSIT"
                    continue

                if "CHECKS PAID" in upper_row and "TOTAL" not in upper_row:
                    if current_tx and current_tx["amount"] is not None:
                        rows.append(current_tx)
                    current_tx = None
                    current_section = "CHECKS"
                    continue

                if any(h in upper_row for h in withdrawal_headers):
                    if current_tx and current_tx["amount"] is not None:
                        rows.append(current_tx)
                    current_tx = None
                    current_section = "WITHDRAWAL"
                    continue

                # Stop reading at section totals or summary blocks
                if any(m in upper_row for m in stop_section_markers):
                    if current_tx and current_tx["amount"] is not None:
                        rows.append(current_tx)
                    current_tx = None
                    current_section = None
                    continue

                if current_section is None:
                    continue

                # Handle CHECKS PAID rows (Check No on left, Date Paid around x0 ~ 400-460, Amount on right)
                if current_section == "CHECKS":
                    chk_match = re.match(r"^(\d{3,6})\b", full_row_text)
                    paid_date_match = re.search(r"\b(\d{1,2}/\d{1,2})\b", full_row_text)
                    amt_match = re.search(r"(-?\$?[\d,]+\.\d{2})\s*$", full_row_text)
                    if chk_match and paid_date_match and amt_match:
                        val = abs(float(amt_match.group(1).replace("$", "").replace(",", "")))
                        rows.append(
                            {
                                "date": paid_date_match.group(1),
                                "desc_parts": [f"Check #{chk_match.group(1)}"],
                                "amount": -val,
                                "section": "WITHDRAWAL",
                            }
                        )
                    continue

                # Check for a transaction Date in the left Date column (x0 < 82)
                date_word = None
                for w in row_words:
                    if w["x0"] < 82 and re.fullmatch(r"\d{1,2}/\d{1,2}", w["text"].strip()):
                        date_word = w
                        break

                if date_word is not None:
                    if current_tx and current_tx["amount"] is not None:
                        rows.append(current_tx)

                    current_tx = {
                        "date": date_word["text"].strip(),
                        "desc_parts": [],
                        "amount": None,
                        "section": current_section,
                    }

                if current_tx is None:
                    continue

                # Collect description words (x0 < 450) and amount words (x0 >= 450)
                amt_tokens = []
                for w in row_words:
                    if date_word and w is date_word:
                        continue
                    x0 = w["x0"]
                    txt = w["text"].strip()

                    if x0 < 450:
                        current_tx["desc_parts"].append(txt)
                    else:
                        amt_tokens.append(txt)

                if amt_tokens:
                    joined_amt = "".join(amt_tokens).replace("$", "").replace(",", "")
                    amt_match = re.search(r"(-?\d+\.\d{2})", joined_amt)
                    if amt_match:
                        val = abs(float(amt_match.group(1)))
                        if current_tx["section"] == "WITHDRAWAL" or joined_amt.startswith("-"):
                            current_tx["amount"] = -val
                        else:
                            current_tx["amount"] = val

            # Flush any open transaction at the bottom of the page
            if current_tx and current_tx["amount"] is not None:
                rows.append(current_tx)
                current_tx = None

    formatted_rows = []
    for tx in rows:
        desc = clean_text(" ".join(tx["desc_parts"]))
        desc_upper = desc.upper()
        final_amount = tx["amount"]

        if "CARD PURCHASE RETURN" in desc_upper or "PURCHASE RETURN" in desc_upper:
            final_amount = abs(final_amount)

        try:
            final_date = pd.to_datetime(
                f"{statement_year}-{tx['date'].replace('/', '-')}", format="%Y-%m-%d"
            )
            formatted_rows.append([final_date, desc, final_amount])
        except Exception:
            continue

    # Reconciliation check against Page 1 CHECKING SUMMARY
    extracted_dep = round(sum(a for _, _, a in formatted_rows if a > 0), 2)
    extracted_wd = round(-sum(a for _, _, a in formatted_rows if a < 0), 2)
    if expected_dep is not None and abs(extracted_dep - expected_dep) > 0.01:
        print(f"   ⚠️ Deposit mismatch vs Summary: extracted ${extracted_dep:,.2f} vs summary ${expected_dep:,.2f}")
    if expected_wd is not None and abs(extracted_wd - expected_wd) > 0.01:
        print(f"   ⚠️ Withdrawal mismatch vs Summary: extracted ${extracted_wd:,.2f} vs summary ${expected_wd:,.2f}")

    return formatted_rows


# ============================================================
# ROUTING BY CHOSEN BANK NAME
# ============================================================


def extract_transactions_from_pdf(pdf_path, chosen_bank):
    """Routes file processing to correct engine logic blocks based on user choice."""
    if chosen_bank == "WELLS_FARGO":
        return extract_wells_fargo(pdf_path)
    elif chosen_bank == "BOA":
        return extract_boa(pdf_path)
    elif chosen_bank == "CHASE":
        return parse_statement(pdf_path, chosen_bank)
    else:
        print(f"   ⚠️ Skipping {pdf_path.name} (Unknown/Unsupported Bank Format Specified)")
        return []


# ============================================================
# MAIN EXCEL CONTROLLER PIPELINE
# ============================================================


def main():
    root = Tk()
    root.withdraw()

    print("Folder selection prompt: Select statements input path...")
    pdf_folder = filedialog.askdirectory(title="Select Folder with Bank PDF Statements")
    if not pdf_folder:
        print("❌ No source folder chosen.")
        return

    print("Folder selection prompt: Select destination folder directory path...")
    output_folder = filedialog.askdirectory(title="Select Folder to Save Excel File")
    if not output_folder:
        print("❌ No save destination folder chosen.")
        return

    pdf_folder = Path(pdf_folder)
    output_folder = Path(output_folder)
    pdf_files = sorted(pdf_folder.glob("*.pdf"))

    if not pdf_files:
        print("❌ No PDF format records were found.")
        return

    chosen_bank = prompt_user_for_bank()
    print(f"\n   Selected Parser Engine Profile: {chosen_bank}")

    if chosen_bank == "UNKNOWN":
        print("❌ Execution halted due to an invalid bank selection profile.")
        return

    all_rows = []
    print(f"\n🔄 Running extraction pipeline across {len(pdf_files)} statement profiles...\n")

    for pdf_file in pdf_files:
        print(f"📄 Processing document: {pdf_file.name}")
        try:
            rows = extract_transactions_from_pdf(pdf_file, chosen_bank)
            if rows:
                all_rows.extend(rows)
                credits = sum(amount for _, _, amount in rows if amount > 0)
                debits = -sum(amount for _, _, amount in rows if amount < 0)
                print(f"   ✅ Collected transactions count: {len(rows)}")
                print(f"   💰 Total Balance Additions:  ${credits:,.2f}")
                print(f"   💸 Total Balance Reductions: ${debits:,.2f}")
            else:
                print("   ⚠️ Empty rows table generated.")
        except Exception as e:
            print(f"   ❌ Execution crash on profile context {pdf_file.name}: {e}")

    if not all_rows:
        print("\n❌ Processing matrix finalized empty.")
        return

    df = pd.DataFrame(all_rows, columns=["Date", "Description", "Amount"])
    df.sort_values("Date", inplace=True)
    df.reset_index(drop=True, inplace=True)

    df = add_category_columns(df)
    df = df[["Date", "Description", "Deposits", "Withdrawals", "Type", "Vendor"]]

    df["Date"] = pd.to_datetime(df["Date"])
    for col in ["Deposits", "Withdrawals"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    output_excel = output_folder / "All_Bank_Transactions_Sorted.xlsx"
    df.to_excel(output_excel, index=False, engine="openpyxl")

    total_deposits = df["Deposits"].sum()
    total_withdrawals = df["Withdrawals"].sum()
    net_activity = total_deposits - total_withdrawals

    print("\n" + "=" * 60)
    print("🎉 PIPELINE RUN SUCCESSFUL!")
    print(f"📊 Global Dataset Size:  {len(df)} line entries")
    print(f"💰 Sum Total Credits:    ${total_deposits:,.2f}")
    print(f"💸 Sum Total Withdrawals: ${total_withdrawals:,.2f}")
    print(f"📈 Net Cash flow Delta:   ${net_activity:,.2f}")
    print(f"\n📁 File exported directly to destination location:\n{output_excel}")
    print("=" * 60)


if __name__ == "__main__":
    main()
