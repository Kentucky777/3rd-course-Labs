from werkzeug.security import generate_password_hash

from app import app
from models import RgzAd, RgzUser, db


def init_database():
    with app.app_context():
        db.create_all()

        admin = RgzUser.query.filter_by(login='admin').first()
        if not admin:
            admin = RgzUser(
                login='admin',
                password=generate_password_hash('Admin123!'),
                name='Администратор',
                email='admin@board.local',
                avatar='avatars/avatar1.svg',
                about='Администратор доски объявлений',
                is_admin=True,
            )
            db.session.add(admin)
            db.session.commit()

        if RgzUser.query.count() <= 1 and RgzAd.query.count() == 0:
            sample_users = [
                RgzUser(
                    login='ivan_petrov',
                    password=generate_password_hash('User123!'),
                    name='Иван Петров',
                    email='ivan.petrov@example.com',
                    avatar='avatars/avatar1.svg',
                    about='Студент 3 курса, увлекаюсь Python и бэкенд-разработкой.',
                    is_admin=False,
                ),
                RgzUser(
                    login='elena_smirnova',
                    password=generate_password_hash('User123!'),
                    name='Елена Смирнова',
                    email='elena.smirnova@example.com',
                    avatar='avatars/avatar2.svg',
                    about='Помогаю с математикой и базами данных.',
                    is_admin=False,
                ),
                RgzUser(
                    login='alex_kuznetsov',
                    password=generate_password_hash('User123!'),
                    name='Алексей Кузнецов',
                    email='alex.kuznetsov@example.com',
                    avatar='avatars/avatar3.svg',
                    about='Люблю настольные игры и собирать компании на выходные.',
                    is_admin=False,
                ),
            ]
            db.session.add_all(sample_users)
            db.session.flush()

            sample_ads = [
                RgzAd(
                    user_id=sample_users[0].id,
                    title='Продам учебники по Python и Flask',
                    content='Две книги в хорошем состоянии, без пометок. Можно забрать около 5-го корпуса НГТУ.',
                ),
                RgzAd(
                    user_id=sample_users[1].id,
                    title='Репетиторство по SQL и PostgreSQL',
                    content='Помогу разобраться с нормализацией, JOIN и лабораторными работами. Занятия онлайн или в библиотеке.',
                ),
                RgzAd(
                    user_id=sample_users[0].id,
                    title='Продам недорогой ноутбук для учёбы',
                    content='Core i5, 16 ГБ ОЗУ, SSD 512 ГБ. Батарея держит около 4 часов, отлично подходит для кода и конспектов.',
                ),
                RgzAd(
                    user_id=sample_users[2].id,
                    title='Ищем соседа в комнату в общежитии',
                    content='Спокойная комната, чистоплотные соседи. Заселение возможно с начала следующего месяца.',
                ),
                RgzAd(
                    user_id=sample_users[2].id,
                    title='Вечер настольных игр в субботу',
                    content='Собираемся в 18:00, есть Каркассон, Колонизаторы и Бункер. Пишите на почту, чтобы записаться.',
                ),
            ]
            db.session.add_all(sample_ads)
            db.session.commit()

        print('База данных РГЗ успешно инициализирована.')
        print(f'Пользователей: {RgzUser.query.count()}, объявлений: {RgzAd.query.count()}')


if __name__ == '__main__':
    init_database()
