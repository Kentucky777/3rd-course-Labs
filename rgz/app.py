import re
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from werkzeug.security import check_password_hash, generate_password_hash

from models import RgzAd, RgzUser, db

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rgz-board-secret-key-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'postgresql://nikita_baykov_orm:123@127.0.0.1:5432/nikita_baykov_orm'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = 'Пожалуйста, войдите в систему для выполнения этого действия.'
login_manager.login_message_category = 'info'
login_manager.init_app(app)

BUILTIN_AVATARS = (
    'avatars/avatar1.svg',
    'avatars/avatar2.svg',
    'avatars/avatar3.svg',
)
LOGIN_PASSWORD_RE = re.compile(
    r'^[A-Za-z0-9!"#$%&\'()*+,\-./:;<=>?@\[\]\\^_`{|}~]+$'
)
EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$')


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(RgzUser, int(user_id))
    except (TypeError, ValueError):
        return None


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if not current_user.is_admin:
            return (
                render_template(
                    'error.html',
                    code=403,
                    message='Доступ разрешён только администратору сайта.',
                ),
                403,
            )
        return view_func(*args, **kwargs)

    return wrapped


def validate_login(value):
    if not value:
        return 'Введите логин.'
    if len(value) < 3 or len(value) > 50:
        return 'Логин должен быть длиной от 3 до 50 символов.'
    if not LOGIN_PASSWORD_RE.match(value):
        return 'Логин может содержать только латинские буквы, цифры и знаки препинания (без пробелов и кириллицы).'
    return None


def validate_password(value):
    if not value:
        return 'Введите пароль.'
    if len(value) < 4 or len(value) > 64:
        return 'Пароль должен быть длиной от 4 до 64 символов.'
    if not LOGIN_PASSWORD_RE.match(value):
        return 'Пароль может содержать только латинские буквы, цифры и знаки препинания (без пробелов и кириллицы).'
    return None


def validate_name(value):
    cleaned = (value or '').strip()
    if not cleaned:
        return 'Введите имя.'
    if len(cleaned) < 2 or len(cleaned) > 100:
        return 'Имя должно быть длиной от 2 до 100 символов.'
    return None


def validate_email(value):
    cleaned = (value or '').strip()
    if not cleaned:
        return 'Введите email.'
    if len(cleaned) > 120:
        return 'Email не должен превышать 120 символов.'
    if not EMAIL_RE.match(cleaned):
        return 'Введите корректный email (например, user@example.com).'
    return None


def validate_about(value):
    cleaned = (value or '').strip()
    if len(cleaned) > 500:
        return 'Поле «О себе» не должно превышать 500 символов.'
    return None


def validate_ad(title, content):
    errors = []
    clean_title = (title or '').strip()
    clean_content = (content or '').strip()

    if not clean_title:
        errors.append('Введите тему объявления.')
    elif len(clean_title) < 3 or len(clean_title) > 120:
        errors.append('Тема объявления должна быть длиной от 3 до 120 символов.')

    if not clean_content:
        errors.append('Введите текст объявления.')
    elif len(clean_content) < 5 or len(clean_content) > 2000:
        errors.append('Текст объявления должен быть длиной от 5 до 2000 символов.')

    return clean_title, clean_content, errors


@app.errorhandler(403)
def forbidden(_error):
    return (
        render_template(
            'error.html',
            code=403,
            message='Недостаточно прав для доступа к этой странице.',
        ),
        403,
    )


@app.errorhandler(404)
def not_found(_error):
    return (
        render_template(
            'error.html',
            code=404,
            message='Запрашиваемая страница не найдена.',
        ),
        404,
    )


@app.route('/')
def index():
    ads = RgzAd.query.order_by(RgzAd.created_at.desc(), RgzAd.id.desc()).all()
    return render_template('index.html', ads=ads)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    form_data = {
        'login': '',
        'name': '',
        'email': '',
        'about': '',
        'avatar_choice': BUILTIN_AVATARS[0],
    }

    if request.method == 'GET':
        return render_template(
            'register.html',
            form_data=form_data,
            builtin_avatars=BUILTIN_AVATARS,
            errors=[],
        )

    login_val = request.form.get('login', '')
    password_val = request.form.get('password', '')
    name_val = request.form.get('name', '').strip()
    email_val = request.form.get('email', '').strip()
    about_val = request.form.get('about', '').strip()
    avatar_choice = request.form.get('avatar_choice', BUILTIN_AVATARS[0])

    if avatar_choice not in BUILTIN_AVATARS:
        avatar_choice = BUILTIN_AVATARS[0]

    form_data = {
        'login': login_val,
        'name': name_val,
        'email': email_val,
        'about': about_val,
        'avatar_choice': avatar_choice,
    }

    errors = []
    for err in (
        validate_login(login_val),
        validate_password(password_val),
        validate_name(name_val),
        validate_email(email_val),
        validate_about(about_val),
    ):
        if err:
            errors.append(err)

    if login_val and RgzUser.query.filter_by(login=login_val).first():
        errors.append('Пользователь с таким логином уже существует.')
    if email_val and RgzUser.query.filter_by(email=email_val).first():
        errors.append('Пользователь с таким email уже существует.')

    avatar_path = avatar_choice

    if errors:
        return (
            render_template(
                'register.html',
                form_data=form_data,
                builtin_avatars=BUILTIN_AVATARS,
                errors=errors,
            ),
            400,
        )

    new_user = RgzUser(
        login=login_val,
        password=generate_password_hash(password_val),
        name=name_val,
        email=email_val,
        avatar=avatar_path,
        about=about_val,
        is_admin=False,
    )
    db.session.add(new_user)
    db.session.commit()

    login_user(new_user)
    flash('Регистрация прошла успешно! Добро пожаловать.', 'success')
    return redirect(url_for('index'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'GET':
        return render_template('login.html', login_val='', errors=[])

    login_val = request.form.get('login', '')
    password_val = request.form.get('password', '')

    errors = []
    login_err = validate_login(login_val)
    password_err = validate_password(password_val)
    if login_err:
        errors.append(login_err)
    if password_err:
        errors.append(password_err)

    if errors:
        return render_template('login.html', login_val=login_val, errors=errors), 400

    user = RgzUser.query.filter_by(login=login_val).first()
    if not user or not check_password_hash(user.password, password_val):
        return (
            render_template(
                'login.html',
                login_val=login_val,
                errors=['Неверный логин или пароль.'],
            ),
            401,
        )

    login_user(user)
    flash(f'Вы вошли как {user.name}.', 'success')
    return redirect(url_for('index'))


@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    flash('Вы вышли из аккаунта.', 'info')
    return redirect(url_for('index'))


@app.route('/profile')
@login_required
def profile():
    user_ads = (
        RgzAd.query.filter_by(user_id=current_user.id)
        .order_by(RgzAd.created_at.desc(), RgzAd.id.desc())
        .all()
    )
    return render_template('profile.html', user=current_user, ads=user_ads)


@app.route('/account/delete', methods=['POST'])
@login_required
def delete_own_account():
    if current_user.is_admin:
        flash('Нельзя удалить аккаунт администратора.', 'error')
        return redirect(url_for('profile'))

    user = db.session.get(RgzUser, current_user.id)
    logout_user()
    if user:
        db.session.delete(user)
        db.session.commit()

    flash('Ваш аккаунт и все ваши объявления удалены.', 'info')
    return redirect(url_for('index'))


@app.route('/posts/create', methods=['GET', 'POST'])
@login_required
def create_ad():
    if request.method == 'GET':
        return render_template(
            'ad_form.html',
            mode='create',
            title_val='',
            content_val='',
            errors=[],
        )

    title_val = request.form.get('title', '')
    content_val = request.form.get('content', '')
    clean_title, clean_content, errors = validate_ad(title_val, content_val)

    if errors:
        return (
            render_template(
                'ad_form.html',
                mode='create',
                title_val=title_val,
                content_val=content_val,
                errors=errors,
            ),
            400,
        )

    ad = RgzAd(
        user_id=current_user.id,
        title=clean_title,
        content=clean_content,
    )
    db.session.add(ad)
    db.session.commit()

    flash('Объявление опубликовано.', 'success')
    return redirect(url_for('index'))


@app.route('/posts/<int:ad_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_ad(ad_id):
    ad = db.session.get(RgzAd, ad_id)
    if not ad:
        return (
            render_template('error.html', code=404, message='Объявление не найдено.'),
            404,
        )

    if ad.user_id != current_user.id:
        return (
            render_template(
                'error.html',
                code=403,
                message='Можно редактировать только собственные объявления.',
            ),
            403,
        )

    if request.method == 'GET':
        return render_template(
            'ad_form.html',
            mode='edit',
            ad=ad,
            title_val=ad.title,
            content_val=ad.content,
            errors=[],
        )

    title_val = request.form.get('title', '')
    content_val = request.form.get('content', '')
    clean_title, clean_content, errors = validate_ad(title_val, content_val)

    if errors:
        return (
            render_template(
                'ad_form.html',
                mode='edit',
                ad=ad,
                title_val=title_val,
                content_val=content_val,
                errors=errors,
            ),
            400,
        )

    ad.title = clean_title
    ad.content = clean_content
    ad.updated_at = datetime.now()
    db.session.commit()

    flash('Объявление обновлено.', 'success')
    return redirect(url_for('index'))


@app.route('/posts/<int:ad_id>/delete', methods=['POST'])
@login_required
def delete_ad(ad_id):
    ad = db.session.get(RgzAd, ad_id)
    if not ad:
        return (
            render_template('error.html', code=404, message='Объявление не найдено.'),
            404,
        )

    if ad.user_id != current_user.id and not current_user.is_admin:
        return (
            render_template(
                'error.html',
                code=403,
                message='Недостаточно прав для удаления чужого объявления.',
            ),
            403,
        )

    db.session.delete(ad)
    db.session.commit()

    flash('Объявление удалено.', 'info')
    return redirect(request.referrer or url_for('index'))


@app.route('/admin/users')
@admin_required
def admin_users():
    all_users = RgzUser.query.order_by(RgzUser.id.asc()).all()
    return render_template('admin_users.html', users=all_users)


@app.route('/admin/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_required
def admin_edit_user(user_id):
    target_user = db.session.get(RgzUser, user_id)
    if not target_user:
        return (
            render_template('error.html', code=404, message='Пользователь не найден.'),
            404,
        )

    if request.method == 'GET':
        return render_template(
            'admin_edit_user.html',
            user=target_user,
            builtin_avatars=BUILTIN_AVATARS,
            errors=[],
        )

    login_val = request.form.get('login', '')
    name_val = request.form.get('name', '').strip()
    email_val = request.form.get('email', '').strip()
    about_val = request.form.get('about', '').strip()
    new_password = request.form.get('new_password', '')
    avatar_choice = request.form.get('avatar_choice', '')

    errors = []
    for err in (
        validate_login(login_val),
        validate_name(name_val),
        validate_email(email_val),
        validate_about(about_val),
    ):
        if err:
            errors.append(err)

    if new_password:
        pw_err = validate_password(new_password)
        if pw_err:
            errors.append(pw_err)

    existing_login = RgzUser.query.filter_by(login=login_val).first()
    if existing_login and existing_login.id != target_user.id:
        errors.append('Другой пользователь с таким логином уже существует.')

    existing_email = RgzUser.query.filter_by(email=email_val).first()
    if existing_email and existing_email.id != target_user.id:
        errors.append('Другой пользователь с таким email уже существует.')

    new_avatar = target_user.avatar
    if avatar_choice in BUILTIN_AVATARS:
        new_avatar = avatar_choice

    if errors:
        return (
            render_template(
                'admin_edit_user.html',
                user=target_user,
                builtin_avatars=BUILTIN_AVATARS,
                errors=errors,
            ),
            400,
        )

    target_user.login = login_val
    target_user.name = name_val
    target_user.email = email_val
    target_user.about = about_val
    target_user.avatar = new_avatar
    if new_password:
        target_user.password = generate_password_hash(new_password)

    db.session.commit()
    flash(f'Учётная запись «{target_user.login}» обновлена.', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    target_user = db.session.get(RgzUser, user_id)
    if not target_user:
        return (
            render_template('error.html', code=404, message='Пользователь не найден.'),
            404,
        )

    if target_user.id == current_user.id:
        flash('Нельзя удалить собственную учётную запись администратора.', 'error')
        return redirect(url_for('admin_users'))

    deleted_login = target_user.login
    db.session.delete(target_user)
    db.session.commit()

    flash(f'Пользователь «{deleted_login}» и его объявления удалены.', 'info')
    return redirect(url_for('admin_users'))


if __name__ == '__main__':
    app.run(debug=True, port=5001)
