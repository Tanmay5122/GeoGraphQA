from __future__ import annotations

"""
GeoGraphQA Pipeline
"""

import logging
from dataclasses import dataclass

from backend.models.article import Article
from backend.extraction.entity_extractor import EntityExtractor
from backend.extraction.entity_normalizer import EntityNormalizer
from backend.resolver.entity_resolver_v2 import EntityResolverV2
from backend.graph.graph_builder import GraphBuilder
from backend.graph.graph_store import GraphStore
from backend.graph.relation_extractor import RelationExtractor
from backend.graph.graph_models import GraphDocument

logger = logging.getLogger(__name__)

@dataclass(slots=True)
class PipelineResult:
    article: Article
    graph: GraphDocument

class GeoGraphPipeline:
    def __init__(self,
                 extractor: EntityExtractor|None=None,
                 normalizer: EntityNormalizer|None=None,
                 resolver: EntityResolverV2|None=None,
                 graph_builder: GraphBuilder|None=None,
                 relation_extractor: RelationExtractor|None=None,
                 graph_store: GraphStore|None=None):
        self.extractor=extractor or EntityExtractor()
        self.normalizer=normalizer or EntityNormalizer()
        self.resolver=resolver or EntityResolverV2()
        self.graph_builder=graph_builder or GraphBuilder()
        self.relation_extractor=relation_extractor or RelationExtractor()
        self.graph_store=graph_store or GraphStore()

    def process_article(self, *, page_id:int,title:str,url:str,summary:str,text:str,
                        categories:list[str]|None=None,links:list[str]|None=None,
                        persist:bool=True)->PipelineResult:
        article=Article(page_id=page_id,title=title,url=url,summary=summary,
                        text=text,categories=categories or [],links=links or [])
        extracted=self.extractor.extract(article)
        normalized=self.normalizer.normalize(extracted)
        resolved=self.resolver.resolve_many(normalized, article_text=article.text)
        graph=self.graph_builder.build(source_title=article.title, entities=resolved)
        for rel in self.relation_extractor.extract(text=article.text, entities=resolved):
            graph.add_relationship(rel)
        if persist:
            self.graph_store.save(graph)
        return PipelineResult(article=article, graph=graph)

    def load_graph(self,title:str)->GraphDocument:
        return self.graph_store.load(title)

    def list_graphs(self)->list[str]:
        return self.graph_store.list_documents()

    def delete_graph(self,title:str)->bool:
        return self.graph_store.delete(title)

    def graph_exists(self,title:str)->bool:
        return self.graph_store.exists(title)