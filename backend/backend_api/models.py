from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional


class Colour(BaseModel):
    name: str
    hex: Optional[str] = None


class Price(BaseModel):
    currency: str
    amount: float
    sale_amount: Optional[float] = None


class Product(BaseModel):
    id: str
    brand: str
    product_name: str
    garment_type: str
    garment_subtype: Optional[str] = None
    gender: str
    material: str
    available_sizes: List[str]
    available_colours: List[Colour]
    price: Price
    product_url: HttpUrl
    image_url: HttpUrl
    retailer: str
    match_score: float = Field(ge=0.0, le=1.0)
    match_reasons: List[str]


class QuerySummary(BaseModel):
    garment_type: str
    garment_subtype: Optional[str] = None
    gender: Optional[str] = None
    size: Optional[str] = None
    detected_style_tags: List[str]
    detected_colours: List[str]


class SearchResponse(BaseModel):
    query_summary: QuerySummary
    results: List[Product]
    total_results: int