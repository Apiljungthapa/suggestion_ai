"""Generate comprehensive Gulmi district dataset for production use"""

import json
from typing import List, Dict, Any

class GulmiDatasetGenerator:
    """Generate realistic Gulmi district data"""
    
    MUNICIPALITIES = {
        "Musikot Municipality": {"code": "M-0", "wards": 10, "lat": 28.20, "lon": 82.00},
        "Resunga Municipality": {"code": "M-1", "wards": 7, "lat": 28.15, "lon": 82.05},
        "Kaligandaki Rural Municipality": {"code": "M-2", "wards": 8, "lat": 28.20, "lon": 82.10},
        "Gulmi Darbar Rural Municipality": {"code": "M-3", "wards": 9, "lat": 28.05, "lon": 82.25},
        "Satyawati Rural Municipality": {"code": "M-4", "wards": 7, "lat": 28.10, "lon": 82.35},
        "Chandrakot Rural Municipality": {"code": "M-5", "wards": 8, "lat": 28.00, "lon": 82.15},
        "Rurukshetra Rural Municipality": {"code": "M-6", "wards": 6, "lat": 27.95, "lon": 82.20},
        "Chhatrakot Rural Municipality": {"code": "M-7", "wards": 7, "lat": 28.25, "lon": 82.05},
        "Dhurkot Rural Municipality": {"code": "M-8", "wards": 6, "lat": 28.30, "lon": 82.30},
        "Madane Rural Municipality": {"code": "M-9", "wards": 7, "lat": 27.90, "lon": 82.10},
        "Malika Rural Municipality": {"code": "M-10", "wards": 8, "lat": 28.35, "lon": 82.40},
    }
    
    TOLE_NAMES = [
    # Actual Gulmi toles/places (real locations)
    "Resunga", "Tamghas", "Harsahi", "Dharmadevi", "Aarukharka", "Khalanga", "Madane",
    "Bharse", "Hunga", "Jalpa", "Kunchha", "Sirseni", "Baluwatar", "Simichaur",
    "Malika", "Chhatrakot", "Rurukshetra", "Purtighat", "Satbhanjyang", "Dubichaur",
    "Barchhabang", "Hawaldar Gaun", "Lamichaur", "Pipaldhara", "Chainpur",
    
    # Common Gulmi settlement patterns
    "Dihi", "Besi", "Gau", "Tol", "Pokhari", "Danda", "Bhanjyang", "Kholagau",
    "Pakho", "Patihalna", "Majhgaun", "Okharbot", "Sisne", "Thulo Pakho", "Sano Pakho",
    
    # Market/administrative centers in Gulmi
    "Tamghas Bazar", "Resunga Bazar", "Aarukharka Bazar", "Madane Bazar", "Jalpa Bazar",
    "Ruru Bazar", "Khalanga Bazar", "Musikot Bazar", "Badagaun Bazar", "Chandrakot Bazar",
    
    # Historical/cultural places
    "Resunga Temple Area", "Ruru Kshetra", "Chhatrakot Darbar", "Malika Mandir",
    "Satbhanjya Temple", "Jalpa Devi Temple", "Dharmadevi Temple", "Kali Mandir",
    
    # Natural landmarks
    "Resunga Hill", "Badigad Riverbank", "Kali Gandaki River", "Jalpa Hill",
    "Chhatrakot Hill", "Dhorpatan Valley", "Kanti Rajpath", "Siddhartha Highway",
    
    # Specific Gulmi villages (real names)
    "Barchhabang", "Durlung", "Pipaldhara", "Purtighat", "Amile", "Pipalbot",
    "Mallung", "Neta", "Karenga", "Majhkot", "Kunchha", "Musingh", "Dhamali"
]

    PERSON_FIRST_NAMES = [
        # Traditional Gulmi male names (common in the region)
        "Amar", "Bhakta", "Chakrabir", "Dharma", "Gyanendra", "Harihar", "Indra", "Jaya",
        "Kul", "Lok", "Mohan", "Nara", "Om", "Purna", "Rudra", "Shiva", "Tara", "Udaya",
        "Yam", "Yug", "Bishwa", "Dev", "Raj", "Pitambar", "Gopal", "Madhav", "Narayan",
        
        # Modern Gulmi male names
        "Saugat", "Samir", "Sushant", "Prabesh", "Nischal", "Bikal", "Roman", "Sulav",
        "Samyam", "Sandesh", "Aayush", "Bibek", "Kushal", "Pratik", "Sachin", "Rijan",
        
        # Traditional Gulmi female names
        "Bhimakumari", "Dhanamati", "Gomadevi", "Hiradevi", "Indrakala", "Jamuna", "Kaushilya",
        "Lalita", "Manamati", "Nandakumari", "Omdevi", "Punyamati", "Radhika", "Savitri",
        "Tulasi", "Urmila", "Yashoda", "Yamuna", "Belamati", "Chandra", "Dil", "Gita",
        
        # Modern Gulmi female names
        "Sarita", "Mina", "Kanta", "Sabina", "Rojina", "Karuna", "Srijana", "Anupa",
        "Rachana", "Sapana", "Usha", "Indira", "Bina", "Lila", "Sita", "Kalpana",
        
        # Gender-neutral names common in Gulmi
        "Bikash", "Bimal", "Bipana", "Sagar", "Sita", "Rita", "Ram", "Sita"
    ]

    PERSON_LAST_NAMES = [
        # Most common Gulmi surnames (by frequency/community)
        # Brahmin/Chhetri surnames - predominant in Gulmi
        "Pokharel", "Acharya", "Poudel", "Bhandari", "Dahal", "Koirala", "Nyaupane",
        "Adhikari", "Sharma", "Ghimire", "Bhattarai", "Bastola", "Gautam", "Paudel",
        "Bhusal", "Rijal", "Khanal", "Panthi", "Oli", "Lamichhane", "Sapkota",
        
        # Magar surnames (indigenous - large population in Gulmi)
        "Ghale", "Pun", "Roka", "Ale", "Budhathoki", "Chumi", "Jugjali", "Rana Magar",
        "Thapa Magar", "Sarukh", "Kami", "Damai", "Sarki", "Khadka",
        
        # Gurung surnames
        "Gurung", "Lamichhane", "Dallakoti", "Ranjit", "Karki", "Rai",
        
        # Tamang/other ethnicities
        "Tamang", "Lama", "Waiba", "Yonjan", "Shrestha", "Manandhar", "Maharjan",
        
        # Occupational surnames
        "Kami", "Damai", "Sarki", "Nakarmi", "Pariyar", "Vishwakarma", "Bishwokarma",
        "Sunuwar", "Majhi", "Kumal", "Thakuri", "Singh",
        
        # Government service family surnames
        "Rijal", "Poudyal", "Bhandari", "Prasai", "Neupane", "Bastakoti", "Khanal",
        "Gyawali", "Parajuli", "Regmi", "Dhakal", "Subedi", "Lamsal", "Baniya",
        
        # Dalit community surnames
        "Kami", "Bishwakarma", "Damai", "Sunuwar", "Pariyar", "Mijar", "Nepali",
        "Nagarkoti", "Thami", "Chamling", "Magar", "Gole", "Chand", "Thapa"
    ]
        
    def __init__(self):
        self.municipality_id = 0
        self.ward_id = 0
        self.tole_id = 0
        self.person_id = 0
        self.address_id = 0
    
    def generate_municipalities(self) -> List[Dict[str, Any]]:
        """Generate all municipalities"""
        municipalities = []
        
        for idx, (name, info) in enumerate(self.MUNICIPALITIES.items(), 1):
            self.municipality_id = idx
            municipalities.append({
                "id": idx,
                "code": info["code"],
                "district_id": 1,  # Gulmi district
                "name_en": name,
                "name_np": self._to_nepali(name),
                "type": "rural_municipality",
                "type_code": 2,  # Rural municipality code
                "wards": info["wards"],
                "website": "",
                "email": "",
                "phone": "",
                "established_year": 2017,
                "area_sq_km": 60 + (idx * 15),
                "population": 30000 + (idx * 5000),
                "center_lat": info["lat"],
                "center_lon": info["lon"]
            })
        
        return municipalities
    
    def generate_wards(self, municipalities: List[Dict]) -> List[Dict[str, Any]]:
        """Generate wards for each municipality"""
        wards = []
        ward_id = 0
        
        for mun in municipalities:
            for ward_num in range(1, mun["wards"] + 1):
                ward_id += 1
                wards.append({
                    "id": ward_id,
                    "code": f"W-{mun['id']}-{ward_num}",
                    "municipality_id": mun["id"],
                    "ward_number": ward_num,
                    "name_en": f"Ward {ward_num}",
                    "name_np": f"वडा {self._number_to_nepali(ward_num)}",
                    "name_local_en": f"{mun['name_en'].split()[0]} Ward {ward_num}",
                    "name_local_np": f"{self._to_nepali(mun['name_en'].split()[0])} वडा {self._number_to_nepali(ward_num)}",
                    "center_lat": mun["center_lat"] + (ward_num * 0.01),
                    "center_lon": mun["center_lon"] + (ward_num * 0.01),
                    "population": 2500 + (ward_num * 200),
                    "households": 500 + (ward_num * 40),
                    "area_sq_km": 5.0 + (ward_num * 0.2)
                })
        
        return wards
    
    def generate_toles(self, wards: List[Dict], municipalities: List[Dict]) -> List[Dict[str, Any]]:
        """Generate toles for each ward"""

        toles = []
        tole_id = 0
        
        for ward in wards:
            # Generate 3-5 toles per ward
            num_toles = 3 + (ward["ward_number"] % 3)
            
            for tole_idx in range(num_toles):
                tole_id += 1
                tole_name_idx = (tole_id + ward["ward_number"]) % len(self.TOLE_NAMES)
                tole_name = self.TOLE_NAMES[tole_name_idx]
                
                toles.append({
                    "id": tole_id,
                    "code": f"T-{ward['id']}-{tole_idx + 1}",
                    "ward_id": ward["id"],
                    "tole_name_en": tole_name,
                    "tole_name_np": self._to_nepali(tole_name),
                    "tole_type": ["Residential", "Commercial", "Mixed"][tole_idx % 3],
                    "postal_code": f"3300{ward['municipality_id']}{ward['ward_number']:02d}",
                    "latitude": ward["center_lat"] + (tole_idx * 0.002),
                    "longitude": ward["center_lon"] + (tole_idx * 0.002),
                    "population": 1200 + (tole_idx * 150),
                    "households": 250 + (tole_idx * 30),
                    "landmarks_nearby": self._get_landmarks(tole_name)
                })
        
        return toles
    
    def generate_person_names(self, count: int = 500) -> List[Dict[str, Any]]:
        """Generate realistic person names"""
        first_names = list(dict.fromkeys(self.PERSON_FIRST_NAMES))
        last_names = list(dict.fromkeys(self.PERSON_LAST_NAMES))
        max_unique_names = len(first_names) * len(last_names)

        if count > max_unique_names:
            raise ValueError(
                f"Cannot generate {count} unique names from {len(first_names)} first names "
                f"and {len(last_names)} last names ({max_unique_names} max)."
            )

        persons = []
        combinations = [
            (first, last)
            for first in first_names
            for last in last_names
        ]

        for person_id, (first_name, last_name) in enumerate(combinations[:count], start=1):
            full_name = f"{first_name} {last_name}"
            gender = "Male" if person_id % 2 == 0 else "Female"

            persons.append({
                "id": person_id,
                "full_name": full_name,
                "full_name_np": f"{self._to_nepali(first_name)} {self._to_nepali(last_name)}",
                "first_name": first_name,
                "first_name_np": self._to_nepali(first_name),
                "middle_name": "",
                "middle_name_np": "",
                "last_name": last_name,
                "last_name_np": self._to_nepali(last_name),
                "gender": gender,
                "popularity_score": 5 + (person_id % 20),
                "common_in_districts": ["Gulmi"],
                "name_frequency": ["high", "medium", "low"][person_id % 3]
            })

        return persons
    
    def generate_addresses(self, toles: List[Dict], persons: List[Dict], municipalities: List[Dict], wards: List[Dict]) -> List[Dict[str, Any]]:
        """Generate complete addresses linking persons to locations"""
        addresses = []
        address_id = 0
        
        # Create a mapping of ward_id to municipality for quick lookup
        ward_mun_map = {}
        for mun in municipalities:
            for ward in wards:
                if ward["municipality_id"] == mun["id"]:
                    ward_mun_map[ward["id"]] = mun
        
        for person_idx, person in enumerate(persons):
            # Assign 1-3 addresses per person
            num_addresses = 1 + (person_idx % 2)
            
            for addr_idx in range(num_addresses):
                address_id += 1
                tole = toles[address_id % len(toles)]
                ward = next((w for w in wards if w["id"] == tole["ward_id"]), wards[0])
                municipality = ward_mun_map.get(ward["id"], municipalities[0])
                house_number = f"{address_id % 999 + 1}{'A' if address_id % 2 == 0 else ''}"
                
                addresses.append({
                    "id": address_id,
                    "person_name": person["full_name"],
                    "municipality_id": municipality["id"],
                    "municipality_name": municipality["name_en"],
                    "ward_id": ward["id"],
                    "ward_number": ward["ward_number"],
                    "tole_id": tole["id"],
                    "tole_name": tole["tole_name_en"],
                    "street_id": 0,
                    "house_number": house_number,
                    "current_address": addr_idx == 0,
                    "permanent_address": addr_idx != 0,
                    "full_address_en": f"{house_number}, {tole['tole_name_en']}, {ward['name_local_en']}, {municipality['name_en']}",
                    "full_address_np": f"{house_number}, {tole['tole_name_np']}, {ward['name_local_np']}, {municipality['name_np']}",
                    "postal_code": tole["postal_code"],
                    "latitude": tole["latitude"] + (addr_idx * 0.0001),
                    "longitude": tole["longitude"] + (addr_idx * 0.0001)
                })
        
        return addresses
    
    def generate_complete_dataset(self) -> Dict[str, Any]:
        """Generate the complete Gulmi district dataset"""
        municipalities = self.generate_municipalities()
        wards = self.generate_wards(municipalities)
        toles = self.generate_toles(wards, municipalities)
        persons = self.generate_person_names(count=500)
        addresses = self.generate_addresses(toles, persons, municipalities, wards)
        
        return {
            "metadata": {
                "district": "Gulmi",
                "country": "Nepal",
                "generated_for": "KYC Real-time Autocomplete",
                "total_records": {
                    "municipalities": len(municipalities),
                    "wards": len(wards),
                    "toles": len(toles),
                    "persons": len(persons),
                    "addresses": len(addresses)
                }
            },
            "municipalities": municipalities,
            "wards": wards,
            "tole": toles,
            "person_names": persons,
            "address_mappings": addresses
        }
    
    def _to_nepali(self, english_text: str) -> str:
        """Convert English text to Nepali (simplified for common names)"""
        nepali_map = {
            "Ishma": "इश्मा",
            "Kaligandaki": "कालीगन्डकी",
            "Gulmi": "गुल्मी",
            "Darbar": "दरबार",
            "Satyawati": "सत्यवती",
            "Chandrakot": "चन्द्रकोट",
            "Rurukshetra": "रुरुक्षेत्र",
            "Chhatrakot": "छत्रकोट",
            "Dhurkot": "धुरकोट",
            "Madane": "मदाने",
            "Malika": "मालिका",
            "Rural": "ग्रामीण",
            "Municipality": "नगरपालिका",
            "Ward": "वडा",
            "Bazar": "बजार",
            "Main": "मुख्य",
            "Road": "सडक",
            "Temple": "मन्दिर",
            "Area": "क्षेत्र",
            "School": "विद्यालय",
            "Lane": "गली",
            "Hospital": "अस्पताल",
            "Market": "बाजार",
            "Street": "सडक",
            "Bus": "बस",
            "Park": "पार्क",
            "Residential": "आवासीय",
            "Commercial": "वाणिज्यिक",
            "Mixed": "मिश्रित",
            "Chowk": "चौक",
            "Nagar": "नगर",
            "Naya": "नयाँ",
            "Purano": "पुरानो",
            "Ghar": "घर",
        }
        
        for eng, nep in nepali_map.items():
            english_text = english_text.replace(eng, nep)
        
        return english_text
    
    def _number_to_nepali(self, num: int) -> str:
        """Convert number to Nepali numerals"""
        nepali_nums = {
            "0": "०", "1": "१", "2": "२", "3": "३", "4": "४",
            "5": "५", "6": "६", "7": "७", "8": "८", "9": "९"
        }
        return "".join(nepali_nums.get(c, c) for c in str(num))
    
    def _get_landmarks(self, tole_name: str) -> List[str]:
        """Get realistic landmarks for a tole"""
        landmark_map = {
            "Bazar": ["Market", "Shops", "ATM"],
            "Main": ["Main Gate", "Park", "Temple"],
            "Hospital": ["Health Center", "Pharmacy", "Clinic"],
            "School": ["School Building", "Ground", "Library"],
            "Temple": ["Temple", "Sacred Site", "Pilgrimage Point"],
            "Bus": ["Bus Station", "Parking", "Ticket Counter"],
            "Park": ["Public Park", "Playground", "Sitting Area"],
        }
        
        for key, landmarks in landmark_map.items():
            if key.lower() in tole_name.lower():
                return landmarks
        
        return ["Local Shop", "Chowk", "Main Intersection"]


def save_dataset(filename: str = "gulmi_complete_address_dataset.json"):
    """Generate and save the complete dataset"""
    print("🔄 Generating comprehensive Gulmi district dataset...")
    generator = GulmiDatasetGenerator()
    dataset = generator.generate_complete_dataset()
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Dataset generated successfully!")
    print(f"📊 Total Records:")
    for record_type, count in dataset["metadata"]["total_records"].items():
        print(f"   - {record_type}: {count}")
    
    print(f"\n💾 Saved to: {filename}")
    return dataset


if __name__ == "__main__":
    save_dataset()
