from opensearchpy import OpenSearch

class GulmiQueryService:
    """Query service for autocomplete across all fields"""
    
    def __init__(self, host='localhost', port=9200):
        self.client = OpenSearch(
            hosts=[{'host': host, 'port': port}],
            http_compress=True,
            use_ssl=False,
            verify_certs=False
        )
    
    def autocomplete_municipality(self, query, size=10, fuzzy=True):
        """Autocomplete for municipality field"""
        body = {
            "size": size,
            "_source": ["id", "name_en", "name_np", "type", "population", "center_location"],
            "query": {
                "bool": {
                    "should": [
                        # Exact match (highest boost)
                        {"term": {"name_en.keyword": {"value": query, "boost": 5}}},
                        # Completion suggester
                        {"match": {"name_en.autocomplete": {"query": query, "boost": 3}}},
                        # Fuzzy match for typos
                        {
                            "match": {
                                "name_en.fuzzy": {
                                    "query": query,
                                    "fuzziness": "AUTO",
                                    "boost": 2
                                }
                            }
                        },
                        # Nepali name match
                        {"match": {"name_np": {"query": query, "boost": 4}}}
                    ]
                }
            },
            "suggest": {
                "municipality-suggest": {
                    "prefix": query,
                    "completion": {
                        "field": "suggest",
                        "size": size,
                        "fuzzy": {
                            "fuzziness": 2 if fuzzy else 0
                        }
                    }
                }
            }
        }
        
        response = self.client.search(index="gulmi_municipalities", body=body)
        return self._extract_suggestions(response, "municipality")
    
    def autocomplete_ward(self, query, municipality_id=None, size=10):
        """Autocomplete for ward field with context"""
        body = {
            "size": size,
            "_source": ["id", "ward_number", "name_en", "name_local_en", "name_np", "population"],
            "query": {
                "bool": {
                    "must": [],
                    "should": [
                        {"match": {"name_en.autocomplete": {"query": query, "boost": 3}}},
                        {"match": {"name_local_en": {"query": query, "boost": 2}}},
                        {"term": {"ward_number": {"value": query, "boost": 4}}} if query.isdigit() else {}
                    ]
                }
            }
        }
        
        # Add context filter
        if municipality_id:
            body["query"]["bool"]["must"].append(
                {"term": {"municipality_id": municipality_id}}
            )
        
        # Remove empty should clauses
        body["query"]["bool"]["should"] = [s for s in body["query"]["bool"]["should"] if s]
        
        response = self.client.search(index="gulmi_wards", body=body)
        return self._extract_suggestions(response, "ward")
    
    def autocomplete_tole(self, query, ward_id=None, municipality_id=None, size=10):
        """Autocomplete for tole field with context"""
        body = {
            "size": size,
            "_source": ["id", "tole_name_en", "tole_name_np", "tole_type", "postal_code", "landmarks_nearby"],
            "query": {
                "bool": {
                    "must": [],
                    "should": [
                        {"match": {"tole_name_en.autocomplete": {"query": query, "boost": 4}}},
                        {"match": {"tole_name_np": {"query": query, "boost": 3}}},
                        {"terms": {"landmarks_nearby": [query]}}  # Match nearby landmarks
                    ]
                }
            }
        }
        
        # Add context filters
        if ward_id:
            body["query"]["bool"]["must"].append({"term": {"ward_id": ward_id}})
        
        response = self.client.search(index="gulmi_toles", body=body)
        return self._extract_suggestions(response, "tole")
    
    def autocomplete_person(self, query, gender=None, size=10):
        """Autocomplete for person names"""
        body = {
            "size": size,
            "_source": ["id", "full_name", "full_name_np", "gender", "name_frequency"],
            "query": {
                "bool": {
                    "must": [],
                    "should": [
                        {"match": {"full_name.autocomplete": {"query": query, "boost": 5}}},
                        {"match": {"first_name": {"query": query, "boost": 3}}},
                        {"match": {"last_name": {"query": query, "boost": 3}}},
                        {"match": {"full_name_np": {"query": query, "boost": 4}}}
                    ]
                }
            },
            "suggest": {
                "person-suggest": {
                    "prefix": query,
                    "completion": {
                        "field": "suggest",
                        "size": size,
                        "fuzzy": {"fuzziness": 2}
                    }
                }
            }
        }
        
        if gender:
            body["query"]["bool"]["must"].append({"term": {"gender": gender}})
        
        response = self.client.search(index="gulmi_persons", body=body)
        return self._extract_suggestions(response, "person")
    
    def autocomplete_address(self, query, field_type="full", size=10):
        """Autocomplete for complete address"""
        body = {
            "size": size,
            "_source": ["id", "full_address_en", "full_address_np", "municipality_name", "tole_name", "postal_code"],
            "query": {
                "bool": {
                    "should": [
                        {"match": {"full_address_en.autocomplete": {"query": query, "boost": 5}}},
                        {"match": {"tole_name": {"query": query, "boost": 4}}},
                        {"match": {"municipality_name": {"query": query, "boost": 3}}},
                        {"match": {"full_address_np": {"query": query, "boost": 4}}}
                    ]
                }
            },
            "suggest": {
                "address-suggest": {
                    "prefix": query,
                    "completion": {
                        "field": "suggest",
                        "size": size,
                        "fuzzy": {"fuzziness": 2}
                    }
                }
            }
        }
        
        response = self.client.search(index="gulmi_addresses", body=body)
        return self._extract_suggestions(response, "address")
    
    def search_by_typo(self, query, field="municipality"):
        """Handle common typos like 'muskot' -> 'Musikot'"""
        
        # First try with fuzzy search
        if field == "municipality":
            results = self.autocomplete_municipality(query, fuzzy=True, size=5)
            if not results:
                # If no results, try with wildcard
                body = {
                    "size": 5,
                    "query": {
                        "wildcard": {
                            "name_en": f"*{query.lower()}*"
                        }
                    }
                }
                response = self.client.search(index="gulmi_municipalities", body=body)
                results = self._extract_suggestions(response, "municipality")
        elif field == "tole":
            results = self.autocomplete_tole(query, size=5)
            if not results:
                body = {
                    "size": 5,
                    "query": {
                        "wildcard": {
                            "tole_name_en": f"*{query.lower()}*"
                        }
                    }
                }
                response = self.client.search(index="gulmi_toles", body=body)
                results = self._extract_suggestions(response, "tole")
        
        return results
    
    def _extract_suggestions(self, response, field_type):
        """Extract and format suggestions from response"""
        suggestions = []
        
        # Get completion suggestions
        if 'suggest' in response:
            for suggest_field in response['suggest']:
                for option in response['suggest'][suggest_field][0]['options']:
                    suggestions.append({
                        'text': option['text'],
                        'score': option['_score'],
                        'source': option['_source']
                    })
        
        # Get query hits
        for hit in response['hits']['hits']:
            if not any(s['source'].get('id') == hit['_source'].get('id') for s in suggestions):
                suggestions.append({
                    'text': self._get_display_text(hit['_source'], field_type),
                    'score': hit['_score'],
                    'source': hit['_source']
                })
        
        return sorted(suggestions, key=lambda x: x['score'], reverse=True)
    
    def _get_display_text(self, source, field_type):
        """Get appropriate display text based on field type"""
        if field_type == "municipality":
            return f"{source.get('name_en', '')} ({source.get('type', '')})"
        elif field_type == "ward":
            return f"Ward {source.get('ward_number', '')} - {source.get('name_local_en', '')}"
        elif field_type == "tole":
            return source.get('tole_name_en', '')
        elif field_type == "person":
            return f"{source.get('full_name', '')} ({source.get('gender', '')})"
        elif field_type == "address":
            return source.get('full_address_en', '')
        return ""
    
    def multi_field_search(self, query, fields=None, size=20):
        """Search across multiple fields simultaneously"""
        if fields is None:
            fields = ["municipality", "ward", "tole", "person", "address"]
        
        results = {}
        
        if "municipality" in fields:
            results["municipalities"] = self.autocomplete_municipality(query, size=5)
        
        if "ward" in fields:
            results["wards"] = self.autocomplete_ward(query, size=5)
        
        if "tole" in fields:
            results["toles"] = self.autocomplete_tole(query, size=5)
        
        if "person" in fields:
            results["persons"] = self.autocomplete_person(query, size=5)
        
        if "address" in fields:
            results["addresses"] = self.autocomplete_address(query, size=5)
        
        return results
    
    def get_hierarchical_suggestions(self, municipality_query=None, ward_query=None, tole_query=None):
        """Get suggestions with hierarchical context"""
        results = {}
        
        # Step 1: Get municipality suggestions
        if municipality_query:
            municipalities = self.autocomplete_municipality(municipality_query, size=3)
            results['municipalities'] = municipalities
            
            # Step 2: If municipality selected, get wards within that municipality
            if municipalities and ward_query:
                selected_mun_id = municipalities[0]['source'].get('id')
                results['wards'] = self.autocomplete_ward(ward_query, municipality_id=selected_mun_id, size=5)
                
                # Step 3: If ward selected, get toles within that ward
                if results.get('wards') and tole_query:
                    selected_ward_id = results['wards'][0]['source'].get('id')
                    results['toles'] = self.autocomplete_tole(tole_query, ward_id=selected_ward_id, size=5)
        
        return results