from datetime import datetime
from flask import Blueprint, render_template, request, abort
import psycopg2
from psycopg2.extras import RealDictCursor

lab7 = Blueprint('lab7', __name__)


def db_connect():
    conn = psycopg2.connect(
        host='127.0.0.1',
        database='nikita_baykov_knowledge_base',
        user='nikita_baykov_knowledge_base',
        password='123'
    )
    cur = conn.cursor(cursor_factory=RealDictCursor)
    return conn, cur


def db_close(conn, cur):
    conn.commit()
    cur.close()
    conn.close()


def validate_film(film):
    errors = {}
    current_year = datetime.now().year

    title = film.get('title', '')
    title_ru = film.get('title_ru', '')
    description = film.get('description', '')

    if title_ru == '':
        errors['title_ru'] = 'Заполните русское название'

    if title == '' and title_ru == '':
        errors['title'] = 'Заполните оригинальное название'
    elif title == '' and title_ru != '':
        film['title'] = title_ru

    try:
        year = int(film.get('year', 0))
        if year < 1895 or year > current_year:
            errors['year'] = f'Год должен быть от 1895 до {current_year}'
        else:
            film['year'] = year
    except (ValueError, TypeError):
        errors['year'] = f'Год должен быть числом от 1895 до {current_year}'

    if description == '':
        errors['description'] = 'Заполните описание'
    elif len(description) > 2000:
        errors['description'] = 'Описание не должно превышать 2000 символов'

    return errors


@lab7.route('/lab7/')
def main():
    return render_template('lab7/index.html')


@lab7.route('/lab7/rest-api/films/', methods=['GET'])
def get_films():
    conn, cur = db_connect()
    cur.execute("SELECT id, title, title_ru, year, description FROM films ORDER BY id;")
    films = cur.fetchall()
    db_close(conn, cur)
    return films


@lab7.route('/lab7/rest-api/films/<int:id>', methods=['GET'])
def get_film(id):
    conn, cur = db_connect()
    cur.execute("SELECT id, title, title_ru, year, description FROM films WHERE id = %s;", (id,))
    film = cur.fetchone()
    db_close(conn, cur)

    if not film:
        abort(404)
    return film


@lab7.route('/lab7/rest-api/films/<int:id>', methods=['DELETE'])
def del_film(id):
    conn, cur = db_connect()
    cur.execute("DELETE FROM films WHERE id = %s;", (id,))
    deleted = cur.rowcount
    db_close(conn, cur)

    if deleted == 0:
        abort(404)
    return '', 204


@lab7.route('/lab7/rest-api/films/<int:id>', methods=['PUT'])
def put_film(id):
    film = request.get_json()
    errors = validate_film(film)
    if errors:
        return errors, 400

    conn, cur = db_connect()
    cur.execute(
        """
        UPDATE films
        SET title = %s, title_ru = %s, year = %s, description = %s
        WHERE id = %s
        RETURNING id, title, title_ru, year, description;
        """,
        (film['title'], film['title_ru'], film['year'], film['description'], id)
    )
    updated_film = cur.fetchone()
    db_close(conn, cur)

    if not updated_film:
        abort(404)
    return updated_film


@lab7.route('/lab7/rest-api/films/', methods=['POST'])
def add_film():
    film = request.get_json()
    errors = validate_film(film)
    if errors:
        return errors, 400

    conn, cur = db_connect()
    cur.execute(
        """
        INSERT INTO films (title, title_ru, year, description)
        VALUES (%s, %s, %s, %s)
        RETURNING id, title, title_ru, year, description;
        """,
        (film['title'], film['title_ru'], film['year'], film['description'])
    )
    new_film = cur.fetchone()
    db_close(conn, cur)
    return new_film, 201
