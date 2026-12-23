const COLOR_SWATCH_CLASSES = {
    'Тёплый белый': 'swatch-warm',
    'Разноцветная': 'swatch-multi',
    'Синий иней': 'swatch-blue',
    'Золотое сияние': 'swatch-gold',
};

let allGarlands = [];

function clearErrors() {
    const ids = [
        'title-error',
        'bulbs_count-error',
        'color_scheme-error',
        'description-error',
        'general-error',
    ];
    for (const id of ids) {
        const el = document.getElementById(id);
        if (el) {
            el.innerText = '';
        }
    }
}

function showPageError(message) {
    const el = document.getElementById('page-error');
    if (el) {
        el.innerText = message;
        el.hidden = false;
    }
}

function clearPageError() {
    const el = document.getElementById('page-error');
    if (el) {
        el.innerText = '';
        el.hidden = true;
    }
}

function showModal() {
    clearErrors();
    const overlay = document.getElementById('garland-modal-overlay');
    if (overlay) {
        overlay.hidden = false;
    }
}

function hideModal() {
    const overlay = document.getElementById('garland-modal-overlay');
    if (overlay) {
        overlay.hidden = true;
    }
}

function renderGarlandTable() {
    const colorFilterEl = document.getElementById('filter-color');
    const visibilityFilterEl = document.getElementById('filter-visibility');
    const selectedColor = colorFilterEl ? colorFilterEl.value : '';
    const selectedVisibility = visibilityFilterEl ? visibilityFilterEl.value : 'all';

    const filtered = allGarlands.filter(function (garland) {
        if (selectedColor && garland.color_scheme !== selectedColor) {
            return false;
        }
        if (selectedVisibility === 'public' && !garland.is_public) {
            return false;
        }
        if (selectedVisibility === 'mine' && !garland.is_owner) {
            return false;
        }
        return true;
    });

    const tbody = document.getElementById('garland-list');
    tbody.innerHTML = '';

    let totalBulbs = 0;

    if (filtered.length === 0) {
        const tr = document.createElement('tr');
        const td = document.createElement('td');
        td.colSpan = 7;
        td.className = 'empty-row';
        td.textContent = allGarlands.length === 0
            ? 'Гирлянды пока не добавлены.'
            : 'По выбранным фильтрам гирлянды не найдены.';
        tr.appendChild(td);
        tbody.appendChild(tr);
    } else {
        for (const garland of filtered) {
            totalBulbs += Number(garland.bulbs_count) || 0;

            const tr = document.createElement('tr');

            const tdTitle = document.createElement('td');
            tdTitle.className = 'cell-title';
            tdTitle.textContent = garland.title;

            const tdBulbs = document.createElement('td');
            tdBulbs.className = 'cell-center';
            tdBulbs.textContent = String(garland.bulbs_count);

            const tdColor = document.createElement('td');
            const colorWrap = document.createElement('span');
            colorWrap.className = 'color-cell';
            const dot = document.createElement('span');
            dot.className = 'color-dot ' + (COLOR_SWATCH_CLASSES[garland.color_scheme] || '');
            const colorLabel = document.createElement('span');
            colorLabel.textContent = garland.color_scheme;
            colorWrap.appendChild(dot);
            colorWrap.appendChild(colorLabel);
            tdColor.appendChild(colorWrap);

            const tdDesc = document.createElement('td');
            tdDesc.className = 'cell-desc';
            tdDesc.textContent = garland.description;

            const tdAuthor = document.createElement('td');
            tdAuthor.textContent = garland.author;

            const tdVisibility = document.createElement('td');
            tdVisibility.className = 'cell-center';
            const badge = document.createElement('span');
            badge.className = 'badge ' + (garland.is_public ? 'badge-public' : 'badge-private');
            badge.textContent = garland.is_public ? 'Публичная' : 'Личная';
            tdVisibility.appendChild(badge);

            const tdActions = document.createElement('td');
            tdActions.className = 'cell-actions';
            if (garland.is_owner) {
                const editBtn = document.createElement('button');
                editBtn.type = 'button';
                editBtn.className = 'btn btn-small btn-edit';
                editBtn.textContent = 'Редактировать';
                editBtn.onclick = function () {
                    editGarland(garland.id);
                };

                const delBtn = document.createElement('button');
                delBtn.type = 'button';
                delBtn.className = 'btn btn-small btn-delete';
                delBtn.textContent = 'Удалить';
                delBtn.onclick = function () {
                    deleteGarland(garland.id, garland.title);
                };

                tdActions.appendChild(editBtn);
                tdActions.appendChild(delBtn);
            } else {
                tdActions.textContent = '—';
            }

            tr.appendChild(tdTitle);
            tr.appendChild(tdBulbs);
            tr.appendChild(tdColor);
            tr.appendChild(tdDesc);
            tr.appendChild(tdAuthor);
            tr.appendChild(tdVisibility);
            tr.appendChild(tdActions);
            tbody.appendChild(tr);
        }
    }

    document.getElementById('total-garlands').textContent = String(filtered.length);
    document.getElementById('total-bulbs').textContent = String(totalBulbs);
}

function fillGarlandList() {
    clearPageError();
    fetch('/lab9/rest-api/garlands')
        .then(function (response) {
            if (!response.ok) {
                throw new Error('Не удалось загрузить список гирлянд');
            }
            return response.json();
        })
        .then(function (garlands) {
            allGarlands = garlands;
            renderGarlandTable();
        })
        .catch(function (err) {
            showPageError(err.message || 'Ошибка при загрузке данных');
        });
}

function addGarland() {
    document.getElementById('modal-title').textContent = 'Добавить гирлянду';
    document.getElementById('garland-id').value = '';
    document.getElementById('garland-title').value = '';
    document.getElementById('garland-bulbs').value = '';
    document.getElementById('garland-color').value = '';
    document.getElementById('garland-description').value = '';
    document.getElementById('garland-public').checked = true;
    showModal();
}

function editGarland(id) {
    clearPageError();
    fetch(`/lab9/rest-api/garlands/${id}`)
        .then(function (response) {
            return response.json().then(function (data) {
                return { ok: response.ok, data: data };
            });
        })
        .then(function (result) {
            if (!result.ok) {
                showPageError(result.data.error || 'Не удалось загрузить данные гирлянды');
                return;
            }
            const garland = result.data;
            document.getElementById('modal-title').textContent = 'Редактировать гирлянду';
            document.getElementById('garland-id').value = String(garland.id);
            document.getElementById('garland-title').value = garland.title;
            document.getElementById('garland-bulbs').value = String(garland.bulbs_count);
            document.getElementById('garland-color').value = garland.color_scheme;
            document.getElementById('garland-description').value = garland.description;
            document.getElementById('garland-public').checked = Boolean(garland.is_public);
            showModal();
        })
        .catch(function () {
            showPageError('Ошибка при обращении к серверу');
        });
}

function saveGarland() {
    clearErrors();
    const id = document.getElementById('garland-id').value;
    const rawBulbs = document.getElementById('garland-bulbs').value.trim();
    const bulbsCount = /^-?\d+$/.test(rawBulbs) ? parseInt(rawBulbs, 10) : rawBulbs;

    const payload = {
        title: document.getElementById('garland-title').value,
        bulbs_count: rawBulbs === '' ? null : bulbsCount,
        color_scheme: document.getElementById('garland-color').value,
        description: document.getElementById('garland-description').value,
        is_public: document.getElementById('garland-public').checked,
    };

    const url = id ? `/lab9/rest-api/garlands/${id}` : '/lab9/rest-api/garlands';
    const method = id ? 'PUT' : 'POST';

    fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
    })
        .then(function (response) {
            if (response.ok) {
                return { ok: true, data: {} };
            }
            return response.json().then(function (errors) {
                return { ok: false, data: errors };
            });
        })
        .then(function (result) {
            if (result.ok) {
                hideModal();
                fillGarlandList();
                return;
            }

            const errors = result.data || {};
            let shownFieldError = false;
            const fieldMap = {
                title: 'title-error',
                bulbs_count: 'bulbs_count-error',
                color_scheme: 'color_scheme-error',
                description: 'description-error',
            };
            for (const field of Object.keys(fieldMap)) {
                if (errors[field]) {
                    document.getElementById(fieldMap[field]).innerText = errors[field];
                    shownFieldError = true;
                }
            }
            if (!shownFieldError && errors.error) {
                document.getElementById('general-error').innerText = errors.error;
            }
        })
        .catch(function () {
            document.getElementById('general-error').innerText = 'Ошибка соединения с сервером';
        });
}

function deleteGarland(id, title) {
    if (!confirm(`Вы точно хотите удалить гирлянду «${title}»?`)) {
        return;
    }
    clearPageError();
    fetch(`/lab9/rest-api/garlands/${id}`, {
        method: 'DELETE',
    })
        .then(function (response) {
            if (response.ok) {
                fillGarlandList();
                return;
            }
            return response.json().then(function (data) {
                showPageError(data.error || 'Не удалось удалить гирлянду');
            });
        })
        .catch(function () {
            showPageError('Ошибка при удалении гирлянды');
        });
}

document.addEventListener('DOMContentLoaded', function () {
    fillGarlandList();
});
