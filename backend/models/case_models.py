import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    documents = relationship("Document", back_populates="case", cascade="all, delete-orphan")

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id"), nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    doc_type = Column(String, default="fir")  # e.g., "fir"
    ocr_text = Column(Text, nullable=True)
    entities = Column(JSON, nullable=True)  # Store extracted entities and validation status
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    case = relationship("Case", back_populates="documents")

class CaseError(Base):
    __tablename__ = "case_errors"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id"), nullable=False)
    error_type = Column(String, nullable=False)  # SECTION_NOT_EXISTS, SECTION_REPEALED, SECTION_MISMATCH
    severity = Column(String, nullable=False)    # critical, warning, ok
    fir_value = Column(String, nullable=True)     # The BNS section, e.g., "999(2)"
    cs_value = Column(Text, nullable=True)        # Message / explanation
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
