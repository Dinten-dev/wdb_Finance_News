"""Optional SQLAlchemy models for environments where SQLAlchemy is installed.

The pipeline runs with sqlite3 by default for offline compatibility.
"""

from __future__ import annotations

from typing import Any

SQLALCHEMY_AVAILABLE = False
Base: Any = object
Article: Any = None
Mention: Any = None
Sentiment: Any = None

try:
    from sqlalchemy import Float, ForeignKey, Integer, String, Text
    from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

    SQLALCHEMY_AVAILABLE = True

    class Base(DeclarativeBase):
        pass

    class Article(Base):
        __tablename__ = "articles"

        id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
        source: Mapped[str] = mapped_column(String(255), nullable=False)
        source_type: Mapped[str] = mapped_column(String(255), nullable=False)
        url: Mapped[str] = mapped_column(Text, nullable=False)
        url_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
        title: Mapped[str] = mapped_column(Text, nullable=False)
        body: Mapped[str] = mapped_column(Text, nullable=False)
        published_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
        created_at: Mapped[str] = mapped_column(String(64), nullable=False)

    class Mention(Base):
        __tablename__ = "mentions"

        id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
        article_id: Mapped[int] = mapped_column(ForeignKey("articles.id"), nullable=False)
        ticker: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
        confidence: Mapped[float] = mapped_column(Float, nullable=False)
        method: Mapped[str] = mapped_column(String(64), nullable=False)

    class Sentiment(Base):
        __tablename__ = "sentiments"

        id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
        article_id: Mapped[int] = mapped_column(ForeignKey("articles.id"), nullable=False)
        ticker: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
        model: Mapped[str] = mapped_column(String(64), nullable=False)
        score: Mapped[float] = mapped_column(Float, nullable=False)
        label: Mapped[str] = mapped_column(String(32), nullable=False)
        confidence: Mapped[float] = mapped_column(Float, nullable=False)
        created_at: Mapped[str] = mapped_column(String(64), nullable=False)

except Exception:
    pass
