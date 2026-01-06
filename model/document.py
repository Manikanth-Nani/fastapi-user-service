from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlmodel import SQLModel, Field, Index, Column, Computed
from model.base import AuditBase

class Document(AuditBase,SQLModel, table=True):
    """
    Document model representing a document in the database.

    Attributes:
            id (str): unique id.
            file_name (str): The name of document.
            content (str): Text.
            embedding (str): Vector representation of content.
    """

    __tablename__ = "document_embeddings"

    id: int = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    file_name: str
    content: str

    # Vector embedding (pgvector)
    embedding: list[float] = Field(
        sa_column=Column(Vector(1536))
    )

    # full-text search
    search_vector: str = Field(
        sa_column=Column(
            TSVECTOR,
            Computed(
                "to_tsvector('english', coalesce(content, ''))",
                persisted=True
            )
        )
    )

    __table_args__ = (
        Index(
            "ix_document_embedding_ivfflat",
            "embedding",
            postgresql_using="ivfflat",
            postgresql_with={"lists": 100},
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),

        Index(
            "ix_document_search_vector",
            "search_vector",
            postgresql_using="gin",
        ),

        Index(
            "ix_document_user_id_id",
            "user_id",
            "id"
        ),
    )