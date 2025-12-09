from models import Base, User, Jobs, Department
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

engine = create_engine('sqlite:///mars_explorer.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
s = Session()

captain = User(
    surname='Scott',
    name='Ridley',
    age=21,
    position='captain',
    speciality='research engineer',
    address='module_1',
    email='scott_chief@mars.org',
    hashed_password='pbkdf2:sha256:150000$dummyhash'
)
s.add(captain)

colonists = [
    User(surname='Ivanov', name='Petr', age=25, position='engineer', speciality='mechanical engineer', address='module_1', email='ivanov@mars.org', hashed_password='p1'),
    User(surname='Sidorov', name='Alex', age=17, position='trainee', speciality='student', address='module_1', email='sidorov@mars.org', hashed_password='p2'),
    User(surname='Petrova', name='Anna', age=30, position='biologist', speciality='bio engineer', address='module_2', email='petrova@mars.org', hashed_password='p3'),
    User(surname='Kuznetsov', name='Dmitry', age=20, position='middle engineer', speciality='software', address='module_1', email='kuznetsov@mars.org', hashed_password='p4'),
    User(surname='Morozov', name='Vlad', age=22, position='chief geologist', speciality='geology', address='module_3', email='morozov@mars.org', hashed_password='p5'),
]
s.add_all(colonists)

job1 = Jobs(
    team_leader=1,
    job='Deployment of residential modules 1 and 2',
    work_size=15,
    collaborators='2,3',
    is_finished=False
)
s.add(job1)

dept = Department(
    title='Geological Survey',
    chief=5,
    members='1,2,3,4,5',
    email='geology@mars.org'
)
s.add(dept)

s.commit()
s.close()