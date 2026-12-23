from flask import Blueprint, jsonify, render_template, request
from flask_login import current_user
from sqlalchemy import or_

from db import db
from db.models import garlands

lab9 = Blueprint('lab9', __name__)

ALLOWED_COLOR_SCHEMES = (
    'Тёплый белый',
    'Разноцветная',
    'Синий иней',
    'Золотое сияние',
)
MAX_BULBS = 36


def serialize_garland(garland):
    return {
        'id': garland.id,
        'login_id': garland.login_id,
        'author': garland.user.login if garland.user else '',
        'title': garland.title,
        'bulbs_count': garland.bulbs_count,
        'color_scheme': garland.color_scheme,
        'description': garland.description,
        'is_public': bool(garland.is_public),
        'is_owner': bool(
            current_user.is_authenticated and garland.login_id == current_user.id
        ),
    }


def validate_garland(data):
    errors = {}
    if not isinstance(data, dict):
        data = {}

    raw_title = data.get('title')
    title = raw_title.strip() if isinstance(raw_title, str) else ''
    if not title:
        errors['title'] = 'Укажите название гирлянды'
    elif len(title) > 80:
        errors['title'] = 'Название гирлянды не должно превышать 80 символов'

    raw_bulbs = data.get('bulbs_count')
    bulbs_count = None
    if isinstance(raw_bulbs, bool) or raw_bulbs is None:
        errors['bulbs_count'] = 'Количество лампочек должно быть целым числом'
    elif isinstance(raw_bulbs, int):
        bulbs_count = raw_bulbs
    elif isinstance(raw_bulbs, str):
        stripped_bulbs = raw_bulbs.strip()
        try:
            bulbs_count = int(stripped_bulbs)
        except ValueError:
            errors['bulbs_count'] = 'Количество лампочек должно быть целым числом'
    else:
        errors['bulbs_count'] = 'Количество лампочек должно быть целым числом'

    if bulbs_count is not None and (bulbs_count < 1 or bulbs_count > MAX_BULBS):
        errors['bulbs_count'] = (
            'Количество лампочек в одной гирлянде должно быть от 1 до 36'
        )

    raw_color = data.get('color_scheme')
    color_scheme = raw_color.strip() if isinstance(raw_color, str) else ''
    if not color_scheme or color_scheme not in ALLOWED_COLOR_SCHEMES:
        errors['color_scheme'] = 'Выберите корректную цветовую схему гирлянды'

    raw_description = data.get('description')
    description = raw_description.strip() if isinstance(raw_description, str) else ''
    if not description:
        errors['description'] = 'Заполните описание гирлянды'
    elif len(description) > 300:
        errors['description'] = 'Описание гирлянды не должно превышать 300 символов'

    is_public = True if 'is_public' not in data else bool(data.get('is_public'))

    cleaned = {
        'title': title,
        'bulbs_count': bulbs_count,
        'color_scheme': color_scheme,
        'description': description,
        'is_public': is_public,
    }
    return cleaned, errors


@lab9.route('/lab9/')
def lab():
    return render_template('lab9/lab9.html')


@lab9.route('/lab9/rest-api/garlands', methods=['GET'], strict_slashes=False)
def get_garlands():
    if current_user.is_authenticated:
        items = (
            garlands.query.filter(
                or_(
                    garlands.is_public == True,
                    garlands.login_id == current_user.id,
                )
            )
            .order_by(garlands.id.asc())
            .all()
        )
    else:
        items = (
            garlands.query.filter_by(is_public=True)
            .order_by(garlands.id.asc())
            .all()
        )
    return jsonify([serialize_garland(item) for item in items]), 200


@lab9.route('/lab9/rest-api/garlands/<int:garland_id>', methods=['GET'])
def get_garland(garland_id):
    garland = db.session.get(garlands, garland_id)
    if not garland:
        return jsonify({'error': 'Гирлянда не найдена'}), 404

    is_owner = current_user.is_authenticated and garland.login_id == current_user.id
    if not garland.is_public and not is_owner:
        return (
            jsonify({'error': 'Недостаточно прав для работы с чужой гирляндой'}),
            403,
        )

    return jsonify(serialize_garland(garland)), 200


@lab9.route('/lab9/rest-api/garlands', methods=['POST'], strict_slashes=False)
def create_garland():
    if not current_user.is_authenticated:
        return (
            jsonify({'error': 'Для выполнения действия необходимо авторизоваться'}),
            401,
        )

    data = request.get_json(silent=True)
    cleaned, errors = validate_garland(data)
    if errors:
        return jsonify({**errors, 'error': '; '.join(errors.values())}), 400

    new_garland = garlands(
        login_id=current_user.id,
        title=cleaned['title'],
        bulbs_count=cleaned['bulbs_count'],
        color_scheme=cleaned['color_scheme'],
        description=cleaned['description'],
        is_public=cleaned['is_public'],
    )
    db.session.add(new_garland)
    db.session.commit()
    return jsonify(serialize_garland(new_garland)), 201


@lab9.route('/lab9/rest-api/garlands/<int:garland_id>', methods=['PUT'])
def update_garland(garland_id):
    if not current_user.is_authenticated:
        return (
            jsonify({'error': 'Для выполнения действия необходимо авторизоваться'}),
            401,
        )

    garland = db.session.get(garlands, garland_id)
    if not garland:
        return jsonify({'error': 'Гирлянда не найдена'}), 404

    if garland.login_id != current_user.id:
        return (
            jsonify({'error': 'Недостаточно прав для работы с чужой гирляндой'}),
            403,
        )

    data = request.get_json(silent=True)
    cleaned, errors = validate_garland(data)
    if errors:
        return jsonify({**errors, 'error': '; '.join(errors.values())}), 400

    garland.title = cleaned['title']
    garland.bulbs_count = cleaned['bulbs_count']
    garland.color_scheme = cleaned['color_scheme']
    garland.description = cleaned['description']
    garland.is_public = cleaned['is_public']
    db.session.commit()
    return jsonify(serialize_garland(garland)), 200


@lab9.route('/lab9/rest-api/garlands/<int:garland_id>', methods=['DELETE'])
def delete_garland(garland_id):
    if not current_user.is_authenticated:
        return (
            jsonify({'error': 'Для выполнения действия необходимо авторизоваться'}),
            401,
        )

    garland = db.session.get(garlands, garland_id)
    if not garland:
        return jsonify({'error': 'Гирлянда не найдена'}), 404

    if garland.login_id != current_user.id:
        return (
            jsonify({'error': 'Недостаточно прав для работы с чужой гирляндой'}),
            403,
        )

    db.session.delete(garland)
    db.session.commit()
    return '', 204
