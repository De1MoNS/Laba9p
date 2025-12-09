from models import Base, Category
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine('sqlite:///mars_explorer.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
s = Session()

s.add_all([
    Category(name="Строительство"),
    Category(name="Геология"),
    Category(name="IT"),
    Category(name="Биология")
])
s.commit()
s.close()