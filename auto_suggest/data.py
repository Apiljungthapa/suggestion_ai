import json
from opensearchpy import OpenSearch, helpers
from datetime import datetime

class GulmiOpenSearchIndexer:
    """Complete OpenSearch indexer for Gulmi address data"""
    
    def __init__(self, host='localhost', port=9200):
        self.client = OpenSearch(
            hosts=[{'host': host, 'port': port}],
            http_compress=True,
            use_ssl=False,
            verify_certs=False,
            timeout=30
        )
        
    def create_all_indices(self):
        """Create all necessary indices with proper mappings"""
        
        # 1. Municipalities Index
        municipalities_mapping = {
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 1,
                "analysis": {
                    "filter": {
                        "nepali_stop": {
                            "type": "stop",
                            "stopwords": ["को", "मा", "ले", "बाट", "मार्फत"]
                        },
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        },
                        "nepali_synonyms": {
                            "type": "synonym",
                            "synonyms": [
                                "नगरपालिका, municipality",
                                "गाउँपालिका, rural municipality",
                                "महानगरपालिका, metropolitan city"
                            ]
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        },
                        "nepali_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "nepali_stop", "nepali_synonyms"]
                        },
                        "search_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "code": {"type": "keyword"},
                    "district_id": {"type": "integer"},
                    "name_en": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer",
                                "search_analyzer": "search_analyzer"
                            },
                            "fuzzy": {
                                "type": "text",
                                "analyzer": "standard",
                                "term_vector": "with_positions_offsets"
                            }
                        }
                    },
                    "name_np": {
                        "type": "text",
                        "analyzer": "nepali_analyzer",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "type": {"type": "keyword"},
                    "type_code": {"type": "integer"},
                    "wards": {"type": "integer"},
                    "website": {"type": "keyword"},
                    "email": {"type": "keyword"},
                    "phone": {"type": "keyword"},
                    "established_year": {"type": "integer"},
                    "area_sq_km": {"type": "float"},
                    "population": {"type": "integer"},
                    "center_location": {"type": "geo_point"},
                    "suggest": {
                        "type": "completion",
                        "analyzer": "simple",
                        "search_analyzer": "simple",
                        "preserve_separators": True,
                        "preserve_position_increments": True,
                        "max_input_length": 50
                    }
                }
            }
        }
        
        # 2. Wards Index
        wards_mapping = {
            "settings": {
                "analysis": {
                    "filter": {
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "code": {"type": "keyword"},
                    "municipality_id": {"type": "integer"},
                    "ward_number": {"type": "integer"},
                    "name_en": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer"
                            }
                        }
                    },
                    "name_np": {"type": "text"},
                    "name_local_en": {"type": "text"},
                    "name_local_np": {"type": "text"},
                    "center_location": {"type": "geo_point"},
                    "population": {"type": "integer"},
                    "households": {"type": "integer"},
                    "area_sq_km": {"type": "float"},
                    "suggest": {"type": "completion"}
                }
            }
        }
        
        # 3. Tole Index
        tole_mapping = {
            "settings": {
                "analysis": {
                    "filter": {
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "code": {"type": "keyword"},
                    "ward_id": {"type": "integer"},
                    "tole_name_en": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer"
                            }
                        }
                    },
                    "tole_name_np": {"type": "text"},
                    "tole_type": {"type": "keyword"},
                    "postal_code": {"type": "keyword"},
                    "location": {"type": "geo_point"},
                    "population": {"type": "integer"},
                    "households": {"type": "integer"},
                    "landmarks_nearby": {"type": "keyword"},
                    "suggest": {"type": "completion"}
                }
            }
        }
        
        # 4. Streets Index
        streets_mapping = {
            "settings": {
                "analysis": {
                    "filter": {
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "code": {"type": "keyword"},
                    "municipality_id": {"type": "integer"},
                    "street_name_en": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer"
                            }
                        }
                    },
                    "street_name_np": {"type": "text"},
                    "street_type": {"type": "keyword"},
                    "length_km": {"type": "float"},
                    "surface_type": {"type": "keyword"},
                    "connected_toles": {"type": "keyword"},
                    "status": {"type": "keyword"},
                    "suggest": {"type": "completion"}
                }
            }
        }
        
        # 5. Landmarks Index
        landmarks_mapping = {
            "settings": {
                "analysis": {
                    "filter": {
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "code": {"type": "keyword"},
                    "municipality_id": {"type": "integer"},
                    "landmark_name_en": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer"
                            }
                        }
                    },
                    "landmark_name_np": {"type": "text"},
                    "landmark_type": {"type": "keyword"},
                    "category": {"type": "keyword"},
                    "location": {"type": "geo_point"},
                    "address": {"type": "text"},
                    "contact": {"type": "keyword"},
                    "nearby_toles": {"type": "keyword"},
                    "operating_hours": {"type": "keyword"},
                    "rating": {"type": "float"},
                    "suggest": {"type": "completion"}
                }
            }
        }
        
        # 6. Person Names Index
        persons_mapping = {
            "settings": {
                "analysis": {
                    "filter": {
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "full_name": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer"
                            }
                        }
                    },
                    "full_name_np": {"type": "text"},
                    "first_name": {"type": "text"},
                    "first_name_np": {"type": "text"},
                    "middle_name": {"type": "text"},
                    "middle_name_np": {"type": "text"},
                    "last_name": {"type": "text"},
                    "last_name_np": {"type": "text"},
                    "gender": {"type": "keyword"},
                    "popularity_score": {"type": "integer"},
                    "common_in_districts": {"type": "keyword"},
                    "name_frequency": {"type": "keyword"},
                    "suggest": {"type": "completion"}
                }
            }
        }
        
        # 7. Complete Addresses Index (for combined search)
        addresses_mapping = {
            "settings": {
                "analysis": {
                    "filter": {
                        "edge_ngram_filter": {
                            "type": "edge_ngram",
                            "min_gram": 2,
                            "max_gram": 20
                        }
                    },
                    "analyzer": {
                        "autocomplete_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "edge_ngram_filter"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "person_name": {"type": "text"},
                    "municipality_id": {"type": "integer"},
                    "municipality_name": {"type": "text"},
                    "ward_id": {"type": "integer"},
                    "ward_number": {"type": "integer"},
                    "tole_id": {"type": "integer"},
                    "tole_name": {"type": "text"},
                    "street_id": {"type": "integer"},
                    "house_number": {"type": "keyword"},
                    "current_address": {"type": "boolean"},
                    "permanent_address": {"type": "boolean"},
                    "full_address_en": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"},
                            "autocomplete": {
                                "type": "text",
                                "analyzer": "autocomplete_analyzer"
                            }
                        }
                    },
                    "full_address_np": {"type": "text"},
                    "postal_code": {"type": "keyword"},
                    "location": {"type": "geo_point"},
                    "suggest": {"type": "completion"}
                }
            }
        }
        
        # Create all indices
        indices = {
            "gulmi_municipalities": municipalities_mapping,
            "gulmi_wards": wards_mapping,
            "gulmi_toles": tole_mapping,
            "gulmi_streets": streets_mapping,
            "gulmi_landmarks": landmarks_mapping,
            "gulmi_persons": persons_mapping,
            "gulmi_addresses": addresses_mapping
        }
        
        for index_name, mapping in indices.items():
            try:
                if self.client.indices.exists(index=index_name):
                    self.client.indices.delete(index=index_name)
                    print(f"✓ Deleted existing index: {index_name}")
                
                self.client.indices.create(index=index_name, body=mapping)
                print(f"✓ Created index: {index_name}")
            except Exception as e:
                print(f"✗ Error creating {index_name}: {e}")
    
    def index_municipalities(self, dataset):
        """Index municipality data"""
        actions = []
        
        for mun in dataset['municipalities']:
            # Prepare suggest data
            suggest_input = [
                mun['name_en'],
                mun['name_en'].replace('Municipality', '').strip(),
                mun['name_en'].replace('Rural Municipality', '').strip(),
                mun['name_np']
            ]
            
            doc = {
                '_index': 'gulmi_municipalities',
                '_id': mun['id'],
                '_source': {
                    **mun,
                    'center_location': {
                        'lat': mun['center_lat'],
                        'lon': mun['center_lon']
                    },
                    'suggest': {
                        'input': suggest_input,
                        'weight': 10 if mun['type_code'] == 3 else 7
                    }
                }
            }
            actions.append(doc)
        
        success, failed = helpers.bulk(self.client, actions)
        print(f"✓ Indexed {success} municipalities, {failed} failed")
        return success
    
    def index_wards(self, dataset):
        """Index ward data"""
        actions = []
        
        for ward in dataset['wards']:
            suggest_input = [
                ward['name_en'],
                ward['name_local_en'],
                f"Ward {ward['ward_number']}",
                f"वडा {ward['ward_number']}"
            ]
            
            doc = {
                '_index': 'gulmi_wards',
                '_id': ward['id'],
                '_source': {
                    **ward,
                    'center_location': {
                        'lat': ward['center_lat'],
                        'lon': ward['center_lon']
                    },
                    'suggest': {
                        'input': suggest_input,
                        'weight': 7
                    }
                }
            }
            actions.append(doc)
        
        success, failed = helpers.bulk(self.client, actions)
        print(f"✓ Indexed {success} wards, {failed} failed")
        return success
    
    def index_toles(self, dataset):
        """Index tole data"""
        actions = []
        
        for tole in dataset['tole']:
            suggest_input = [
                tole['tole_name_en'],
                tole['tole_name_np'],
                *tole['landmarks_nearby']
            ]
            
            doc = {
                '_index': 'gulmi_toles',
                '_id': tole['id'],
                '_source': {
                    **tole,
                    'location': {
                        'lat': tole['latitude'],
                        'lon': tole['longitude']
                    },
                    'suggest': {
                        'input': suggest_input,
                        'weight': 5
                    }
                }
            }
            actions.append(doc)
        
        success, failed = helpers.bulk(self.client, actions)
        print(f"✓ Indexed {success} toles, {failed} failed")
        return success
    
    def index_persons(self, dataset):
        """Index person names"""
        actions = []
        
        for person in dataset['person_names']:
            suggest_input = [
                person['full_name'],
                person['first_name'],
                person['last_name'],
                person['full_name_np']
            ]
            
            doc = {
                '_index': 'gulmi_persons',
                '_id': person['id'],
                '_source': {
                    **person,
                    'suggest': {
                        'input': suggest_input,
                        'weight': person['popularity_score']
                    }
                }
            }
            actions.append(doc)
        
        success, failed = helpers.bulk(self.client, actions)
        print(f"✓ Indexed {success} persons, {failed} failed")
        return success
    
    def index_addresses(self, dataset):
        """Index complete addresses"""
        actions = []
        
        for address in dataset['address_mappings']:
            suggest_input = [
                address['full_address_en'],
                address['tole_name'],
                f"{address['tole_name']}, {address['municipality_name']}",
                address['full_address_np']
            ]
            
            doc = {
                '_index': 'gulmi_addresses',
                '_id': address['id'],
                '_source': {
                    **address,
                    'location': {
                        'lat': address['latitude'],
                        'lon': address['longitude']
                    },
                    'suggest': {
                        'input': suggest_input,
                        'weight': 8
                    }
                }
            }
            actions.append(doc)
        
        success, failed = helpers.bulk(self.client, actions)
        print(f"✓ Indexed {success} addresses, {failed} failed")
        return success
    
    def index_all_data(self, dataset):
        """Index all data to OpenSearch"""
        print("\n📤 Indexing data to OpenSearch...")
        
        self.index_municipalities(dataset)
        self.index_wards(dataset)
        self.index_toles(dataset)
        self.index_persons(dataset)
        self.index_addresses(dataset)
        
        print("\n✅ All data indexed successfully!")