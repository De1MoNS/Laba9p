from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import Base, User, Jobs, Department, Category, job_category
from sqlalchemy import create_engine, or_
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'mars_secret_key_2025'

engine = create_engine('sqlite:///mars_explorer.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def get_current_user():
    if 'user_id' in session:
        s = Session()
        user = s.query(User).filter(User.id == session['user_id']).first()
        s.close()
        return user
    return None

# маршруты
@app.route('/')
def index():
    user = get_current_user()
    s = Session()
    from sqlalchemy.orm import joinedload
    jobs = s.query(Jobs).options(
        joinedload(Jobs.team_leader_user),
        joinedload(Jobs.categories)
    ).all()

    categories_map = {}
    for job in jobs:
        names = [c.name for c in job.categories]
        categories_map[job.id] = ', '.join(names) if names else '—'

    s.close()
    return render_template('index.html', user=user, jobs=jobs, categories=categories_map)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        s = Session()
        user = s.query(User).filter(User.email == email).first()
        s.close()
        if user and check_password_hash(user.hashed_password, password):
            session['user_id'] = user.id
            return redirect('/')
        flash("Неверный email или пароль")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        s = Session()
        if s.query(User).filter(User.email == request.form['email']).first():
            flash("Пользователь с таким email уже существует")
            s.close()
            return render_template('register.html')
        user = User(
            surname=request.form['surname'],
            name=request.form['name'],
            age=int(request.form['age']),
            position=request.form['position'],
            speciality=request.form['speciality'],
            address=request.form['address'],
            email=request.form['email'],
            hashed_password=generate_password_hash(request.form['password'])
        )
        s.add(user)
        s.commit()
        s.close()
        return redirect('/login')
    return render_template('register.html')

# работы
@app.route('/add_job', methods=['GET', 'POST'])
def add_job():
    if not get_current_user():
        return redirect('/login')
    if request.method == 'POST':
        s = Session()
        job = Jobs(
            team_leader=get_current_user().id,
            job=request.form['job'],
            work_size=int(request.form['work_size']),
            collaborators=request.form.get('collaborators', ''),
            is_finished='is_finished' in request.form
        )
        s.add(job)
        s.flush()

        # привязка категорий
        cat_ids = request.form.getlist('categories')
        if cat_ids:
            s.execute(job_category.insert(), [
                {'job_id': job.id, 'category_id': int(cid)} for cid in cat_ids
            ])
        s.commit()
        s.close()
        return redirect('/')
    else:
        s = Session()
        categories = s.query(Category).all()
        s.close()
        return render_template('add_job.html', categories=categories)

@app.route('/edit_job/<int:job_id>', methods=['GET', 'POST'])
def edit_job(job_id):
    user = get_current_user()
    if not user:
        return redirect('/login')
    s = Session()
    job = s.query(Jobs).filter(Jobs.id == job_id).first()
    if not job or (job.team_leader != user.id and user.id != 1):
        s.close()
        return "Доступ запрещён", 403
    if request.method == 'POST':
        job.job = request.form['job']
        job.work_size = int(request.form['work_size'])
        job.collaborators = request.form.get('collaborators', '')
        job.is_finished = 'is_finished' in request.form

        # обновляет категории
        s.execute(job_category.delete().where(job_category.c.job_id == job_id))
        cat_ids = request.form.getlist('categories')
        if cat_ids:
            s.execute(job_category.insert(), [
                {'job_id': job_id, 'category_id': int(cid)} for cid in cat_ids
            ])
        s.commit()
        s.close()
        return redirect('/')
    else:
        all_cats = s.query(Category).all()
        job_cats = [c.id for c in job.categories]
        s.close()
        return render_template('edit_job.html', job=job, categories=all_cats, job_cats=job_cats)

@app.route('/delete_job/<int:job_id>')
def delete_job(job_id):
    user = get_current_user()
    if not user:
        return redirect('/login')
    s = Session()
    job = s.query(Jobs).filter(Jobs.id == job_id).first()
    if not job or (job.team_leader != user.id and user.id != 1):
        s.close()
        return "Доступ запрещён", 403
    s.execute(job_category.delete().where(job_category.c.job_id == job_id))
    s.delete(job)
    s.commit()
    s.close()
    return redirect('/')

# департаменты
@app.route('/departments')
def departments():
    user = get_current_user()
    s = Session()
    deps = s.query(Department).all()
    s.close()
    return render_template('departments.html', user=user, departments=deps)

@app.route('/add_department', methods=['GET', 'POST'])
def add_department():
    user = get_current_user()
    if not user:
        return redirect('/login')
    if request.method == 'POST':
        s = Session()
        d = Department(
            title=request.form['title'],
            chief=user.id,
            members=request.form['members'],
            email=request.form['email']
        )
        s.add(d)
        s.commit()
        s.close()
        return redirect('/departments')
    return render_template('add_department.html', user=user)

@app.route('/edit_department/<int:dept_id>', methods=['GET', 'POST'])
def edit_department(dept_id):
    if not get_current_user():
        return redirect('/login')
    s = Session()
    dept = s.query(Department).filter(Department.id == dept_id).first()
    if not dept or (dept.chief != get_current_user().id and get_current_user().id != 1):
        s.close()
        return "Доступ запрещён", 403
    if request.method == 'POST':
        dept.title = request.form['title']
        dept.members = request.form['members']
        dept.email = request.form['email']
        s.commit()
        s.close()
        return redirect('/departments')
    s.close()
    return render_template('edit_department.html', department=dept)

@app.route('/delete_department/<int:dept_id>')
def delete_department(dept_id):
    user = get_current_user()
    if not user:
        return redirect('/login')
    s = Session()
    dept = s.query(Department).filter(Department.id == dept_id).first()
    if not dept or (dept.chief != user.id and user.id != 1):
        s.close()
        return "Доступ запрещён", 403
    s.delete(dept)
    s.commit()
    s.close()
    return redirect('/departments')

if __name__ == '__main__':
    app.run(debug=True)