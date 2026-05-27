# complete_opensearch_setup.py

import json
import os
from pathlib import Path
from opensearchpy import OpenSearch

from data import GulmiOpenSearchIndexer
from service import GulmiQueryService

DATASET_PATH = Path("gulmi_complete_address_dataset.json")


def create_sample_dataset():
    sample_dataset = {
        "metadata": {"total_records": {"toles": 1}},
        "municipalities": [
            {
                "id": 1,
                "code": "M-1",
                "district_id": 1,
                "name_en": "Musikot Municipality",
                "name_np": "मुसिकोट नगरपालिका",
                "type": "municipality",
                "type_code": 3,
                "wards": 10,
                "website": "",
                "email": "",
                "phone": "",
                "established_year": 2014,
                "area_sq_km": 50.0,
                "population": 25000,
                "center_lat": 28.1,
                "center_lon": 82.1
            }
        ],
        "wards": [
            {
                "id": 1,
                "code": "W-1",
                "municipality_id": 1,
                "ward_number": 1,
                "name_en": "Ward 1",
                "name_np": "वडा १",
                "name_local_en": "Musikot Ward 1",
                "name_local_np": "मुसिकोट वडा १",
                "center_lat": 28.11,
                "center_lon": 82.11,
                "population": 2500,
                "households": 500,
                "area_sq_km": 5.0
            }
        ],
        "tole": [
            {
                "id": 1,
                "code": "T-1",
                "ward_id": 1,
                "tole_name_en": "Tole Wam",
                "tole_name_np": "टोल वाम",
                "tole_type": "Residential",
                "postal_code": "33000",
                "latitude": 28.115,
                "longitude": 82.115,
                "population": 1200,
                "households": 250,
                "landmarks_nearby": ["Bus Park", "School"],
                "suggest": {}
            }
        ],
        "person_names": [
            {
                "id": 1,
                "full_name": "Bishnu Sharma",
                "full_name_np": "बिष्णु शर्मा",
                "first_name": "Bishnu",
                "first_name_np": "बिष्णु",
                "middle_name": "",
                "middle_name_np": "",
                "last_name": "Sharma",
                "last_name_np": "शर्मा",
                "gender": "Male",
                "popularity_score": 10,
                "common_in_districts": ["Gulmi"],
                "name_frequency": "high"
            }
        ],
        "address_mappings": [
            {
                "id": 1,
                "person_name": "Bishnu Sharma",
                "municipality_id": 1,
                "municipality_name": "Musikot Municipality",
                "ward_id": 1,
                "ward_number": 1,
                "tole_id": 1,
                "tole_name": "Tole Wam",
                "street_id": 0,
                "house_number": "12A",
                "current_address": true,
                "permanent_address": false,
                "full_address_en": "12A, Tole Wam, Ward 1, Musikot Municipality",
                "full_address_np": "१२ए, टोल वाम, वडा १, मुसिकोट नगरपालिका",
                "postal_code": "33000",
                "latitude": 28.115,
                "longitude": 82.115,
                "suggest": {}
            }
        ]
    }

    DATASET_PATH.write_text(json.dumps(sample_dataset, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Created sample dataset at {DATASET_PATH}")


def load_dataset():
    if not DATASET_PATH.exists():
        print("Sample dataset not found. Creating default dataset...")
        create_sample_dataset()

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def setup_opensearch_for_gulmi():
    """Complete setup script for Gulmi address data in OpenSearch"""
    
    
    print("\n📂 Loading Gulmi dataset...")
    dataset = load_dataset()
    print(f"✓ Loaded dataset with {dataset.get('metadata', {}).get('total_records', {}).get('toles', 0)} toles")

    print("\n🔌 Connecting to OpenSearch...")
    try:
        client = OpenSearch(
            hosts=[{"host": "localhost", "port": 9200}],
            http_compress=True,
            use_ssl=False,
            verify_certs=False,
            timeout=30
        )
        client.info()
        print("✓ Connected to OpenSearch")
    except Exception as e:
        print(f"✗ Failed to connect: {e}")
        print("\nPlease start OpenSearch first:")
        print("docker compose up -d")
        return

    indexer = GulmiOpenSearchIndexer()
    print("\n📊 Creating indices...")
    indexer.create_all_indices()

    print("\n📤 Indexing data...")
    indexer.index_all_data(dataset)

    print("\n🔍 Testing queries...")
    query_service = GulmiQueryService()
    print("\n1. Testing 'Resu' in municipalities:")
    results = query_service.autocomplete_municipality("Resu", size=3)
    for r in results:
        print(f"   → {r['text']} (score: {r['score']:.2f})")

    print("\n2. Testing typo 'muskot' (should find Musikot):")
    results = query_service.search_by_typo("muskot", field="municipality")
    for r in results:
        print(f"   → {r['text']} (score: {r['score']:.2f})")

    print("\n3. Testing 'Bazar' in toles:")
    results = query_service.autocomplete_tole("Bazar", size=3)
    for r in results:
        print(f"   → {r['text']}")

    print("\n4. Testing 'Bishnu' in person names:")
    results = query_service.autocomplete_person("Bishnu", size=3)
    for r in results:
        print(f"   → {r['text']}")

    print("\n" + "=" * 60)
    print("✅ SETUP COMPLETE!")
    print("=" * 60)
    print("\n📋 API Endpoints ready for frontend:")
    print("   - Municipality: /api/autocomplete/municipality?q=resu")
    print("   - Ward: /api/autocomplete/ward?q=1&municipality_id=1")
    print("   - Tole: /api/autocomplete/tole?q=bazar&ward_id=5")
    print("   - Person: /api/autocomplete/person?q=bishnu")
    print("   - Address: /api/autocomplete/address?q=tamghas")
    print("   - Typo handling: /api/search/typo?q=muskot&field=municipality")

# FastAPI endpoints for frontend integration
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(title="Gulmi Address Autocomplete API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", include_in_schema=False)
async def root():
    return FileResponse("static/index.html")

query_service = GulmiQueryService()

@app.get("/api/autocomplete/municipality")
async def autocomplete_municipality(
    q: str = Query(..., min_length=1),
    fuzzy: bool = Query(True),
    limit: int = Query(10)
):
    """Autocomplete for municipalities"""
    results = query_service.autocomplete_municipality(q, size=limit, fuzzy=fuzzy)
    return {"query": q, "suggestions": results}

@app.get("/api/autocomplete/ward")
async def autocomplete_ward(
    q: str = Query(..., min_length=1),
    municipality_id: int = Query(None),
    limit: int = Query(10)
):
    """Autocomplete for wards with municipality context"""
    results = query_service.autocomplete_ward(q, municipality_id=municipality_id, size=limit)
    return {"query": q, "suggestions": results}

@app.get("/api/autocomplete/tole")
async def autocomplete_tole(
    q: str = Query(..., min_length=1),
    ward_id: int = Query(None),
    municipality_id: int = Query(None),
    limit: int = Query(10)
):
    """Autocomplete for toles with ward/municipality context"""
    results = query_service.autocomplete_tole(q, ward_id=ward_id, municipality_id=municipality_id, size=limit)
    return {"query": q, "suggestions": results}

@app.get("/api/autocomplete/person")
async def autocomplete_person(
    q: str = Query(..., min_length=1),
    gender: str = Query(None),
    limit: int = Query(10)
):
    """Autocomplete for person names"""
    results = query_service.autocomplete_person(q, gender=gender, size=limit)
    return {"query": q, "suggestions": results}

@app.get("/api/autocomplete/address")
async def autocomplete_address(
    q: str = Query(..., min_length=1),
    limit: int = Query(10)
):
    """Autocomplete for complete addresses"""
    results = query_service.autocomplete_address(q, size=limit)
    return {"query": q, "suggestions": results}

@app.get("/api/search/typo")
async def handle_typo(
    q: str = Query(..., min_length=1),
    field: str = Query("municipality")
):
    """Handle common typos like 'muskot' -> 'Musikot'"""
    results = query_service.search_by_typo(q, field=field)
    return {"query": q, "field": field, "suggestions": results}

@app.get("/api/search/hierarchical")
async def hierarchical_search(
    municipality: str = Query(None),
    ward: str = Query(None),
    tole: str = Query(None)
):
    """Hierarchical search with context"""
    results = query_service.get_hierarchical_suggestions(municipality, ward, tole)
    return results

@app.get("/api/search/multi")
async def multi_field_search(
    q: str = Query(..., min_length=1),
    fields: str = Query("municipality,ward,tole,person,address")
):
    """Search across multiple fields"""
    field_list = fields.split(",")
    results = query_service.multi_field_search(q, fields=field_list)
    return {"query": q, "results": results}

if __name__ == "__main__":
    setup_opensearch_for_gulmi()
    
    # Start FastAPI server
    import uvicorn
    port = int(os.getenv("PORT", 8006))
    print(f"\n🚀 Starting FastAPI server on port {port}...")
    uvicorn.run(app, host="127.0.0.1", port=port)