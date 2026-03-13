import re
import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


class SearchMode(Enum):
    KEYWORD = "keyword"
    SEMANTIC = "semantic"
    SIMILARITY = "similarity"
    ADVANCED = "advanced"


class FilterOperator(Enum):
    EQUALS = "equals"
    CONTAINS = "contains"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    IN_RANGE = "in_range"
    IN_LIST = "in_list"
    NOT_IN = "not_in"


@dataclass
class SearchFilter:
    field_name: str
    operator: FilterOperator
    value: str = None
    min_value: float = None
    max_value: float = None
    value_list: list = field(default_factory=list)


@dataclass
class SearchResult:
    item_id: str
    score: float
    matched_fields: list = field(default_factory=list)
    highlight_text: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class SearchQuery:
    query_text: str
    mode: SearchMode = SearchMode.KEYWORD
    filters: list = field(default_factory=list)
    sort_by: str = "relevance"
    sort_order: str = "desc"
    limit: int = 50
    offset: int = 0


class SearchIndex:
    def __init__(self):
        self.documents = {}
        self.inverted_index = {}
        self.document_vectors = {}
        self.vocabulary = set()

    def add_document(self, doc_id: str, text: str, metadata: dict = None):
        self.documents[doc_id] = {
            "text": text,
            "metadata": metadata or {}
        }
        
        words = self._tokenize(text)
        for word in words:
            if word not in self.inverted_index:
                self.inverted_index[word] = set()
            self.inverted_index[word].add(doc_id)
            self.vocabulary.add(word)
        
        self._compute_document_vector(doc_id, words)

    def remove_document(self, doc_id: str):
        if doc_id in self.documents:
            words = self._tokenize(self.documents[doc_id]["text"])
            for word in words:
                if word in self.inverted_index:
                    self.inverted_index[word].discard(doc_id)
                    if not self.inverted_index[word]:
                        del self.inverted_index[word]
            
            del self.documents[doc_id]
            if doc_id in self.document_vectors:
                del self.document_vectors[doc_id]

    def _tokenize(self, text: str) -> list:
        text = text.lower()
        words = re.findall(r'[\w\u4e00-\u9fff]+', text)
        return [w for w in words if len(w) > 0]

    def _compute_document_vector(self, doc_id: str, words: list):
        vector = {}
        total_words = len(words)
        
        for word in words:
            tf = words.count(word) / total_words
            df = len(self.inverted_index.get(word, set()))
            idf = math.log(len(self.documents) / (df + 1)) if df > 0 else 0
            vector[word] = tf * idf
        
        self.document_vectors[doc_id] = vector

    def _compute_query_vector(self, query_words: list) -> dict:
        vector = {}
        total_words = len(query_words)
        
        for word in query_words:
            tf = query_words.count(word) / total_words
            df = len(self.inverted_index.get(word, set()))
            idf = math.log(len(self.documents) / (df + 1)) if df > 0 else 0
            vector[word] = tf * idf
        
        return vector

    def _cosine_similarity(self, vec1: dict, vec2: dict) -> float:
        intersection = set(vec1.keys()) & set(vec2.keys())
        numerator = sum([vec1[x] * vec2[x] for x in intersection])
        
        sum1 = sum([vec1[x]**2 for x in vec1.keys()])
        sum2 = sum([vec2[x]**2 for x in vec2.keys()])
        denominator = math.sqrt(sum1) * math.sqrt(sum2)
        
        return numerator / denominator if denominator > 0 else 0


class SearchEngine:
    def __init__(self):
        self.index = SearchIndex()
        self.custom_scorers = {}

    def index_item(self, item_id: str, searchable_text: str, metadata: dict = None):
        self.index.add_document(item_id, searchable_text, metadata)

    def remove_item(self, item_id: str):
        self.index.remove_document(item_id)

    def search(self, query: SearchQuery) -> list:
        if query.mode == SearchMode.KEYWORD:
            return self._keyword_search(query)
        elif query.mode == SearchMode.SEMANTIC:
            return self._semantic_search(query)
        elif query.mode == SearchMode.SIMILARITY:
            return self._similarity_search(query)
        elif query.mode == SearchMode.ADVANCED:
            return self._advanced_search(query)
        else:
            return []

    def _keyword_search(self, query: SearchQuery) -> list:
        query_words = self.index._tokenize(query.query_text)
        
        if not query_words:
            return []
        
        candidate_docs = set()
        for word in query_words:
            if word in self.index.inverted_index:
                candidate_docs.update(self.index.inverted_index[word])
        
        results = []
        for doc_id in candidate_docs:
            doc = self.index.documents[doc_id]
            score = self._compute_keyword_score(query_words, doc["text"])
            
            if self._apply_filters(doc["metadata"], query.filters):
                result = SearchResult(
                    item_id=doc_id,
                    score=score,
                    matched_fields=self._find_matched_fields(query_words, doc["text"]),
                    highlight_text=self._highlight_text(query_words, doc["text"]),
                    metadata=doc["metadata"]
                )
                results.append(result)
        
        results.sort(key=lambda x: x.score, reverse=(query.sort_order == "desc"))
        return results[query.offset:query.offset + query.limit]

    def _semantic_search(self, query: SearchQuery) -> list:
        query_words = self.index._tokenize(query.query_text)
        query_vector = self.index._compute_query_vector(query_words)
        
        results = []
        for doc_id, doc_vector in self.index.document_vectors.items():
            doc = self.index.documents[doc_id]
            score = self.index._cosine_similarity(query_vector, doc_vector)
            
            if score > 0 and self._apply_filters(doc["metadata"], query.filters):
                result = SearchResult(
                    item_id=doc_id,
                    score=score,
                    matched_fields=self._find_matched_fields(query_words, doc["text"]),
                    highlight_text=self._highlight_text(query_words, doc["text"]),
                    metadata=doc["metadata"]
                )
                results.append(result)
        
        results.sort(key=lambda x: x.score, reverse=(query.sort_order == "desc"))
        return results[query.offset:query.offset + query.limit]

    def _similarity_search(self, query: SearchQuery) -> list:
        target_id = query.query_text
        
        if target_id not in self.index.document_vectors:
            return []
        
        target_vector = self.index.document_vectors[target_id]
        target_doc = self.index.documents[target_id]
        
        results = []
        for doc_id, doc_vector in self.index.document_vectors.items():
            if doc_id == target_id:
                continue
            
            doc = self.index.documents[doc_id]
            score = self.index._cosine_similarity(target_vector, doc_vector)
            
            if score > 0 and self._apply_filters(doc["metadata"], query.filters):
                result = SearchResult(
                    item_id=doc_id,
                    score=score,
                    matched_fields=[],
                    highlight_text="",
                    metadata=doc["metadata"]
                )
                results.append(result)
        
        results.sort(key=lambda x: x.score, reverse=(query.sort_order == "desc"))
        return results[query.offset:query.offset + query.limit]

    def _advanced_search(self, query: SearchQuery) -> list:
        keyword_results = self._keyword_search(query)
        semantic_results = self._semantic_search(query)
        
        combined = {}
        for result in keyword_results:
            combined[result.item_id] = result
            combined[result.item_id].score *= 0.6
        
        for result in semantic_results:
            if result.item_id in combined:
                combined[result.item_id].score += result.score * 0.4
            else:
                result.score *= 0.4
                combined[result.item_id] = result
        
        results = list(combined.values())
        results.sort(key=lambda x: x.score, reverse=(query.sort_order == "desc"))
        return results[query.offset:query.offset + query.limit]

    def _compute_keyword_score(self, query_words: list, doc_text: str) -> float:
        doc_words = self.index._tokenize(doc_text)
        matches = sum(1 for word in query_words if word in doc_words)
        return matches / len(query_words) if query_words else 0

    def _find_matched_fields(self, query_words: list, text: str) -> list:
        matched = []
        text_lower = text.lower()
        for word in query_words:
            if word in text_lower:
                matched.append(word)
        return matched

    def _highlight_text(self, query_words: list, text: str, max_length: int = 200) -> str:
        words = self.index._tokenize(text)
        highlighted = []
        
        for word in words[:50]:
            if word.lower() in [w.lower() for w in query_words]:
                highlighted.append(f"**{word}**")
            else:
                highlighted.append(word)
        
        result = " ".join(highlighted)
        if len(result) > max_length:
            result = result[:max_length] + "..."
        
        return result

    def _apply_filters(self, metadata: dict, filters: list) -> bool:
        for filter_obj in filters:
            field_value = metadata.get(filter_obj.field_name)
            
            if filter_obj.operator == FilterOperator.EQUALS:
                if str(field_value) != str(filter_obj.value):
                    return False
            
            elif filter_obj.operator == FilterOperator.CONTAINS:
                if filter_obj.value not in str(field_value):
                    return False
            
            elif filter_obj.operator == FilterOperator.GREATER_THAN:
                try:
                    if float(field_value) <= float(filter_obj.value):
                        return False
                except:
                    return False
            
            elif filter_obj.operator == FilterOperator.LESS_THAN:
                try:
                    if float(field_value) >= float(filter_obj.value):
                        return False
                except:
                    return False
            
            elif filter_obj.operator == FilterOperator.IN_RANGE:
                try:
                    val = float(field_value)
                    if val < filter_obj.min_value or val > filter_obj.max_value:
                        return False
                except:
                    return False
            
            elif filter_obj.operator == FilterOperator.IN_LIST:
                if str(field_value) not in [str(v) for v in filter_obj.value_list]:
                    return False
            
            elif filter_obj.operator == FilterOperator.NOT_IN:
                if str(field_value) in [str(v) for v in filter_obj.value_list]:
                    return False
        
        return True

    def register_scorer(self, name: str, scorer_func: Callable):
        self.custom_scorers[name] = scorer_func

    def get_search_statistics(self) -> dict:
        return {
            "total_documents": len(self.index.documents),
            "vocabulary_size": len(self.index.vocabulary),
            "custom_scorers": list(self.custom_scorers.keys())
        }

    def clear_index(self):
        self.index = SearchIndex()
        self.custom_scorers = {}
