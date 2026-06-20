# core/mappings.py
# =============================================================================
# All industry code mappings: NACE 2.0, IAF MD1, A*38, Process Complexity
# =============================================================================

COMPLEXITY_MAPPING = {
    "High": [
        "mining", "quarrying", "oil and gas extraction", "tanning", "pulping",
        "paper recycling processing", "oil refining", "chemicals","chemical", "pharmaceuticals",
        "primary productions", "metals", "ceramics", "cement", "coal-based electricity",
        "civil construction", "demolition", "hazardous waste", "incineration",
        "effluent", "sewerage", "hazardous waste processing"
    ],
    "Medium": [
        "fishing", "farming", "forestry", "textiles", "clothing", "boards",
        "wood treatment", "impregnation of wood", "paper production", "printing",
        "glass", "clay", "lime", "surface treatment", "mechanical engineering",
        "printed circuit boards", "pcb", "transport equipment", "road", "rail",
        "air", "ships", "non-coal-based electricity", "gas production", "gas distribution",
        "water abstraction", "purification", "fossil fuel", "food", "tobacco",
        "transport and distribution", "estate agency", "estate management",
        "industrial cleaning", "hygiene cleaning", "dry cleaning", "non-hazardous recycling",
        "composting", "landfill", "technical testing", "laboratories", "healthcare",
        "hospitals", "veterinary", "leisure services", "personal services"
    ],
    "Low": [
        "hotels", "restaurants", "wooden products", "paper products",
        "rubber", "plastic injection moulding", "forming and assembly"
    ]
}

# --- NACE 2.0 Code Mapping (truncated for brevity — keep your full dict here) ---
NACE_CODE_MAPPING = {
    # Research & Development
    "research": ["72.1", "72.19"],
    "development": ["72.2"],
    "r&d": ["72.1", "72.2"],
    "research and development": ["72.1", "72.2"],

    # Manufacturing - General (last-resort; do NOT let this shadow specific codes)
    # Handled as fallback in code, NOT as a top-level keyword

    # Chemical Industry
    "chemicals": ["20", "20.1", "20.13", "20.14", "20.15", "20.16", "20.17", "20.2"],
    "chemical manufacturing": ["20"],
    "chemical products": ["20.1", "20.13", "20.14", "20.15"],
    "specialty chemicals": ["20.13", "20.14", "20.15", "20.16"],
    "intermediate chemicals": ["20.14"],
    "chemical": ["20"],

    # Pharmaceutical Industry
    "pharmaceuticals": ["21", "21.1", "21.2"],
    "pharma": ["21", "21.1", "21.2"],
    "pharmaceutical manufacturing": ["21.1"],
    "pharmaceutical products": ["21"],
    "medicinal chemicals": ["20.12"],
    "active pharmaceutical ingredient": ["21.1"],
    "api": ["21.1"],
    "bulk drugs": ["21.1"],
    "biopharmaceuticals": ["21.2"],
    "drug": ["21"],
    "drugs": ["21"],
    "medicine": ["21"],
    "medicinal": ["21"],

    # Agrochemicals
    "agrochemicals": ["20.3", "20.30"],
    "agro chemicals": ["20.3", "20.30"],
    "pesticides": ["20.3", "20.30"],
    "herbicides": ["20.3", "20.30"],
    "fungicides": ["20.3", "20.30"],
    "fertilizers": ["20.15"],
    "agricultural chemicals": ["20.3", "20.30"],

    # Dyes & Pigments
    "dyes": ["20.3", "20.30", "20.13"],
    "pigments": ["20.3", "20.30", "20.13"],
    "dyes and pigments": ["20.3", "20.30", "20.13"],
    "colorants": ["20.3", "20.30", "20.13"],

    # Rubber & Plastics
    "rubber": ["22.1", "22.11", "22.19"],
    "plastic": ["22.2"],
    "plastics": ["22.2"],
    "polymer": ["22.2"],
    "polymers": ["22.2"],
    "elastomer": ["22.1"],
    "tyre": ["22.11"],
    "tire": ["22.11"],
    "polypropylene": ["22.2"],
    "polyethylene": ["22.2"],
    "pvc": ["22.2"],
    "moulding": ["22.2"],
    "extrusion": ["22.2"],

    # Non-metallic minerals
    "ceramic": ["23.4"],
    "ceramics": ["23.4"],
    "glass": ["23.1"],
    "mineral products": ["23"],
    "stone": ["23.7"],
    "abrasives": ["23.9"],

    # Concrete / Cement
    "concrete": ["23.6"],
    "cement": ["23.5"],
    "lime": ["23.5"],
    "plaster": ["23.6"],

    # Basic metals
    "metal": ["24", "25"],
    "metals": ["24"],
    "steel": ["24.1"],
    "iron": ["24.1"],
    "aluminium": ["24.4"],
    "aluminum": ["24.4"],
    "copper": ["24.4"],
    "fabricated metal": ["25"],
    "metal fabrication": ["25"],
    "casting": ["24.5"],
    "forging": ["25.5"],

    # Machinery
    "machinery": ["28"],
    "machine": ["28"],
    "machines": ["28"],
    "equipment": ["28"],
    "mechanical equipment": ["28"],
    "industrial equipment": ["28"],
    "pumps": ["28.13"],
    "valves": ["28.14"],
    "compressors": ["28.13"],
    "turbines": ["28.11"],
    "boilers": ["25.3"],
    "heat exchangers": ["28.29"],

    # Electrical & optical
    "electrical": ["27"],
    "electronics": ["26"],
    "electronic": ["26"],
    "optical": ["26.7"],
    "semiconductor": ["26.1"],
    "wiring": ["27.3"],
    "cables": ["27.3"],
    "switchgear": ["27.1"],
    "transformers": ["27.1"],
    "solar panels": ["27.1"],
    "led": ["27.4"],
    "instrumentation": ["26.5"],

    # Shipbuilding
    "shipbuilding": ["30.1"],
    "ship": ["30.1"],
    "vessel": ["30.1"],
    "marine": ["30.1"],

    # Aerospace
    "aerospace": ["30.3"],
    "aviation": ["30.3"],
    "aircraft": ["30.3"],
    "defense": ["30.4"],
    "defence": ["30.4"],

    # Automotive / Transport equipment
    "automotive": ["29"],
    "automobile": ["29"],
    "vehicle": ["29"],
    "auto components": ["29.3"],
    "two-wheeler": ["30.9"],
    "tractor": ["28.3"],
    "bus": ["29.1"],
    "truck": ["29.1"],
    "railway": ["30.2"],

    # Recycling
    "recycling": ["38.3"],
    "waste recycling": ["38.3"],
    "scrap": ["38.3"],

    # Electricity / Power
    "electricity": ["35.1"],
    "power generation": ["35.1"],
    "power supply": ["35.1"],

    # Gas supply
    "gas supply": ["35.2"],
    "natural gas": ["35.2"],
    "lpg": ["35.2"],

    # Water
    "water supply": ["36"],
    "water treatment": ["37"],

    # Construction
    "construction": ["41", "42", "43"],
    "building": ["41"],
    "civil engineering": ["42"],
    "infrastructure": ["42"],
    # "installation" owned here only — removed from services to avoid duplicate key
    "installation": ["43.3"],
    "maintenance": ["33"],

    # Wholesale & retail — "distribution" and "dispatch" owned here
    "wholesale": ["46"],
    "retail": ["47"],
    "sales": ["46", "47"],
    "distribution": ["46.4", "46.5"],
    "dispatch": ["46.4"],
    "trading": ["46"],

    # Transport & logistics
    "transport": ["49", "50", "51"],
    "transportation": ["49"],
    # "logistics" owned here only
    "logistics": ["52.1"],
    "warehousing": ["52.1"],
    "storage": ["52.1"],
    "courier": ["53"],
    "freight": ["49.4"],

    # Hotels & restaurants
    "hotel": ["55"],
    "hospitality": ["55", "56"],
    "restaurant": ["56"],
    "catering": ["56.2"],
    "food service": ["56"],

    # Financial
    "financial": ["64", "65", "66"],
    "finance": ["64"],
    "banking": ["64.1"],
    "insurance": ["65"],
    "real estate": ["68"],
    "renting": ["77"],
    "leasing": ["77"],

    # IT
    "information technology": ["62", "63"],
    "it": ["62"],
    "software": ["62.01"],
    "software development": ["62.01"],
    "it services": ["62.02"],
    "data center": ["63.1"],
    "cybersecurity": ["62.09"],

    # Engineering services / R&D
    "engineering": ["71"],
    "engineering services": ["71.1"],
    "design": ["71.1"],
    "technical services": ["71.2"],
    "testing": ["71.2", "71.20"],
    "inspection": ["71.2"],
    "quality assurance": ["71.2"],
    "calibration": ["71.2"],
    "ndt": ["71.2"],
    "non-destructive testing": ["71.2"],
    "metrology": ["71.2"],

    # Publishing
    "publishing": ["58"],
    "printing": ["18.1", "18.2"],
    "print": ["18.1"],

    # Education
    "education": ["85"],
    "training": ["85.5"],
    "school": ["85.2"],
    "university": ["85.4"],

    # Healthcare
    "health": ["86", "87", "88"],
    "healthcare": ["86"],
    "hospital": ["86.1"],
    "medical": ["86"],
    "clinical laboratory": ["86.9"],
    "testing laboratory": ["71.2"],
    "pharma laboratory": ["21.1"],

    # Other services
    "services": ["82"],
    "consulting": ["70.2"],
    "consultancy": ["70.2"],
    "repair": ["33", "95"],
    "facility management": ["81"],
    "cleaning": ["81.2"],
    "security": ["80"],
    "packaging": ["82.92"],
    "labeling": ["82.92"],

    # Mining
    "mining": ["05", "06", "07", "08"],
    "quarrying": ["08"],
    "coal": ["05.1"],
    "drilling": ["06.1"],
    "mineral extraction": ["07", "08"],
    "ore": ["07"],

    # Food
    "food": ["10"],
    "food processing": ["10"],
    "food manufacturing": ["10"],
    "beverage": ["11"],
    "beverages": ["11"],
    "tobacco": ["12"],
    "dairy": ["10.5"],
    "bakery": ["10.7"],

    # Textiles
    "textile": ["13"],
    "textiles": ["13"],
    "fabric": ["13"],
    "yarn": ["13.1"],
    "garment": ["14"],
    "apparel": ["14"],
    "clothing": ["14"],
    "weaving": ["13.2"],
    "knitting": ["13.9"],
    "spinning": ["13.1"],
    "dyeing": ["13.3"],
    "embroidery": ["13.9"],

    # Leather
    "leather": ["15"],
    "tannery": ["15.1"],
    "footwear": ["15.2"],
    "shoe": ["15.2"],

    # Wood
    "wood": ["16"],
    "timber": ["16.1"],
    "furniture": ["31"],
    "lumber": ["16.1"],
    "sawmill": ["16.1"],

    # Paper
    "pulp": ["17.1"],
    "paper": ["17"],
    "paperboard": ["17.2"],
    "cardboard": ["17.2"],

    # Petroleum
    "petroleum": ["19"],
    "refinery": ["19.2"],
    "refined petroleum": ["19.2"],
    "oil refining": ["19.2"],
    "fuel": ["19.2"],
    "coke": ["19.1"],

    # Nuclear
    "nuclear": ["24.46"],
    "nuclear fuel": ["24.46"],
    "radioactive": ["24.46"],
}



# --- IAF MD1 Code Mapping ---
IAF_CODE_MAPPING = {
    # IAF 1 - Agriculture, fishing
    "agriculture": {"code": 1, "description": "Agriculture, fishing"},
    "farming": {"code": 1, "description": "Agriculture, fishing"},
    "fishing": {"code": 1, "description": "Agriculture, fishing"},
    "aquaculture": {"code": 1, "description": "Agriculture, fishing"},
    "crop": {"code": 1, "description": "Agriculture, fishing"},
    "livestock": {"code": 1, "description": "Agriculture, fishing"},
    "horticulture": {"code": 1, "description": "Agriculture, fishing"},
    "agro processing": {"code": 1, "description": "Agriculture, fishing"},

    # IAF 2 - Mining and quarrying
    "mining": {"code": 2, "description": "Mining and quarrying"},
    "quarrying": {"code": 2, "description": "Mining and quarrying"},
    "extraction": {"code": 2, "description": "Mining and quarrying"},
    "ore": {"code": 2, "description": "Mining and quarrying"},
    "coal": {"code": 2, "description": "Mining and quarrying"},
    "drilling": {"code": 2, "description": "Mining and quarrying"},
    "mineral extraction": {"code": 2, "description": "Mining and quarrying"},
    "sand and gravel": {"code": 2, "description": "Mining and quarrying"},
    "open cast": {"code": 2, "description": "Mining and quarrying"},
    "underground mining": {"code": 2, "description": "Mining and quarrying"},

    # IAF 3 - Food products, beverages and tobacco
    "food": {"code": 3, "description": "Food products, beverages and tobacco"},
    "beverage": {"code": 3, "description": "Food products, beverages and tobacco"},
    "beverages": {"code": 3, "description": "Food products, beverages and tobacco"},
    "tobacco": {"code": 3, "description": "Food products, beverages and tobacco"},
    "food processing": {"code": 3, "description": "Food products, beverages and tobacco"},
    "food manufacturing": {"code": 3, "description": "Food products, beverages and tobacco"},
    "dairy": {"code": 3, "description": "Food products, beverages and tobacco"},
    "bakery": {"code": 3, "description": "Food products, beverages and tobacco"},
    "confectionery": {"code": 3, "description": "Food products, beverages and tobacco"},
    "edible oil": {"code": 3, "description": "Food products, beverages and tobacco"},
    "spices": {"code": 3, "description": "Food products, beverages and tobacco"},
    "meat processing": {"code": 3, "description": "Food products, beverages and tobacco"},
    "cereal": {"code": 3, "description": "Food products, beverages and tobacco"},

    # IAF 4 - Textiles and textile products
    "textile": {"code": 4, "description": "Textiles and textile products"},
    "textiles": {"code": 4, "description": "Textiles and textile products"},
    "fabric": {"code": 4, "description": "Textiles and textile products"},
    "yarn": {"code": 4, "description": "Textiles and textile products"},
    "garment": {"code": 4, "description": "Textiles and textile products"},
    "apparel": {"code": 4, "description": "Textiles and textile products"},
    "clothing": {"code": 4, "description": "Textiles and textile products"},
    "weaving": {"code": 4, "description": "Textiles and textile products"},
    "knitting": {"code": 4, "description": "Textiles and textile products"},
    "spinning": {"code": 4, "description": "Textiles and textile products"},
    "embroidery": {"code": 4, "description": "Textiles and textile products"},
    "technical textiles": {"code": 4, "description": "Textiles and textile products"},
    "nonwoven": {"code": 4, "description": "Textiles and textile products"},
    # Note: "dyeing" in textile context maps here; in chemical context maps to IAF 12
    "textile dyeing": {"code": 4, "description": "Textiles and textile products"},
    "textile finishing": {"code": 4, "description": "Textiles and textile products"},

    # IAF 5 - Leather and leather products
    "leather": {"code": 5, "description": "Leather and leather products"},
    "tannery": {"code": 5, "description": "Leather and leather products"},
    "tanning": {"code": 5, "description": "Leather and leather products"},
    "footwear": {"code": 5, "description": "Leather and leather products"},
    "shoe": {"code": 5, "description": "Leather and leather products"},
    "hide": {"code": 5, "description": "Leather and leather products"},
    "leather goods": {"code": 5, "description": "Leather and leather products"},

    # IAF 6 - Wood and wood products
    "wood": {"code": 6, "description": "Wood and wood products"},
    "timber": {"code": 6, "description": "Wood and wood products"},
    "furniture": {"code": 6, "description": "Wood and wood products"},
    "lumber": {"code": 6, "description": "Wood and wood products"},
    "sawmill": {"code": 6, "description": "Wood and wood products"},
    "plywood": {"code": 6, "description": "Wood and wood products"},
    "particleboard": {"code": 6, "description": "Wood and wood products"},
    "wooden": {"code": 6, "description": "Wood and wood products"},
    "joinery": {"code": 6, "description": "Wood and wood products"},

    # IAF 7 - Pulp, paper and paper products
    "pulp": {"code": 7, "description": "Pulp, paper and paper products"},
    "paper": {"code": 7, "description": "Pulp, paper and paper products"},
    "paperboard": {"code": 7, "description": "Pulp, paper and paper products"},
    "cardboard": {"code": 7, "description": "Pulp, paper and paper products"},
    "stationery": {"code": 7, "description": "Pulp, paper and paper products"},
    "tissue paper": {"code": 7, "description": "Pulp, paper and paper products"},
    "corrugated": {"code": 7, "description": "Pulp, paper and paper products"},

    # IAF 8 - Publishing companies
    "publishing": {"code": 8, "description": "Publishing companies"},
    "book publishing": {"code": 8, "description": "Publishing companies"},
    "newspaper": {"code": 8, "description": "Publishing companies"},
    "magazine publishing": {"code": 8, "description": "Publishing companies"},
    # NOTE: "media" (broadcast/streaming) intentionally NOT here — see IAF 35

    # IAF 9 - Printing companies
    "printing": {"code": 9, "description": "Printing companies"},
    "print": {"code": 9, "description": "Printing companies"},
    "flexography": {"code": 9, "description": "Printing companies"},
    "offset printing": {"code": 9, "description": "Printing companies"},
    "screen printing": {"code": 9, "description": "Printing companies"},
    "digital printing": {"code": 9, "description": "Printing companies"},
    "gravure printing": {"code": 9, "description": "Printing companies"},
    "print packaging": {"code": 9, "description": "Printing companies"},

    # IAF 10 - Manufacture of coke and refined petroleum products
    "petroleum": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "coke": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "refinery": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "refined petroleum": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "oil refining": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "fuel": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "lubricants": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},
    "petrochemicals": {"code": 10, "description": "Manufacture of coke and refined petroleum products"},

    # IAF 11 - Nuclear fuel
    "nuclear": {"code": 11, "description": "Nuclear fuel"},
    "nuclear fuel": {"code": 11, "description": "Nuclear fuel"},
    "radioactive": {"code": 11, "description": "Nuclear fuel"},
    "atomic energy": {"code": 11, "description": "Nuclear fuel"},
    "uranium": {"code": 11, "description": "Nuclear fuel"},

    # IAF 12 - Chemicals, chemical products and fibres
    "chemicals": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "chemical": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "chemical products": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "chemical manufacturing": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "specialty chemicals": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "intermediate chemicals": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "agrochemicals": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "agro chemicals": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "pesticides": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "herbicides": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "fungicides": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "fertilizers": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "dyes": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "pigments": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "dyes and pigments": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "colorants": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "dyeing": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "fibres": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "adhesives": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "solvents": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "coatings": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "paints": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "resins": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "surfactants": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "detergents": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "industrial gases": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "explosives": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "ink": {"code": 12, "description": "Chemicals, chemical products and fibres"},
    "varnish": {"code": 12, "description": "Chemicals, chemical products and fibres"},

    # IAF 13 - Pharmaceuticals
    "pharmaceuticals": {"code": 13, "description": "Pharmaceuticals"},
    "pharma": {"code": 13, "description": "Pharmaceuticals"},
    "pharmaceutical": {"code": 13, "description": "Pharmaceuticals"},
    "pharmaceutical manufacturing": {"code": 13, "description": "Pharmaceuticals"},
    "pharmaceutical products": {"code": 13, "description": "Pharmaceuticals"},
    "medicinal": {"code": 13, "description": "Pharmaceuticals"},
    "drug": {"code": 13, "description": "Pharmaceuticals"},
    "drugs": {"code": 13, "description": "Pharmaceuticals"},
    "medicine": {"code": 13, "description": "Pharmaceuticals"},
    "biopharmaceuticals": {"code": 13, "description": "Pharmaceuticals"},
    "active pharmaceutical ingredient": {"code": 13, "description": "Pharmaceuticals"},
    "api": {"code": 13, "description": "Pharmaceuticals"},
    "bulk drugs": {"code": 13, "description": "Pharmaceuticals"},
    "formulation": {"code": 13, "description": "Pharmaceuticals"},
    "dosage forms": {"code": 13, "description": "Pharmaceuticals"},
    "nutraceuticals": {"code": 13, "description": "Pharmaceuticals"},
    "pharma laboratory": {"code": 13, "description": "Pharmaceuticals"},

    # IAF 14 - Rubber and plastic products
    "rubber": {"code": 14, "description": "Rubber and plastic products"},
    "plastic": {"code": 14, "description": "Rubber and plastic products"},
    "plastics": {"code": 14, "description": "Rubber and plastic products"},
    "polymer": {"code": 14, "description": "Rubber and plastic products"},
    "polymers": {"code": 14, "description": "Rubber and plastic products"},
    "elastomer": {"code": 14, "description": "Rubber and plastic products"},
    "tyre": {"code": 14, "description": "Rubber and plastic products"},
    "tire": {"code": 14, "description": "Rubber and plastic products"},
    "polypropylene": {"code": 14, "description": "Rubber and plastic products"},
    "polyethylene": {"code": 14, "description": "Rubber and plastic products"},
    "pvc": {"code": 14, "description": "Rubber and plastic products"},
    "moulding": {"code": 14, "description": "Rubber and plastic products"},
    "extrusion": {"code": 14, "description": "Rubber and plastic products"},
    "rubber products": {"code": 14, "description": "Rubber and plastic products"},
    "plastic products": {"code": 14, "description": "Rubber and plastic products"},
    "foam": {"code": 14, "description": "Rubber and plastic products"},
    "gaskets": {"code": 14, "description": "Rubber and plastic products"},
    "seals": {"code": 14, "description": "Rubber and plastic products"},

    # IAF 15 - Non-metallic mineral products
    "ceramic": {"code": 15, "description": "Non-metallic mineral products"},
    "ceramics": {"code": 15, "description": "Non-metallic mineral products"},
    "glass": {"code": 15, "description": "Non-metallic mineral products"},
    "mineral products": {"code": 15, "description": "Non-metallic mineral products"},
    "stone": {"code": 15, "description": "Non-metallic mineral products"},
    "abrasives": {"code": 15, "description": "Non-metallic mineral products"},
    "tiles": {"code": 15, "description": "Non-metallic mineral products"},
    "refractory": {"code": 15, "description": "Non-metallic mineral products"},
    "fiberglass": {"code": 15, "description": "Non-metallic mineral products"},
    "sanitaryware": {"code": 15, "description": "Non-metallic mineral products"},

    # IAF 16 - Concrete, cement, lime, plaster etc
    "concrete": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},
    "cement": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},
    "lime": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},
    "plaster": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},
    "ready mix": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},
    "ready mixed concrete": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},
    "fly ash": {"code": 16, "description": "Concrete, cement, lime, plaster etc"},

    # IAF 17 - Basic metals and fabricated metal products
    "metal": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "metals": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "steel": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "iron": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "aluminium": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "aluminum": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "copper": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "fabricated metal": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "metal fabrication": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "casting": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "forging": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "sheet metal": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "wire drawing": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "galvanizing": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "electroplating": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "structural steel": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "pipes and tubes": {"code": 17, "description": "Basic metals and fabricated metal products"},
    "fasteners": {"code": 17, "description": "Basic metals and fabricated metal products"},

    # IAF 18 - Machinery and equipment
    "machinery": {"code": 18, "description": "Machinery and equipment"},
    "machine": {"code": 18, "description": "Machinery and equipment"},
    "machines": {"code": 18, "description": "Machinery and equipment"},
    "equipment": {"code": 18, "description": "Machinery and equipment"},
    "mechanical equipment": {"code": 18, "description": "Machinery and equipment"},
    "industrial equipment": {"code": 18, "description": "Machinery and equipment"},
    "pumps": {"code": 18, "description": "Machinery and equipment"},
    "valves": {"code": 18, "description": "Machinery and equipment"},
    "compressors": {"code": 18, "description": "Machinery and equipment"},
    "turbines": {"code": 18, "description": "Machinery and equipment"},
    "boilers": {"code": 18, "description": "Machinery and equipment"},
    "heat exchangers": {"code": 18, "description": "Machinery and equipment"},
    "material handling": {"code": 18, "description": "Machinery and equipment"},
    "conveyor": {"code": 18, "description": "Machinery and equipment"},
    "cranes": {"code": 18, "description": "Machinery and equipment"},
    "reactors": {"code": 18, "description": "Machinery and equipment"},
    "pressure vessels": {"code": 18, "description": "Machinery and equipment"},
    "agricultural machinery": {"code": 18, "description": "Machinery and equipment"},
    "textile machinery": {"code": 18, "description": "Machinery and equipment"},
    "machine tools": {"code": 18, "description": "Machinery and equipment"},

    # IAF 19 - Electrical and optical equipment
    "electrical": {"code": 19, "description": "Electrical and optical equipment"},
    "electronics": {"code": 19, "description": "Electrical and optical equipment"},
    "electronic": {"code": 19, "description": "Electrical and optical equipment"},
    "optical": {"code": 19, "description": "Electrical and optical equipment"},
    "semiconductor": {"code": 19, "description": "Electrical and optical equipment"},
    "wiring": {"code": 19, "description": "Electrical and optical equipment"},
    "cables": {"code": 19, "description": "Electrical and optical equipment"},
    "switchgear": {"code": 19, "description": "Electrical and optical equipment"},
    "transformers": {"code": 19, "description": "Electrical and optical equipment"},
    "solar panels": {"code": 19, "description": "Electrical and optical equipment"},
    "led": {"code": 19, "description": "Electrical and optical equipment"},
    "instrumentation": {"code": 19, "description": "Electrical and optical equipment"},
    "pcb": {"code": 19, "description": "Electrical and optical equipment"},
    "printed circuit board": {"code": 19, "description": "Electrical and optical equipment"},
    "motors": {"code": 19, "description": "Electrical and optical equipment"},
    "generators": {"code": 19, "description": "Electrical and optical equipment"},
    "lighting": {"code": 19, "description": "Electrical and optical equipment"},
    "control panels": {"code": 19, "description": "Electrical and optical equipment"},
    "batteries": {"code": 19, "description": "Electrical and optical equipment"},
    "medical devices": {"code": 19, "description": "Electrical and optical equipment"},

    # IAF 20 - Shipbuilding
    "shipbuilding": {"code": 20, "description": "Shipbuilding"},
    "ship": {"code": 20, "description": "Shipbuilding"},
    "vessel": {"code": 20, "description": "Shipbuilding"},
    "marine": {"code": 20, "description": "Shipbuilding"},
    "boat": {"code": 20, "description": "Shipbuilding"},
    "offshore": {"code": 20, "description": "Shipbuilding"},
    "naval": {"code": 20, "description": "Shipbuilding"},

    # IAF 21 - Aerospace
    "aerospace": {"code": 21, "description": "Aerospace"},
    "aviation": {"code": 21, "description": "Aerospace"},
    "aircraft": {"code": 21, "description": "Aerospace"},
    "defense": {"code": 21, "description": "Aerospace"},
    "defence": {"code": 21, "description": "Aerospace"},
    "space": {"code": 21, "description": "Aerospace"},
    "satellite": {"code": 21, "description": "Aerospace"},
    "rockets": {"code": 21, "description": "Aerospace"},
    "helicopter": {"code": 21, "description": "Aerospace"},
    "avionics": {"code": 21, "description": "Aerospace"},
    "MRO": {"code": 21, "description": "Aerospace"},

    # IAF 22 - Other transport equipment
    "automotive": {"code": 22, "description": "Other transport equipment"},
    "automobile": {"code": 22, "description": "Other transport equipment"},
    "vehicle": {"code": 22, "description": "Other transport equipment"},
    "railway": {"code": 22, "description": "Other transport equipment"},
    "two-wheeler": {"code": 22, "description": "Other transport equipment"},
    "tractor": {"code": 22, "description": "Other transport equipment"},
    "bus": {"code": 22, "description": "Other transport equipment"},
    "truck": {"code": 22, "description": "Other transport equipment"},
    "auto components": {"code": 22, "description": "Other transport equipment"},
    "motor vehicle": {"code": 22, "description": "Other transport equipment"},
    "car": {"code": 22, "description": "Other transport equipment"},
    "bicycle": {"code": 22, "description": "Other transport equipment"},
    "locomotive": {"code": 22, "description": "Other transport equipment"},
    "rolling stock": {"code": 22, "description": "Other transport equipment"},

    # IAF 23 - Manufacturing NEC
    # IMPORTANT: "manufacturing" is NOT a keyword here.
    # It is used as a last-resort fallback in the extraction logic only.
    "general manufacturing": {"code": 23, "description": "Manufacturing not elsewhere classified"},
    "miscellaneous manufacturing": {"code": 23, "description": "Manufacturing not elsewhere classified"},
    "toys": {"code": 23, "description": "Manufacturing not elsewhere classified"},
    "sports goods": {"code": 23, "description": "Manufacturing not elsewhere classified"},
    "jewellery": {"code": 23, "description": "Manufacturing not elsewhere classified"},
    "musical instruments": {"code": 23, "description": "Manufacturing not elsewhere classified"},

    # IAF 24 - Recycling
    "recycling": {"code": 24, "description": "Recycling"},
    "waste recycling": {"code": 24, "description": "Recycling"},
    "scrap": {"code": 24, "description": "Recycling"},
    "waste management": {"code": 24, "description": "Recycling"},
    "e-waste": {"code": 24, "description": "Recycling"},
    "material recovery": {"code": 24, "description": "Recycling"},

    # IAF 25 - Electricity supply
    "electricity": {"code": 25, "description": "Electricity supply"},
    "power generation": {"code": 25, "description": "Electricity supply"},
    "power supply": {"code": 25, "description": "Electricity supply"},
    "electric utility": {"code": 25, "description": "Electricity supply"},
    "solar energy": {"code": 25, "description": "Electricity supply"},
    "wind energy": {"code": 25, "description": "Electricity supply"},
    "renewable energy": {"code": 25, "description": "Electricity supply"},
    "hydropower": {"code": 25, "description": "Electricity supply"},
    "power plant": {"code": 25, "description": "Electricity supply"},

    # IAF 26 - Gas supply
    "gas supply": {"code": 26, "description": "Gas supply"},
    "natural gas": {"code": 26, "description": "Gas supply"},
    "lpg": {"code": 26, "description": "Gas supply"},
    "gas distribution": {"code": 26, "description": "Gas supply"},
    "png": {"code": 26, "description": "Gas supply"},

    # IAF 27 - Water supply
    "water supply": {"code": 27, "description": "Water supply"},
    "water treatment": {"code": 27, "description": "Water supply"},
    "water utility": {"code": 27, "description": "Water supply"},
    "sewage": {"code": 27, "description": "Water supply"},
    "wastewater": {"code": 27, "description": "Water supply"},
    "desalination": {"code": 27, "description": "Water supply"},

    # IAF 28 - Construction
    "construction": {"code": 28, "description": "Construction"},
    "building": {"code": 28, "description": "Construction"},
    "civil engineering": {"code": 28, "description": "Construction"},
    "infrastructure": {"code": 28, "description": "Construction"},
    # "installation" owned here (IAF 28) — NOT duplicated in IAF 35
    "installation": {"code": 28, "description": "Construction"},
    "erection": {"code": 28, "description": "Construction"},
    "commissioning": {"code": 28, "description": "Construction"},
    "interior fit out": {"code": 28, "description": "Construction"},
    "road construction": {"code": 28, "description": "Construction"},
    "bridge": {"code": 28, "description": "Construction"},

    # IAF 29 - Wholesale and retail trade
    "wholesale": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    "retail": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    "trade": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    "sales": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    "trading": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    "import export": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    # "distribution" owned here (IAF 29, goods trading context)
    "distribution": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},
    # "dispatch" owned here (IAF 29)
    "dispatch": {"code": 29, "description": "Wholesale and retail trade; Repair of motor vehicles, motorcycles and personal and household goods"},

    # IAF 30 - Hotels and restaurants
    "hotel": {"code": 30, "description": "Hotels and restaurants"},
    "hospitality": {"code": 30, "description": "Hotels and restaurants"},
    "restaurant": {"code": 30, "description": "Hotels and restaurants"},
    "catering": {"code": 30, "description": "Hotels and restaurants"},
    "food service": {"code": 30, "description": "Hotels and restaurants"},
    "resort": {"code": 30, "description": "Hotels and restaurants"},
    "canteen": {"code": 30, "description": "Hotels and restaurants"},

    # IAF 31 - Transport, storage and communication
    "transport": {"code": 31, "description": "Transport, storage and communication"},
    "transportation": {"code": 31, "description": "Transport, storage and communication"},
    # "logistics" owned here (IAF 31, physical movement context)
    "logistics": {"code": 31, "description": "Transport, storage and communication"},
    "warehousing": {"code": 31, "description": "Transport, storage and communication"},
    "storage": {"code": 31, "description": "Transport, storage and communication"},
    "communication": {"code": 31, "description": "Transport, storage and communication"},
    "courier": {"code": 31, "description": "Transport, storage and communication"},
    "freight": {"code": 31, "description": "Transport, storage and communication"},
    "supply chain": {"code": 31, "description": "Transport, storage and communication"},
    "cold chain": {"code": 31, "description": "Transport, storage and communication"},
    "third party logistics": {"code": 31, "description": "Transport, storage and communication"},
    "3pl": {"code": 31, "description": "Transport, storage and communication"},
    "fleet management": {"code": 31, "description": "Transport, storage and communication"},

    # IAF 32 - Financial intermediation; real estate; renting
    "financial": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "finance": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "banking": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "insurance": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "real estate": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "renting": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "leasing": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "investment": {"code": 32, "description": "Financial intermediation; real estate; renting"},
    "asset management": {"code": 32, "description": "Financial intermediation; real estate; renting"},

    # IAF 33 - Information technology
    "information technology": {"code": 33, "description": "Information technology"},
    "it": {"code": 33, "description": "Information technology"},
    "software": {"code": 33, "description": "Information technology"},
    "software development": {"code": 33, "description": "Information technology"},
    "it services": {"code": 33, "description": "Information technology"},
    "data center": {"code": 33, "description": "Information technology"},
    "cybersecurity": {"code": 33, "description": "Information technology"},
    "cloud services": {"code": 33, "description": "Information technology"},
    "erp": {"code": 33, "description": "Information technology"},
    "iot": {"code": 33, "description": "Information technology"},
    "artificial intelligence": {"code": 33, "description": "Information technology"},
    "network services": {"code": 33, "description": "Information technology"},
    "telecom": {"code": 33, "description": "Information technology"},

    # IAF 34 - Engineering services
    "engineering": {"code": 34, "description": "Engineering services"},
    "engineering services": {"code": 34, "description": "Engineering services"},
    "design": {"code": 34, "description": "Engineering services"},
    "r&d": {"code": 34, "description": "Engineering services"},
    "research": {"code": 34, "description": "Engineering services"},
    "research and development": {"code": 34, "description": "Engineering services"},
    "technical services": {"code": 34, "description": "Engineering services"},
    "testing": {"code": 34, "description": "Engineering services"},
    "inspection": {"code": 34, "description": "Engineering services"},
    "quality assurance": {"code": 34, "description": "Engineering services"},
    "calibration": {"code": 34, "description": "Engineering services"},
    "ndt": {"code": 34, "description": "Engineering services"},
    "non-destructive testing": {"code": 34, "description": "Engineering services"},
    "metrology": {"code": 34, "description": "Engineering services"},
    # "laboratory" is split — testing labs belong here
    "testing laboratory": {"code": 34, "description": "Engineering services"},
    "testing lab": {"code": 34, "description": "Engineering services"},
    "certification": {"code": 34, "description": "Engineering services"},
    "third party inspection": {"code": 34, "description": "Engineering services"},
    "geotechnical": {"code": 34, "description": "Engineering services"},
    "surveying": {"code": 34, "description": "Engineering services"},

    # IAF 35 - Other services
    "services": {"code": 35, "description": "Other services"},
    "consulting": {"code": 35, "description": "Other services"},
    "consultancy": {"code": 35, "description": "Other services"},
    "maintenance": {"code": 35, "description": "Other services"},
    "repair": {"code": 35, "description": "Other services"},
    "facility management": {"code": 35, "description": "Other services"},
    "cleaning": {"code": 35, "description": "Other services"},
    "security": {"code": 35, "description": "Other services"},
    "packaging": {"code": 35, "description": "Other services"},
    "labeling": {"code": 35, "description": "Other services"},
    # "media" corrected to IAF 35 (not IAF 8)
    "media": {"code": 35, "description": "Other services"},
    "broadcast": {"code": 35, "description": "Other services"},
    "event management": {"code": 35, "description": "Other services"},
    "manpower": {"code": 35, "description": "Other services"},
    "staffing": {"code": 35, "description": "Other services"},
    "pest control": {"code": 35, "description": "Other services"},
    "waste disposal": {"code": 35, "description": "Other services"},

    # IAF 36 - Public administration
    "public administration": {"code": 36, "description": "Public administration"},
    "government": {"code": 36, "description": "Public administration"},
    "regulatory": {"code": 36, "description": "Public administration"},
    "municipal": {"code": 36, "description": "Public administration"},
    "defence services": {"code": 36, "description": "Public administration"},

    # IAF 37 - Education
    "education": {"code": 37, "description": "Education"},
    "training": {"code": 37, "description": "Education"},
    "school": {"code": 37, "description": "Education"},
    "university": {"code": 37, "description": "Education"},
    "college": {"code": 37, "description": "Education"},
    "e-learning": {"code": 37, "description": "Education"},
    "vocational training": {"code": 37, "description": "Education"},

    # IAF 38 - Health and social work
    "health": {"code": 38, "description": "Health and social work"},
    "healthcare": {"code": 38, "description": "Health and social work"},
    "hospital": {"code": 38, "description": "Health and social work"},
    "medical": {"code": 38, "description": "Health and social work"},
    "social work": {"code": 38, "description": "Health and social work"},
    # clinical labs belong to IAF 38; testing labs belong to IAF 34
    "laboratory": {"code": 38, "description": "Health and social work"},
    "clinical laboratory": {"code": 38, "description": "Health and social work"},
    "diagnostic": {"code": 38, "description": "Health and social work"},
    "pathology": {"code": 38, "description": "Health and social work"},
    "pharmacy": {"code": 38, "description": "Health and social work"},
    "clinic": {"code": 38, "description": "Health and social work"},
    "nursing": {"code": 38, "description": "Health and social work"},
    "rehabilitation": {"code": 38, "description": "Health and social work"},

    # IAF 39 - Other social services
    "social services": {"code": 39, "description": "Other social services"},
    "ngo": {"code": 39, "description": "Other social services"},
    "community": {"code": 39, "description": "Other social services"},
    "welfare": {"code": 39, "description": "Other social services"},
    "charity": {"code": 39, "description": "Other social services"},
    "non-profit": {"code": 39, "description": "Other social services"},
}



# --- A*38 Code Mapping ---
A38_CODE_MAPPING = {
    "01": "A",  "02": "A",  "03": "A",
    "05": "B",  "06": "B",  "07": "B",  "08": "B",  "09": "B",
    "10": "CA", "11": "CA", "12": "CA",
    "13": "CB", "14": "CB", "15": "CB",
    "16": "CC", "17": "CC", "18": "CC",
    "19": "CD",
    "20": "CE",
    "21": "CF",
    "22": "CG", "23": "CG",
    "24": "CH", "25": "CH",
    "26": "CI",
    "27": "CJ",
    "28": "CK",
    "29": "CL", "30": "CL",
    "31": "CM", "32": "CM", "33": "CM",
    "35": "D",
    "36": "E",  "37": "E",  "38": "E",  "39": "E",
    "41": "F",  "42": "F",  "43": "F",
    "45": "G",  "46": "G",  "47": "G",
    "49": "H",  "50": "H",  "51": "H",  "52": "H",  "53": "H",
    "55": "I",  "56": "I",
    "58": "JA", "59": "JA", "60": "JA",
    "61": "JB",
    "62": "JC", "63": "JC",
    "64": "K",  "65": "K",  "66": "K",
    "68": "L",
    "69": "MA", "70": "MA", "71": "MA", "73": "MA", "74": "MA", "75": "MA",
    "72": "MB",
    "77": "N",  "78": "N",  "79": "N",  "80": "N",  "81": "N",  "82": "N",
    "84": "O",
    "85": "P",
    "86": "QA",
    "87": "QB", "88": "QB",
    "90": "R",  "91": "R",  "92": "R",  "93": "R",
    "94": "S",  "95": "S",  "96": "S",
}


# --- Direct A*38 keyword fallback (used when NACE yields nothing) ---
DIRECT_A38_KEYWORDS = {
    "CE":  ["chemical", "chemicals", "specialty chemical", "agrochemical",
            "dyes", "pigments", "intermediate", "solvent", "adhesive",
            "coating", "paint", "resin", "surfactant", "detergent",
            "ethylene oxide", "eto", "carbon dioxide"],
    "CF":  ["pharma", "pharmaceutical", "drug", "medicine", "medicinal",
            "biopharmaceutical", "api", "bulk drug", "formulation",
            "nutraceutical", "dosage"],
    "CG":  ["rubber", "plastic", "polymer", "elastomer", "tyre", "tire",
            "ceramic", "glass", "mineral", "stone", "abrasive", "tile"],
    "CH":  ["metal", "steel", "iron", "aluminium", "aluminum", "copper",
            "casting", "forging", "fabricated metal", "electroplating",
            "galvanizing", "fastener", "pipe", "tube"],
    "CI":  ["electronic", "electronics", "semiconductor", "optical",
            "printed circuit", "pcb", "computer"],
    "CJ":  ["electrical", "transformer", "switchgear", "cable", "wiring",
            "motor", "generator", "battery", "solar panel"],
    "CK":  ["machinery", "machine", "equipment", "pump", "valve",
            "compressor", "turbine", "boiler", "heat exchanger"],
    "CL":  ["automotive", "automobile", "vehicle", "railway", "transport equipment",
            "bus", "truck", "tractor", "two-wheeler"],
    "CA":  ["food", "beverage", "tobacco", "dairy", "bakery", "cereal"],
    "CB":  ["textile", "garment", "apparel", "clothing", "fabric",
            "yarn", "leather", "footwear"],
    "CC":  ["wood", "timber", "furniture", "paper", "pulp", "printing"],
    "CD":  ["petroleum", "refinery", "fuel", "coke", "lubricant"],
    "MB":  ["research", "r&d", "development", "research and development"],
    "MA":  ["engineering", "testing", "inspection", "calibration",
            "technical", "metrology", "ndt"],
    "F":   ["construction", "building", "civil", "infrastructure"],
    "G":   ["wholesale", "retail", "sales", "trading", "distribution", "dispatch"],
    "H":   ["transport", "logistics", "warehousing", "freight", "storage"],
    "D":   ["electricity", "power generation", "power plant", "renewable energy"],
    "E":   ["water", "sewage", "wastewater", "waste management", "recycling"],
    "I":   ["hotel", "restaurant", "hospitality", "catering"],
    "JC":  ["software", "it ", "information technology", "data center",
            "cybersecurity", "cloud"],
    "JB":  ["telecom", "telecommunication"],
    "K":   ["finance", "banking", "insurance", "financial"],
    "P":   ["education", "training", "school", "university"],
    "QA":  ["healthcare", "hospital", "medical", "health", "clinical",
            "laboratory", "diagnostic"],
}