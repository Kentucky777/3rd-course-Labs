from flask import Blueprint, render_template, request, abort, redirect
from sqlalchemy import or_, and_
from werkzeug.security import check_password_hash, generate_password_hash
from db import db
from db.models import users, articles, Logs
from flask_login import login_user, login_required, current_user, logout_user

lab8 = Blueprint('lab8', __name__)


@lab8.route('/lab8/')
def lab():
    return render_template('lab8/lab8.html')


@lab8.route('/lab8/register/', methods = ['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('lab8/register.html')

    login_form = request.form.get('login')
    password_form = request.form.get('password')

    if not login_form:
        return render_template('lab8/register.html', error = 'Имя пользователя не должно быть пустым')

    if not password_form:
        return render_template('lab8/register.html', error = 'Пароль не должен быть пустым')

    login_exists = users.query.filter_by(login = login_form).first()
    if login_exists:
        return render_template('lab8/register.html', error = 'Такой пользователь уже существует')

    password_hash = generate_password_hash(password_form)
    new_user = users(login = login_form, password = password_hash)
    db.session.add(new_user)
    db.session.commit()

    login_user(new_user, remember = False)
    db.session.add(Logs(login = new_user.login, action = 'Вход (регистрация)'))
    db.session.commit()
    return redirect('/lab8/')


@lab8.route('/lab8/login', methods = ['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('lab8/login.html')

    login_form = request.form.get('login')
    password_form = request.form.get('password')
    remember = bool(request.form.get('remember'))

    if not login_form:
        return render_template('lab8/login.html', error = 'Имя пользователя не должно быть пустым')

    if not password_form:
        return render_template('lab8/login.html', error = 'Пароль не должен быть пустым')

    user = users.query.filter_by(login = login_form).first()

    if user and check_password_hash(user.password, password_form):
        login_user(user, remember = remember)
        db.session.add(Logs(login = user.login, action = 'Вход'))
        db.session.commit()
        return redirect('/lab8/')

    return render_template('lab8/login.html', error = 'Ошибка входа: логин и/или пароль неверны')


@lab8.route('/lab8/logout')
@login_required
def logout():
    db.session.add(Logs(login = current_user.login, action = 'Выход'))
    db.session.commit()
    logout_user()
    return redirect('/lab8/')


@lab8.route('/lab8/logs')
@login_required
def user_logs():
    history = (
        Logs.query
        .filter_by(login = current_user.login)
        .order_by(Logs.action_time.desc())
        .all()
    )
    return render_template('lab8/logs.html', logs = history)


@lab8.route('/lab8/articles')
@login_required
def article_list():
    user_articles = articles.query.filter_by(login_id = current_user.id).all()
    return render_template('lab8/articles.html', articles = user_articles)


@lab8.route('/lab8/public')
def public_articles():
    pub_articles = articles.query.filter_by(is_public = True).all()
    return render_template('lab8/public.html', articles = pub_articles)


@lab8.route('/lab8/search', methods = ['GET'])
def search_articles():
    query = request.args.get('q', '').strip()
    found_articles = []

    if query:
        if current_user.is_authenticated:
            visibility_filter = or_(
                articles.login_id == current_user.id,
                articles.is_public == True
            )
        else:
            visibility_filter = (articles.is_public == True)

        found_articles = articles.query.filter(
            and_(
                visibility_filter,
                or_(
                    articles.title.ilike(f'%{query}%'),
                    articles.article_text.ilike(f'%{query}%')
                )
            )
        ).all()

    return render_template('lab8/search.html', articles = found_articles, query = query)


@lab8.route('/lab8/create', methods = ['GET', 'POST'])
@login_required
def create_article():
    if request.method == 'GET':
        return render_template('lab8/create.html')

    title = request.form.get('title')
    article_text = request.form.get('article_text')
    is_public = bool(request.form.get('is_public'))
    is_favorite = bool(request.form.get('is_favorite'))

    if not title or not article_text:
        return render_template('lab8/create.html', error = 'Заполните заголовок и текст статьи')

    new_article = articles(
        login_id = current_user.id,
        title = title,
        article_text = article_text,
        is_public = is_public,
        is_favorite = is_favorite,
        likes = 0
    )
    db.session.add(new_article)
    db.session.commit()
    return redirect('/lab8/articles')


@lab8.route('/lab8/edit/<int:article_id>', methods = ['GET', 'POST'])
@login_required
def edit_article(article_id):
    article = articles.query.filter_by(id = article_id, login_id = current_user.id).first()
    if not article:
        abort(404)

    if request.method == 'GET':
        return render_template('lab8/edit.html', article = article)

    title = request.form.get('title')
    article_text = request.form.get('article_text')

    if not title or not article_text:
        return render_template('lab8/edit.html', article = article, error = 'Заполните заголовок и текст статьи')

    article.title = title
    article.article_text = article_text
    article.is_public = bool(request.form.get('is_public'))
    article.is_favorite = bool(request.form.get('is_favorite'))
    db.session.commit()
    return redirect('/lab8/articles')


@lab8.route('/lab8/delete/<int:article_id>', methods = ['POST'])
@login_required
def delete_article(article_id):
    article = articles.query.filter_by(id = article_id, login_id = current_user.id).first()
    if not article:
        abort(404)

    db.session.delete(article)
    db.session.commit()
    return redirect('/lab8/articles')
