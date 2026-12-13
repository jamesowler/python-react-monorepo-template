from sqlalchemy.orm import Mapped, mapped_column

from custom_api.db.base import Base, TimestampMixin


class Item(TimestampMixin, Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
